# MLflow - Cheat Sheet

## Overview

MLflow is an open-source platform for managing the machine
learning lifecycle, including experiment tracking, model
packaging, model registration, evaluation and deployment.

| Property | Value |
|---|---|
| Application | MLflow |
| Reference version | 3.18.0 |
| Release announcement | 2026-11-02 |
| Last reviewed | 2026-11-30 |
| Example Python version | 3.12 |
| Platforms | Windows, Linux, macOS |
| Licence | Apache 2.0 |

## Table of Contents

- [Architecture](#architecture)
- [Installation](#installation)
- [General Commands](#general-commands)
- [Tracking Server](#tracking-server)
- [Environment Variables](#environment-variables)
- [Experiment Management](#experiment-management)
- [Run Management](#run-management)
- [Parameters and Metrics](#parameters-and-metrics)
- [Artifact Management](#artifact-management)
- [Model Management](#model-management)
- [Model Registry](#model-registry)
- [Model URIs](#model-uris)
- [Model Serving](#model-serving)
- [Automatic Logging](#automatic-logging)
- [Model Evaluation](#model-evaluation)
- [Custom Python Models](#custom-python-models)
- [AWS Integration](#aws-integration)
- [Docker](#docker)
- [REST API](#rest-api)
- [Database Management](#database-management)
- [DevOps and CICD](#devops-and-cicd)
- [Troubleshooting](#troubleshooting)
- [Best Practices](#best-practices)
- [References](#references)

## Architecture

MLflow separates experiment metadata, model artifacts
and model execution.

```mermaid
flowchart LR
    A[Training Application] --> B[MLflow Tracking Server]
    C[MLflow UI] --> B
    B --> D[(Backend Database)]
    B --> E[(Artifact Store)]
    B --> F[Model Registry]
    G[Inference Service] --> B
    B -->|Model artifacts| G
```

| Component | Purpose |
|---|---|
| Tracking Server | HTTP API and experiment UI |
| Backend Store | Experiments, runs, metrics and metadata |
| Artifact Store | Models, files, plots and datasets |
| Model Registry | Model versions, aliases and governance |
| Models | Standardised model packaging |
| Model Serving | HTTP-based model inference |
| Evaluation | Model performance assessment |
| Tracing | Application and GenAI observability |

## Installation

### Install Using Conda and Pip

```bash
conda create -n mlflow python=3.12 -y
conda activate mlflow

python -m pip install mlflow==3.18.0
```

### Install Additional Dependencies

```bash
python -m pip install scikit-learn pandas numpy

# AWS S3 integration
python -m pip install boto3

# PostgreSQL integration
python -m pip install psycopg2-binary
```

### Verify Installation

```bash
mlflow --version

python -c "import mlflow; print(mlflow.__version__)"
```

### Upgrade MLflow

```bash
python -m pip install --upgrade mlflow
```

## General Commands

| Command | Description |
|---|---|
| `mlflow --version` | Display installed version |
| `mlflow --help` | Display available commands |
| `mlflow server --help` | Display server options |
| `mlflow server` | Start tracking server and UI |
| `mlflow ui` | Start local tracking UI |
| `mlflow experiments --help` | Experiment management |
| `mlflow runs --help` | Run management |
| `mlflow artifacts --help` | Artifact management |
| `mlflow models --help` | Model management |
| `mlflow db --help` | Database management |
| `mlflow gc --help` | Garbage collection options |

## Tracking Server

### Start Local Server

```bash
mlflow server --host 127.0.0.1 --port 5000
```

Access the UI:

http://localhost:5000

### Start Server with SQLite

```bash
mlflow server \
    --backend-store-uri sqlite:///mlflow.db \
    --artifacts-destination ./mlartifacts \
    --host 127.0.0.1 \
    --port 5000
```

### Start Server with PostgreSQL

```bash
mlflow server \
    --backend-store-uri "$DATABASE_URI" \
    --artifacts-destination ./mlartifacts \
    --host 0.0.0.0 \
    --port 5000
```

Example PostgreSQL connection URI:

```text
postgresql://username:password@hostname:5432/mlflow
```

### Common Server Options

| Option | Description |
|---|---|
| `--host` | Bind address |
| `--port` | Listening port |
| `--workers` | Number of server workers |
| `--backend-store-uri` | Metadata storage location |
| `--default-artifact-root` | Default experiment artifact URI |
| `--artifacts-destination` | Proxied artifact storage location |
| `--serve-artifacts` | Enable artifact proxy |
| `--no-serve-artifacts` | Disable artifact proxy |
| `--allowed-hosts` | Permitted HTTP host values |
| `--cors-allowed-origins` | Permitted browser origins |

> Binding to 0.0.0.0 exposes the service to available network
> interfaces. Configure authentication, TLS and network access
> controls before exposing MLflow remotely.

## Environment Variables

| Variable | Purpose |
|---|---|
| `MLFLOW_TRACKING_URI` | Tracking server address |
| `MLFLOW_REGISTRY_URI` | Model registry address |
| `MLFLOW_EXPERIMENT_NAME` | Default experiment name |
| `MLFLOW_EXPERIMENT_ID` | Default experiment identifier |
| `MLFLOW_TRACKING_USERNAME` | Authentication username |
| `MLFLOW_TRACKING_PASSWORD` | Authentication password |
| `MLFLOW_TRACKING_TOKEN` | Bearer authentication token |
| `MLFLOW_TRACKING_SERVER_CERT_PATH` | Trusted certificate bundle |
| `MLFLOW_S3_ENDPOINT_URL` | Custom S3-compatible endpoint |
| `AWS_PROFILE` | AWS credentials profile |
| `AWS_DEFAULT_REGION` | AWS region |
| `AWS_ACCESS_KEY_ID` | AWS access key |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key |
| `AWS_SESSION_TOKEN` | Temporary AWS session token |

### Linux / macOS

```bash
export MLFLOW_TRACKING_URI=http://localhost:5000
export MLFLOW_EXPERIMENT_NAME=my-experiment
```

### Windows PowerShell

```powershell
$env:MLFLOW_TRACKING_URI = "http://localhost:5000"
$env:MLFLOW_EXPERIMENT_NAME = "my-experiment"
```

### Python

```python
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_registry_uri("http://localhost:5000")

print(mlflow.get_tracking_uri())
print(mlflow.get_registry_uri())
```

## Experiment Management

### CLI Commands

| Command | Description |
|---|---|
| `mlflow experiments search` | List experiments |
| `mlflow experiments create -n my-experiment` | Create experiment |
| `mlflow experiments delete -x 1` | Soft-delete experiment |
| `mlflow experiments restore -x 1` | Restore experiment |

### Python API

```python
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")

# Create or select an experiment
experiment = mlflow.set_experiment("my-experiment")

# Retrieve experiment by name
experiment = mlflow.get_experiment_by_name("my-experiment")

# Retrieve experiment by ID
experiment = mlflow.get_experiment("1")

# List experiments
experiments = mlflow.search_experiments()

# Create experiment explicitly
experiment_id = mlflow.create_experiment("new-experiment")

# Delete experiment
mlflow.delete_experiment(experiment_id)
```

### Experiment with Custom Artifact Location

```python
mlflow.create_experiment(
    name="production-training",
    artifact_location="s3://my-mlflow-bucket/experiments"
)
```

An explicit S3 artifact location may require clients
to have direct access to S3.

## Run Management

A run represents an individual execution of an experiment.

### CLI Commands

| Command | Description |
|---|---|
| `mlflow runs list --experiment-id 1` | List runs |
| `mlflow runs describe --run-id RUN_ID` | Describe run |
| `mlflow runs delete --run-id RUN_ID` | Soft-delete run |
| `mlflow runs restore --run-id RUN_ID` | Restore run |

### Start and End a Run

```python
import mlflow

mlflow.set_experiment("my-experiment")

with mlflow.start_run(run_name="training-run") as run:
    print(run.info.run_id)

    mlflow.log_param("learning_rate", 0.01)
    mlflow.log_metric("accuracy", 0.95)
```

### Manual Run Management

```python
run = mlflow.start_run(run_name="training-run")

run_id = run.info.run_id

mlflow.end_run()
```

### Resume an Existing Run

```python
with mlflow.start_run(run_id="RUN_ID"):
    mlflow.log_metric("accuracy", 0.97)
```

### Nested Runs

Useful for hyperparameter optimisation.

```python
with mlflow.start_run(run_name="parent-run"):

    for depth in [3, 5, 10]:

        with mlflow.start_run(
            run_name=f"depth-{depth}",
            nested=True
        ):
            mlflow.log_param("max_depth", depth)
```

### Retrieve Run Information

```python
run = mlflow.get_run("RUN_ID")

print(run.info.run_id)
print(run.info.status)
print(run.data.params)
print(run.data.metrics)
print(run.data.tags)
```

### Search Runs

```python
runs = mlflow.search_runs(
    experiment_names=["my-experiment"],
    filter_string="metrics.accuracy > 0.90",
    order_by=["metrics.accuracy DESC"],
    max_results=10
)

print(runs)
```

## Parameters and Metrics

| Method | Description |
|---|---|
| `mlflow.log_param()` | Record a single parameter |
| `mlflow.log_params()` | Record multiple parameters |
| `mlflow.log_metric()` | Record a single metric |
| `mlflow.log_metrics()` | Record multiple metrics |
| `mlflow.set_tag()` | Set run metadata |
| `mlflow.set_tags()` | Set multiple tags |

### Log Parameters

```python
mlflow.log_param("learning_rate", 0.01)

mlflow.log_params({
    "learning_rate": 0.01,
    "batch_size": 64,
    "epochs": 100
})
```

Parameters are intended to represent fixed run configuration.

### Log Metrics

```python
mlflow.log_metric("accuracy", 0.95)

mlflow.log_metrics({
    "accuracy": 0.95,
    "precision": 0.94,
    "recall": 0.93,
    "f1_score": 0.935
})
```

### Log Metrics by Training Step

```python
for epoch in range(10):

    loss = 1.0 / (epoch + 1)

    mlflow.log_metric(
        "training_loss",
        loss,
        step=epoch
    )
```

### Log Metadata

```python
mlflow.set_tags({
    "environment": "development",
    "git_commit": "abc123",
    "dataset_version": "v2",
    "framework": "scikit-learn"
})
```

### Retrieve Metric History

```python
from mlflow import MlflowClient

client = MlflowClient()

history = client.get_metric_history(
    "RUN_ID",
    "training_loss"
)
```

## Artifact Management

Artifacts are files associated with an experiment run.

Examples include trained models, plots, evaluation reports,
configuration files and training outputs.

### CLI Commands

```bash
# List artifacts
mlflow artifacts list --run-id RUN_ID

# Download artifacts
mlflow artifacts download \
    --run-id RUN_ID \
    --artifact-path reports \
    --dst-path ./downloads

# Upload an artifact
mlflow artifacts log-artifact \
    --run-id RUN_ID \
    --local-file report.json
```

### Python API

```python
# Log individual file
mlflow.log_artifact("report.json")

# Log file into artifact directory
mlflow.log_artifact(
    "report.json",
    artifact_path="reports"
)

# Log entire directory
mlflow.log_artifacts("./outputs")

# Log structured data
mlflow.log_dict(
    {"accuracy": 0.95},
    "metrics.json"
)

# Log text
mlflow.log_text(
    "Training completed successfully",
    "training.txt"
)

# Retrieve artifact URI
print(mlflow.get_artifact_uri())
```

### Download Artifacts

```python
from mlflow.artifacts import download_artifacts

local_path = download_artifacts(
    artifact_uri="runs:/RUN_ID/reports",
    dst_path="./downloads"
)

print(local_path)
```

## Model Management

MLflow models package trained models together with
metadata, dependencies and inference configuration.

### Common Model Flavours

| Flavour | Framework |
|---|---|
| `mlflow.sklearn` | Scikit-learn |
| `mlflow.pytorch` | PyTorch |
| `mlflow.tensorflow` | TensorFlow |
| `mlflow.xgboost` | XGBoost |
| `mlflow.lightgbm` | LightGBM |
| `mlflow.transformers` | Hugging Face Transformers |
| `mlflow.pyfunc` | Generic Python inference interface |

### Train and Log a Model

```python
import mlflow
import mlflow.sklearn

from mlflow.models import infer_signature
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment("iris-classification")

X, y = load_iris(
    return_X_y=True,
    as_frame=True
)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

params = {
    "n_estimators": 100,
    "max_depth": 5,
    "random_state": 42
}

with mlflow.start_run(run_name="random-forest"):

    model = RandomForestClassifier(**params)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = model.score(X_test, y_test)

    mlflow.log_params(params)
    mlflow.log_metric("accuracy", accuracy)

    signature = infer_signature(
        X_test,
        predictions
    )

    model_info = mlflow.sklearn.log_model(
        sk_model=model,
        name="random-forest",
        signature=signature,
        input_example=X_train.head()
    )

    print(model_info.model_uri)
```

> MLflow 3.x supports logged models as first-class entities.
> Prefer the name argument over legacy artifact_path examples.

### Load a Model

Framework-specific loading:

```python
import mlflow.sklearn

model = mlflow.sklearn.load_model(
    "models:/MODEL_ID"
)
```

Generic Python loading:

```python
import mlflow.pyfunc

model = mlflow.pyfunc.load_model(
    "models:/MODEL_ID"
)

predictions = model.predict(X_test)
```

### Save a Model Locally

```python
mlflow.sklearn.save_model(
    sk_model=model,
    path="./model"
)
```

## Model Registry

The Model Registry provides named models, versioning,
aliases, metadata and model lifecycle management.

### Register a Logged Model

```python
model_version = mlflow.register_model(
    model_uri=model_info.model_uri,
    name="iris-classifier"
)

print(model_version.version)
```

### Register During Training

```python
mlflow.sklearn.log_model(
    sk_model=model,
    name="random-forest",
    registered_model_name="iris-classifier"
)
```

### Initialise Registry Client

```python
from mlflow import MlflowClient

client = MlflowClient()
```

### List Registered Models

```python
models = client.search_registered_models()

for model in models:
    print(model.name)
```

### List Model Versions

```python
versions = client.search_model_versions(
    "name = 'iris-classifier'"
)

for version in versions:
    print(version.version)
```

### Retrieve Model Version

```python
version = client.get_model_version(
    name="iris-classifier",
    version="1"
)
```

### Assign a Model Alias

```python
client.set_registered_model_alias(
    name="iris-classifier",
    alias="champion",
    version="1"
)
```

### Retrieve Model by Alias

```python
version = client.get_model_version_by_alias(
    name="iris-classifier",
    alias="champion"
)
```

### Load Model by Alias

```python
model = mlflow.pyfunc.load_model(
    "models:/iris-classifier@champion"
)
```

### Set Model Version Metadata

```python
client.set_model_version_tag(
    name="iris-classifier",
    version="1",
    key="validation_status",
    value="approved"
)
```

### Delete Alias

```python
client.delete_registered_model_alias(
    name="iris-classifier",
    alias="champion"
)
```

### Delete Model Version

```python
client.delete_model_version(
    name="iris-classifier",
    version="1"
)
```

### Delete Registered Model

```python
client.delete_registered_model(
    name="iris-classifier"
)
```

### Suggested Model Aliases

| Alias | Purpose |
|---|---|
| `candidate` | Awaiting validation |
| `challenger` | Alternative model under evaluation |
| `champion` | Approved production model |
| `previous` | Previous production model |

Aliases are user-defined mutable references.

> Legacy model stages such as Staging, Production and
> Archived are deprecated. Prefer aliases and tags.

### Promote a Model

```python
current = client.get_model_version_by_alias(
    "iris-classifier",
    "champion"
)

client.set_registered_model_alias(
    "iris-classifier",
    "previous",
    current.version
)

client.set_registered_model_alias(
    "iris-classifier",
    "champion",
    "2"
)
```

This assumes an existing champion. For the first deployment,
assign the champion alias directly.

### Roll Back a Model

```python
previous = client.get_model_version_by_alias(
    "iris-classifier",
    "previous"
)

client.set_registered_model_alias(
    "iris-classifier",
    "champion",
    previous.version
)
```

Changing an alias does not automatically reload a model
already running inside an inference service.

## Model URIs

MLflow supports multiple model addressing formats.

| URI | Description |
|---|---|
| `./model` | Local model directory |
| `file:///opt/models/model` | Absolute filesystem URI |
| `runs:/RUN_ID/model` | Legacy run-relative model artifact |
| `models:/MODEL_ID` | MLflow 3.x logged model |
| `models:/iris-classifier/1` | Registered model version |
| `models:/iris-classifier@champion` | Registered model alias |
| `s3://bucket/path/model` | Model stored directly in S3 |

For reproducible deployments, resolve aliases to immutable
model versions or logged model identifiers.

## Model Serving

### Serve a Local Model

```bash
mlflow models serve \
    -m ./model \
    --host 127.0.0.1 \
    --port 5001 \
    --env-manager local
```

### Serve a Registered Model

```bash
mlflow models serve \
    -m "models:/iris-classifier/1" \
    --port 5001 \
    --env-manager local
```

### Serve Model by Alias

```bash
mlflow models serve \
    -m "models:/iris-classifier@champion" \
    --port 5001 \
    --env-manager local
```

### Environment Managers

| Manager | Description |
|---|---|
| `local` | Use current Python environment |
| `virtualenv` | Provision isolated Python environment |
| `conda` | Provision Conda environment |

### Server Endpoints

| Endpoint | Purpose |
|---|---|
| `/ping` | Health check |
| `/health` | Health check |
| `/version` | MLflow serving version |
| `/invocations` | Submit inference request |

### Check Model Health

```bash
curl http://localhost:5001/ping
```

### Execute Prediction

```bash
curl -X POST http://localhost:5001/invocations \
    -H "Content-Type: application/json" \
    -d '{
      "dataframe_split": {
        "columns": [
          "sepal length (cm)",
          "sepal width (cm)",
          "petal length (cm)",
          "petal width (cm)"
        ],
        "data": [
          [5.1, 3.5, 1.4, 0.2]
        ]
      }
    }'
```

Example response:

```json
{
  "predictions": [0]
}
```

### Execute Local Prediction

```bash
mlflow models predict \
    -m "models:/iris-classifier/1" \
    -i input.json \
    -t json \
    --env-manager local
```

## Automatic Logging

Automatic logging captures supported model parameters,
metrics, dependencies and model artifacts.

### Enable Automatic Logging

```python
import mlflow

mlflow.autolog()
```

### Framework-Specific Logging

```python
mlflow.sklearn.autolog()
```

```python
mlflow.pytorch.autolog()
```

```python
mlflow.tensorflow.autolog()
```

### Example

```python
import mlflow
import mlflow.sklearn

from sklearn.ensemble import RandomForestClassifier

mlflow.set_experiment("automatic-logging")

mlflow.sklearn.autolog()

with mlflow.start_run():

    model = RandomForestClassifier(
        n_estimators=100
    )

    model.fit(X_train, y_train)
```

### Disable Automatic Logging

```python
mlflow.autolog(disable=True)
```

## Model Evaluation

### Evaluate a Classifier

```python
import mlflow

evaluation_data = X_test.copy()
evaluation_data["target"] = y_test.to_numpy()

with mlflow.start_run():

    result = mlflow.evaluate(
        model="models:/iris-classifier/1",
        data=evaluation_data,
        targets="target",
        model_type="classifier"
    )

    print(result.metrics)
```

### Evaluate a Regression Model

```python
result = mlflow.evaluate(
    model="models:/regression-model/1",
    data=evaluation_data,
    targets="target",
    model_type="regressor"
)
```

### Common Evaluation Metrics

| Classification | Regression |
|---|---|
| Accuracy | Mean absolute error |
| Precision | Mean squared error |
| Recall | Root mean squared error |
| F1 score | R-squared |
| ROC AUC, where applicable | Maximum error |

### Dataset Tracking

```python
dataset = mlflow.data.from_pandas(
    X_train,
    name="training-dataset"
)

with mlflow.start_run():

    mlflow.log_input(
        dataset,
        context="training"
    )
```

## Custom Python Models

Custom Python models provide a standard inference
interface for arbitrary Python implementations.

### Create a Custom Model

```python
import mlflow.pyfunc
import pandas as pd

class CustomModel(mlflow.pyfunc.PythonModel):

    def predict(self, context, model_input, params=None):

        return model_input["value"] * 2
```

### Log Custom Model

```python
with mlflow.start_run():

    model_info = mlflow.pyfunc.log_model(
        name="custom-model",
        python_model=CustomModel(),
        input_example=pd.DataFrame({
            "value": [1, 2, 3]
        })
    )
```

### Load and Execute

```python
model = mlflow.pyfunc.load_model(
    model_info.model_uri
)

result = model.predict(
    pd.DataFrame({
        "value": [10, 20, 30]
    })
)

print(result)
```

Only load models from trusted sources because Python model
deserialisation can execute arbitrary code.

## AWS Integration

### Reference AWS Architecture

```mermaid
flowchart TD
    A[Training Jobs] --> B[Application Load Balancer]
    C[Engineers] --> B
    B --> D[ECS Fargate - MLflow Tracking Server]
    D --> E[(RDS PostgreSQL)]
    D --> F[(Amazon S3)]
    D --> G[CloudWatch Logs]
    H[Inference Service] --> B
    I[AWS Secrets Manager] --> D
```

### Recommended AWS Components

| Component | AWS Service |
|---|---|
| Tracking Server | ECS Fargate |
| Load Balancer | Application Load Balancer |
| Backend Database | RDS PostgreSQL |
| Artifact Store | Amazon S3 |
| Container Registry | Amazon ECR |
| Monitoring | Amazon CloudWatch |
| Credentials | AWS Secrets Manager |
| Permissions | IAM roles |
| Encryption | AWS KMS |
| TLS Certificates | AWS Certificate Manager |
| DNS | Amazon Route 53 |

### Start Server with S3 Artifact Proxy

```bash
mlflow server \
    --backend-store-uri "$DATABASE_URI" \
    --artifacts-destination s3://my-mlflow-bucket/artifacts \
    --serve-artifacts \
    --host 0.0.0.0 \
    --port 5000
```

In this configuration:

- Clients communicate with the tracking server.
- The tracking server accesses S3.
- Clients do not normally need direct S3 permissions.
- The server requires an appropriate IAM role.
- MLflow proxies artifact uploads and downloads.

### Direct S3 Artifact Access

```bash
mlflow server \
    --backend-store-uri "$DATABASE_URI" \
    --default-artifact-root s3://my-mlflow-bucket/artifacts \
    --no-serve-artifacts \
    --host 0.0.0.0 \
    --port 5000
```

In this configuration, clients require appropriate
permissions and network access to S3.

Artifact routing is associated with experiment creation.
Changing server settings does not automatically migrate
existing experiments or artifact locations.

### Required S3 Permissions

Typical artifact storage permissions include:

| IAM Action | Purpose |
|---|---|
| `s3:ListBucket` | List objects |
| `s3:GetObject` | Retrieve artifacts |
| `s3:PutObject` | Store artifacts |
| `s3:AbortMultipartUpload` | Cancel incomplete uploads |
| `s3:DeleteObject` | Delete artifacts when authorised |

Additional permissions may be required for SSE-KMS.

Apply least-privilege permissions to the relevant bucket
and artifact prefixes.

### AWS Credentials

For local development:

```bash
export AWS_PROFILE=development
export AWS_DEFAULT_REGION=eu-west-2

aws sts get-caller-identity
```

For deployed workloads:

- ECS task IAM role.
- EC2 instance profile.
- Lambda execution role.

Do not embed long-lived AWS credentials in application code.

## Docker

### Tracking Server Dockerfile

```dockerfile
FROM python:3.12-slim

ARG MLFLOW_VERSION=3.18.0

RUN pip install --no-cache-dir \
    mlflow==${MLFLOW_VERSION} \
    boto3 \
    psycopg2-binary

RUN useradd --create-home mlflow

WORKDIR /app

RUN chown mlflow:mlflow /app

USER mlflow

EXPOSE 5000

ENTRYPOINT ["mlflow", "server"]

CMD ["--host", "0.0.0.0", "--port", "5000"]
```

### Build Image

```bash
docker build -t mlflow-server:3.18.0 .
```

### Run Container

```bash
docker run --rm \
    -p 127.0.0.1:5000:5000 \
    mlflow-server:3.18.0
```

This example uses ephemeral container storage.

Configure a persistent backend database and artifact store
for production deployments.

### Build Model Inference Image

```bash
mlflow models build-docker \
    -m "models:/iris-classifier/1" \
    -n iris-classifier:1
```

### Run Model Container

```bash
docker run --rm \
    -p 127.0.0.1:5001:8080 \
    iris-classifier:1
```

## REST API

The tracking server provides REST APIs for interacting
with experiments, runs and registered models.

### Common Endpoints

| Method | Endpoint |
|---|---|
| GET | `/api/2.0/mlflow/experiments/get` |
| POST | `/api/2.0/mlflow/experiments/create` |
| POST | `/api/2.0/mlflow/experiments/search` |
| GET | `/api/2.0/mlflow/runs/get` |
| POST | `/api/2.0/mlflow/runs/create` |
| POST | `/api/2.0/mlflow/runs/search` |
| POST | `/api/2.0/mlflow/runs/log-metric` |
| POST | `/api/2.0/mlflow/runs/log-parameter` |
| GET | `/api/2.0/mlflow/registered-models/get` |
| GET | `/api/2.0/mlflow/model-versions/get` |

### Retrieve Experiment

```bash
curl \
    "http://localhost:5000/api/2.0/mlflow/experiments/get?experiment_id=1"
```

### Retrieve Run

```bash
curl \
    "http://localhost:5000/api/2.0/mlflow/runs/get?run_id=RUN_ID"
```

### Search Experiments

```bash
curl -X POST \
    http://localhost:5000/api/2.0/mlflow/experiments/search \
    -H "Content-Type: application/json" \
    -d '{"max_results": 100}'
```

### Retrieve Registered Model

```bash
curl \
    "http://localhost:5000/api/2.0/mlflow/registered-models/get?name=iris-classifier"
```

## Database Management

### Supported Backend Stores

| Backend | Typical Use |
|---|---|
| SQLite | Local development |
| PostgreSQL | Production deployments |
| MySQL | Shared deployments |
| Microsoft SQL Server | Enterprise deployments |
| Filesystem | Legacy local tracking |

### Upgrade Database Schema

```bash
mlflow db upgrade "$DATABASE_URI"
```

Back up the database and test schema migrations before
upgrading a production tracking server.

### Garbage Collection

```bash
mlflow gc \
    --backend-store-uri "$DATABASE_URI" \
    --run-ids RUN_ID
```

Review artifact storage and retention requirements first.

> Garbage collection permanently removes eligible
> deleted run data and associated artifacts.
> This operation is not a reversible soft deletion.

## DevOps and CICD

### Suggested MLOps Lifecycle

```mermaid
flowchart LR
    A[Git Commit] --> B[CI Pipeline]
    B --> C[Train Model]
    C --> D[Log Experiment]
    D --> E[Evaluate Model]
    E --> F{Quality Gate}
    F -->|Pass| G[Register Model]
    F -->|Fail| H[Reject Model]
    G --> I[Approval]
    I --> J[Deploy Model]
    J --> K[Monitor Inference]
    K --> L[Retraining]
    L --> C
```

### Execute Training

```bash
export MLFLOW_TRACKING_URI=https://mlflow.example.com

python train.py
```

### Execute Automated Tests

```bash
python -m pytest tests/
```

### Execute Model Evaluation

```bash
python evaluate.py
```

### Implement a Quality Gate

```python
from mlflow import MlflowClient

client = MlflowClient()

run = client.get_run("RUN_ID")

accuracy = run.data.metrics["accuracy"]

if accuracy < 0.90:
    raise RuntimeError("Model quality gate failed")
```

### Register Approved Model

```python
import mlflow

model_version = mlflow.register_model(
    model_uri="models:/MODEL_ID",
    name="iris-classifier"
)

print(model_version.version)
```

### Deployment Manifest

Record the exact deployed model version.

```yaml
application: iris-classifier

model:
  registered_name: iris-classifier
  version: "2"
  uri: models:/iris-classifier/2

deployment:
  environment: production
  image: iris-classifier:2

metadata:
  git_commit: abc123
  dataset_version: v2
```

### Example GitHub Actions Workflow

```yaml
name: Model Training

on:
  workflow_dispatch:

jobs:
  train:
    runs-on: ubuntu-latest

    env:
      MLFLOW_TRACKING_URI: ${{ vars.MLFLOW_TRACKING_URI }}
      MLFLOW_TRACKING_TOKEN: ${{ secrets.MLFLOW_TRACKING_TOKEN }}

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: |
          python -m pip install -r requirements.txt

      - name: Run tests
        run: |
          python -m pytest tests/

      - name: Train model
        run: |
          python train.py

      - name: Evaluate model
        run: |
          python evaluate.py
```

Ensure the runner can reach the tracking server and that
the authentication mechanism supports the configured token.

### Example requirements.txt

```text
mlflow==3.18.0
scikit-learn
pandas
numpy
boto3
psycopg2-binary
pytest
```

For production, pin all dependencies using an appropriate
dependency lockfile.

### Recommended Repository Structure

```text
ml-project/
├── .github/
│   └── workflows/
│       └── train.yml
├── infrastructure/
│   └── terraform/
├── src/
├── tests/
├── configs/
├── train.py
├── evaluate.py
├── deploy.py
├── requirements.txt
├── environment.yml
├── Dockerfile
├── .gitignore
└── README.md
```

### Recommended .gitignore

```gitignore
# MLflow local storage
mlruns/
mlartifacts/
mlflow.db
mlflow.db-*

# Model outputs
models/
outputs/
artifacts/

# Python
__pycache__/
*.py[cod]
.venv/

# Conda
.conda/
env/

# Testing
.pytest_cache/
.coverage
htmlcov/

# Secrets
.env
.env.local

# Terraform
.terraform/
*.tfstate
*.tfstate.*
```

Do not commit trained model binaries, credentials or
sensitive training datasets to source control.

## Troubleshooting

| Problem | Possible Cause |
|---|---|
| Connection refused | Tracking server unavailable |
| HTTP 401 | Missing or invalid authentication |
| HTTP 403 | Permissions or host security restrictions |
| S3 AccessDenied | Missing IAM permissions |
| Database connection failure | Credentials or networking |
| Model not found | Incorrect model URI or registry URI |
| Model loading failure | Dependency incompatibility |
| Schema validation failure | Incorrect inference input |
| Artifact download failure | Storage permissions or URI |
| SQLite database locked | Concurrent database operations |
| Database schema mismatch | Database migration required |

### Verify MLflow Version

```bash
mlflow --version

python -m pip show mlflow
python -m pip check
```

### Verify Tracking Server Connection

```bash
curl -I http://localhost:5000
```

### Verify Tracking and Registry Configuration

```python
import mlflow

print(mlflow.get_tracking_uri())
print(mlflow.get_registry_uri())
```

### Inspect Model Metadata

```python
import mlflow

info = mlflow.models.get_model_info(
    "models:/iris-classifier/1"
)

print(info.signature)
print(info.flavors)
```

### Retrieve Model Dependencies

```python
import mlflow.pyfunc

requirements = mlflow.pyfunc.get_model_dependencies(
    "models:/iris-classifier/1",
    format="pip"
)

print(requirements)
```

### Verify AWS Permissions

```bash
aws sts get-caller-identity

aws s3 ls s3://my-mlflow-bucket/artifacts/
```

### Verify PostgreSQL Connectivity

```bash
pg_isready -h database-host -p 5432
```

### Enable Python Debug Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logging.getLogger("mlflow").setLevel(logging.DEBUG)
```

Avoid exposing credentials or sensitive model inputs
through verbose production logging.

## Best Practices

### Experiment Tracking

- Use meaningful experiment and run names.
- Record training parameters and evaluation metrics.
- Record Git commit and dataset versions.
- Use nested runs for hyperparameter optimisation.
- Record model signatures and input examples.
- Capture dependency versions.
- Separate development and production experiments.

### Model Management

- Register validated models.
- Use aliases instead of deprecated model stages.
- Maintain immutable model version references.
- Apply automated model quality gates.
- Maintain deployment and rollback procedures.
- Do not load untrusted Python model artifacts.
- Validate model input and output schemas.

### Infrastructure

- Use PostgreSQL for shared production deployments.
- Use object storage for model artifacts.
- Separate training and inference workloads.
- Deploy tracking infrastructure using Terraform.
- Use containerised services where appropriate.
- Back up backend databases and artifact storage.
- Configure monitoring, logging and retention policies.
- Test database migrations before upgrading MLflow.

### Security

- Use HTTPS for remote tracking servers.
- Enforce authentication and authorisation.
- Restrict access using private networks where possible.
- Configure allowed hosts and CORS appropriately.
- Use IAM roles rather than static AWS credentials.
- Encrypt databases and artifact storage.
- Store credentials in a secrets management service.
- Apply least-privilege permissions.
- Review MLflow security advisories regularly.
- Avoid logging personally identifiable information.
- Never expose an unauthenticated tracking server publicly.

## References

- [MLflow Documentation](https://mlflow.org/docs/latest/)
- [MLflow GitHub Repository](https://github.com/mlflow/mlflow)
- [MLflow Releases](https://mlflow.org/releases/)
- [MLflow CLI Reference](https://mlflow.org/docs/latest/api_reference/cli.html)
- [MLflow Python API](https://mlflow.org/docs/latest/api_reference/python_api/index.html)
- [MLflow Tracking](https://mlflow.org/docs/latest/tracking/)
- [MLflow REST API](https://mlflow.org/docs/latest/api_reference/rest-api.html)
- [MLflow PyPI](https://pypi.org/project/mlflow/)
- [MLflow Security Advisories](https://github.com/mlflow/mlflow/security/advisories)
