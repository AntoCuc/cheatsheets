# MLflow Inference API - Cheat Sheet

## Overview

| Property | Value |
|---|---|
| Technology | MLflow model serving (OSS) |
| Reference version | MLflow 3.18.0 / 3.x |
| Reviewed | 2026-12-01 |
| Transport | HTTP / HTTPS |
| Request format | JSON |
| Example model | Iris Random Forest classifier |
| Registered model | `iris-lifecycle-demo` |
| Example Python version | 3.12 |

This guide covers the standard Python-function (PyFunc) scoring server, not the tracking REST API, Databricks serving API or specialised LLM serving protocols.

## Architecture

```mermaid
flowchart LR
    A["Training pipeline"] --> B["MLflow Tracking and Registry"]
    B --> C[("Model artifacts")]
    B --> D["Deployment pipeline"]
    C --> D
    D --> E["Inference service"]
    F["API consumer"] -->|POST invocations| E
    E -->|Predictions| F
    E --> G["Operational monitoring"]
```

The tracking server manages metadata and artifacts. The inference server loads a model and executes predictions. They are separate services. A container containing the model and its dependencies can serve predictions without contacting the registry at runtime, provided the model itself has no external dependencies.

## Quick reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/ping` | Model server health |
| GET | `/health` | Health check alias |
| GET | `/version` | Serving MLflow software version, not registered model version |
| POST | `/invocations` | Execute predictions |

Default examples use tracking on port 5000 and inference on port 5001. The CLI serving default port is 5000 unless overridden.

## Environment setup

```bash
conda create -n mlflow-inference python=3.12 pip -y
conda activate mlflow-inference
python -m pip install "mlflow==3.18.0" pandas scikit-learn skops requests
mlflow --version
```

For the lifecycle example, reuse the training environment where possible. Match its model dependencies, rather than blindly upgrading libraries. Pin and test all dependencies for production.

### Tracking configuration

Bash:

```bash
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
```

PowerShell:

```powershell
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
```

Optional local tracking server (separate terminal):

```bash
mlflow server --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlartifacts --host 127.0.0.1 --port 5000
```

The registry examples assume the model already exists and the champion alias has been assigned.

## Model URIs

| URI | Meaning |
|---|---|
| `./model` | Local packaged MLflow model directory |
| `models:/MODEL_ID` | MLflow 3.x logged model |
| `models:/iris-lifecycle-demo/1` | Specific registered version |
| `models:/iris-lifecycle-demo@champion` | Mutable registry alias |
| `runs:/RUN_ID/model` | Legacy run-relative artifact path, where applicable |

Resolve aliases before a production deployment. Changing an alias does not reload an already-running server.

## Serving commands

```bash
# Serve a registered version
mlflow models serve -m "models:/iris-lifecycle-demo/1" --host 127.0.0.1 --port 5001 --env-manager local

# Serve the current champion
mlflow models serve -m "models:/iris-lifecycle-demo@champion" --host 127.0.0.1 --port 5001 --env-manager local

# Serve a downloaded model
mlflow models serve -m ./model --port 5001 --env-manager local

# Inspect supported options
mlflow models serve --help
```

| Option | Purpose |
|---|---|
| `-m`, `--model-uri` | Model location |
| `--host` | Bind interface |
| `-p`, `--port` | HTTP port |
| `-w`, `--workers` | Worker processes |
| `-t`, `--timeout` | Request timeout setting |
| `--env-manager local` | Use current environment |
| `--env-manager conda` | Recreate Conda environment |
| `--env-manager virtualenv` | Isolated virtual environment |
| `--env-manager uv` | uv-managed environment on supported versions |

Environment variables include `MLFLOW_HOST`, `MLFLOW_PORT`, `MLFLOW_MODELS_WORKERS` and `MLFLOW_SCORING_SERVER_REQUEST_TIMEOUT`. Validate timeout behaviour with your exact version and reverse proxy.

Binding to `0.0.0.0` makes the service accessible on network interfaces. Use a protected gateway, TLS and network controls; do not expose a raw scoring server publicly.

## Inference without HTTP

```python
import mlflow
import pandas as pd

mlflow.set_tracking_uri("http://127.0.0.1:5000")
uri = "models:/iris-lifecycle-demo@champion"
model = mlflow.pyfunc.load_model(uri)

frame = pd.DataFrame([{
    "sepal length (cm)": 5.1,
    "sepal width (cm)": 3.5,
    "petal length (cm)": 1.4,
    "petal width (cm)": 0.2,
}])
print(model.predict(frame))
```

Framework-specific loading can expose methods such as `predict_proba`, but PyFunc provides the common inference contract. The HTTP API returns whatever the packaged prediction function produces; probabilities are not automatically returned by a classifier serving `predict`.

## REST API requests

### Health checks

```bash
curl -i http://127.0.0.1:5001/ping
curl -i http://127.0.0.1:5001/health
curl http://127.0.0.1:5001/version
```

### Request formats

Use `Content-Type: application/json` and one primary input envelope.

| Envelope | Typical input |
|---|---|
| `dataframe_split` | Tabular data with columns and rows |
| `dataframe_records` | List of record objects |
| `inputs` | Tensor inputs, including named tensors |
| `instances` | Row-oriented tensor instances |
| `params` | Optional model parameters alongside the input envelope |

Choose a format compatible with the model signature. Do not combine multiple primary envelopes in one request.

### DataFrame split format

Save as `input.json`:

```json
{
  "dataframe_split": {
    "columns": ["sepal length (cm)", "sepal width (cm)", "petal length (cm)", "petal width (cm)"],
    "data": [[5.1, 3.5, 1.4, 0.2], [6.7, 3.0, 5.2, 2.3]]
  }
}
```

Bash:

```bash
curl --fail-with-body -X POST http://127.0.0.1:5001/invocations \
  -H 'Content-Type: application/json' \
  --data-binary @input.json
```

PowerShell:

```powershell
curl.exe --fail-with-body -X POST http://127.0.0.1:5001/invocations -H "Content-Type: application/json" --data-binary "@input.json"
```

Illustrative response (actual predictions depend on the model):

```json
{"predictions": [0, 2]}
```

### DataFrame records format

```json
{
  "dataframe_records": [
    {"sepal length (cm)": 5.1, "sepal width (cm)": 3.5, "petal length (cm)": 1.4, "petal width (cm)": 0.2}
  ]
}
```

Split orientation is useful when explicit column ordering matters.

### Tensor formats

These are examples for tensor-signature models, not the Iris tabular model:

```json
{"inputs": [[0.1, 0.2], [0.3, 0.4]]}
```

```json
{"instances": [[0.1, 0.2], [0.3, 0.4]]}
```

Named tensor example:

```json
{"inputs": {"features": [[0.1, 0.2]]}}
```

### Inference parameters

```json
{
  "dataframe_records": [{"value": 10.0}],
  "params": {"factor": 2.0}
}
```

This requires a custom model accepting `factor` and a parameter schema declaring it. It is not supported automatically by the Iris classifier.

## Python HTTP client

```python
import requests

url = "http://127.0.0.1:5001/invocations"
payload = {"dataframe_split": {
    "columns": ["sepal length (cm)", "sepal width (cm)",
                "petal length (cm)", "petal width (cm)"],
    "data": [[5.1, 3.5, 1.4, 0.2]],
}}

with requests.Session() as session:
    response = session.post(url, json=payload, timeout=(3, 30))
    response.raise_for_status()
    predictions = response.json()["predictions"]
    print(predictions)
```

`json=` sets the JSON content type. The timeout tuple specifies connect and read timeouts, not a hard total deadline. For remote HTTPS endpoints, configure the trusted CA and gateway authentication rather than disabling verification.

## PowerShell client

```powershell
$body = Get-Content input.json -Raw
$result = Invoke-RestMethod -Method Post `
    -Uri "http://127.0.0.1:5001/invocations" `
    -ContentType "application/json" `
    -Body $body
$result.predictions
```

## Model signature and input validation

```python
import mlflow

info = mlflow.models.get_model_info("models:/iris-lifecycle-demo/1")
print(info.signature)
print(info.flavors)
```

Signatures describe required columns, types, tensor shapes, outputs and optional parameters. Match input names and types exactly; do not rely on implicit coercion. JSON cannot directly represent all NumPy or pandas types. Convert timestamps, missing values and arrays according to the model contract.

During training, log a representative input example and signature:

```python
from mlflow.models import infer_signature
import mlflow.sklearn

# Assumes fitted Random Forest model and training DataFrame x_train.
with mlflow.start_run():
    info = mlflow.sklearn.log_model(
        model, name="random-forest",
        signature=infer_signature(x_train, model.predict(x_train)),
        input_example=x_train.head(3),
        serialization_format="skops",
        skops_trusted_types=["sklearn.tree._tree.Tree"],
    )
```

Review trusted types rather than blindly accepting all types listed by Skops. Only load artifacts from approved sources.

MLflow can save a `serving_input_example.json` in the model package. Use it to verify the expected HTTP envelope.

```python
from mlflow.models import validate_serving_input

# serving_input is a JSON string or dictionary matching the model.
validate_serving_input("models:/iris-lifecycle-demo/1", serving_input)
```

## CLI batch prediction

```bash
mlflow models predict -m "models:/iris-lifecycle-demo/1" -i input.json -t json --env-manager local
```

This executes prediction locally, rather than calling an already-running HTTP service. Use the model's supported input format and inspect `mlflow models predict --help` for output options.

## Deployment and model promotion

```python
from mlflow import MlflowClient

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")
version = client.get_model_version_by_alias("iris-lifecycle-demo", "champion")
uri = f"models:/iris-lifecycle-demo/{version.version}"
print(uri)
```

Use this immutable version reference for the build and record the image digest, source commit and model version in deployment metadata.

```mermaid
flowchart LR
    A["Approved champion alias"] --> B["Resolve model version"]
    B --> C["Build inference image"]
    C --> D["Push to Harbor"]
    D --> E["Deploy image digest"]
    E --> F["Readiness and smoke tests"]
    F --> G["Serve traffic"]
```

Rollback requires redeploying the previous known-good image or model version. Updating the registry alias alone is not sufficient.

## Docker and Harbor

```bash
mlflow models build-docker -m "models:/iris-lifecycle-demo/1" -n iris-classifier:1

docker run --rm -p 127.0.0.1:5001:8080 iris-classifier:1
```

The generated image normally serves on container port 8080. Confirm with the image and your MLflow version.

```bash
# HARBOR_TOKEN should be supplied by an approved secret store.
printf '%s' "$HARBOR_TOKEN" | docker login harbor.example.internal --username "$HARBOR_USER" --password-stdin

docker tag iris-classifier:1 harbor.example.internal/mlops/iris-classifier:1
docker push harbor.example.internal/mlops/iris-classifier:1
docker logout harbor.example.internal
```

Use a scoped Harbor robot account. Install the registry's trusted CA on the build runner and Kubernetes nodes if using an internal PKI. Image pull secrets authenticate clients but do not establish TLS trust.

## Kubernetes deployment

Example for a self-managed cluster with an existing namespace, Harbor pull secret and image. Replace the example tag with the verified image digest for production.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: iris-inference
spec:
  replicas: 2
  selector:
    matchLabels:
      app: iris-inference
  template:
    metadata:
      labels:
        app: iris-inference
    spec:
      imagePullSecrets:
        - name: harbor-pull
      containers:
        - name: inference
          image: harbor.example.internal/mlops/iris-classifier:1
          ports:
            - containerPort: 8080
          startupProbe:
            httpGet:
              path: /ping
              port: 8080
            periodSeconds: 5
            failureThreshold: 60
          readinessProbe:
            httpGet:
              path: /ping
              port: 8080
            periodSeconds: 5
          resources:
            requests:
              cpu: 250m
              memory: 512Mi
            limits:
              memory: 1Gi
---
apiVersion: v1
kind: Service
metadata:
  name: iris-inference
spec:
  selector:
    app: iris-inference
  ports:
    - port: 80
      targetPort: 8080
  type: ClusterIP
```

```bash
kubectl apply -f inference.yaml
kubectl rollout status deployment/iris-inference
kubectl port-forward svc/iris-inference 5001:80
```

Resource values are illustrative. Size workers, replicas and memory using representative load tests. Apply network policies, a restricted pod security configuration compatible with the image, and an authenticated gateway for external access. Manage registry credentials through an approved secrets mechanism such as OpenBao with a compatible operator.

## Operational monitoring

| Metric | Purpose |
|---|---|
| Request count | Traffic volume |
| Error rate | Failed requests / total requests |
| p50 / p95 / p99 latency | Typical and tail response times |
| Throughput | Requests or rows per second |
| CPU / memory | Capacity and saturation |
| Model version | Attribute predictions to deployed model |
| Input drift | Changes in input distributions |
| Accuracy / F1 | Quality once ground truth is available |

The scoring server is not a complete monitoring platform. Collect operational telemetry at a gateway, application wrapper or infrastructure layer. Log aggregate model quality to a dedicated MLflow experiment if useful; avoid recording sensitive input payloads by default.

### Minimal sequential latency benchmark

```python
import time
import json
import statistics
import requests

with open("input.json", encoding="utf-8") as f:
    payload = json.load(f)

url = "http://127.0.0.1:5001/invocations"
latencies = []
errors = 0

with requests.Session() as session:
    # Warm up the service before measuring.
    session.post(url, json=payload, timeout=30).raise_for_status()
    start = time.perf_counter()
    for _ in range(100):
        t0 = time.perf_counter()
        try:
            r = session.post(url, json=payload, timeout=30)
            r.raise_for_status()
            r.json()["predictions"]
            latencies.append((time.perf_counter() - t0) * 1000)
        except (requests.RequestException, ValueError, KeyError):
            errors += 1
    elapsed = time.perf_counter() - start

print(f"Error rate: {errors / 100:.1%}")
print(f"Successful requests/s: {len(latencies) / elapsed:.2f}")
if latencies:
    print(f"Median latency: {statistics.median(latencies):.2f} ms")
    if len(latencies) >= 2:
        print(f"p95: {statistics.quantiles(latencies, n=100, method='inclusive')[94]:.2f} ms")
```

This measures sequential client-observed latency, not maximum concurrent capacity. Use a load tool and representative batches for capacity planning. Only test endpoints you are authorised to load-test.

## Errors and troubleshooting

| Symptom | Likely cause / action |
|---|---|
| Connection refused | Check serving process, host and port |
| HTTP 400 | Inspect input envelope, signature and error message |
| HTTP 401 / 403 | Check gateway identity and permissions |
| HTTP 404 | Verify `/invocations` and gateway path rewrites |
| HTTP 415 | Check Content-Type |
| HTTP 429 | Rate limiting; inspect gateway policy |
| HTTP 500 | Check model execution and dependency logs |
| HTTP 502 / 503 / 504 | Check upstream health, startup and timeout configuration |
| `UntrustedTypesFoundException` | Review Skops types and re-log approved model |
| `ImagePullBackOff` | Check registry credentials, image, CA and connectivity |
| Wrong model version | Check deployed image digest, not just alias |
| OOMKilled | Measure memory per worker and adjust resources |

HTTP status mapping may vary between MLflow versions and reverse proxies. Read the response body and server logs.

```bash
python -m pip check
mlflow models serve --help
kubectl get pods
kubectl describe pod POD_NAME
kubectl logs deployment/iris-inference
```

## Production checklist

- Use versioned model artifacts and immutable image digests.
- Verify model signatures and exercise valid and invalid requests.
- Use TLS, authentication, authorisation and request size limits at the gateway.
- Keep registry and inference credentials separate; avoid long-lived tokens where possible.
- Scan images, review deserialisation risks and restrict model provenance.
- Configure resource limits, readiness, rollout and rollback procedures.
- Measure cold-start time, latency, throughput and errors under representative loads.
- Do not treat health checks as evidence of model accuracy.
- Monitor drift and evaluate accuracy using independently obtained labels.
- For air-gapped deployments, pre-stage base images, dependencies, model artifacts and trusted CA material.
- Test startup and inference without network access if the packaged service is expected to be self-contained.

## References

- [MLflow local inference server](https://mlflow.org/docs/latest/ml/deployment/deploy-model-locally/)
- [MLflow CLI reference](https://mlflow.org/docs/latest/api_reference/cli.html)
- [Model signatures and input examples](https://mlflow.org/docs/latest/ml/model/signatures/)
- [Model serving](https://mlflow.org/docs/latest/ml/deployment/)
- [MLflow 3.18.0 release](https://mlflow.org/releases/3.18.0/)
- [Harbor documentation](https://goharbor.io/docs/)
- [Kubernetes documentation](https://kubernetes.io/docs/)
