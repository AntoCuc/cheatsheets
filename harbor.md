# Harbor – Private Container Registry Cheat Sheet

## Overview

Harbor is a self-hosted OCI registry for container images and other OCI artifacts, including Helm charts. It adds project-level access control, robot accounts, vulnerability scanning, replication and retention policies to standard registry functionality.

| Property | Value |
|---|---|
| Product | Harbor |
| Reference version | 2.15.x |
| Last reviewed | 2026-12-01 |
| Licence | Apache 2.0 |
| Registry protocol | OCI Distribution / Docker Registry V2 |
| Management API | `/api/v2.0` |
| Example registry | `harbor.example.com` |
| Example project | `mlops` |

The reference version is a baseline, not a claim that it is the latest release. Check the official releases and security advisories before installing.

## Architecture

```mermaid
flowchart LR
    A[Developer] -->|Push| H[Harbor Registry]
    B[GitHub Actions] -->|Push| H
    H --> S[Trivy Scanner]
    H --> D[(Artifact Storage)]
    H --> P[(PostgreSQL)]
    H --> R[Redis]
    K[Self-managed Kubernetes] -->|Pull| H
    H -->|Replication| O[Secondary Harbor]
```

| Component | Responsibility |
|---|---|
| Proxy | HTTPS entry point |
| Portal | Web administration interface |
| Core | Authentication, authorisation and management API |
| Registry | OCI image and artifact distribution |
| Job service | Background jobs and replication |
| PostgreSQL | Metadata |
| Redis | Cache and job coordination |
| Trivy adapter | Vulnerability scanning |
| Storage | Image manifests and blobs |

## Installation using Docker Compose

Prerequisites: Linux host, supported Docker Engine and Docker Compose, persistent storage, DNS name and TLS certificate. Consult the installation guide for version-specific requirements.

Download a verified installer from the [Harbor releases page](https://github.com/goharbor/harbor/releases). The offline installer includes Harbor component images; Docker and Compose must still be provisioned separately.

```bash
# Replace VERSION with the selected release (without the leading v).
VERSION=2.15.5
# Use the downloaded installer archive.
tar -xzf "harbor-offline-installer-v${VERSION}.tgz"
cd harbor
cp harbor.yml.tmpl harbor.yml
```

Edit the supplied `harbor.yml`; retain other required template settings.

```yaml
hostname: harbor.example.com
http:
  port: 80
https:
  port: 443
  certificate: /etc/harbor/tls/fullchain.pem
  private_key: /etc/harbor/tls/privkey.pem
harbor_admin_password: REPLACE_WITH_STRONG_PASSWORD
data_volume: /data
```

Also change the database password in the template. Protect this configuration file and never commit real secrets.

```bash
sudo ./install.sh --with-trivy
sudo docker compose ps
sudo docker compose logs -f --tail=100
```

Open `https://harbor.example.com` and sign in as `admin` using the configured initial password. Use HTTPS in production.

## Service operations

Run from the Harbor installer directory.

| Command | Purpose |
|---|---|
| `docker compose ps` | List services |
| `docker compose logs -f` | Follow service logs |
| `docker compose logs --tail=100 core` | Inspect core logs |
| `docker compose stop` | Stop services |
| `docker compose start` | Start existing services |
| `docker compose restart` | Restart services |
| `docker compose up -d` | Start or recreate services |
| `docker compose config` | Inspect Compose configuration (may expose secrets) |

For configuration changes follow the version-specific reconfiguration guide; typically stop/remove containers, run `./prepare` with the appropriate feature flags, then `docker compose up -d`. Preserve persistent data. Do not use `down -v` or delete storage as routine maintenance.

## Projects, repositories and artifacts

```text
harbor.example.com/mlops/iris-classifier:1.0.0
                   |      |               |
                 project repository       tag
```

Create a **private** project named `mlops` in the portal before pushing. Repositories are created when authorised clients push images.

| Concept | Meaning |
|---|---|
| Project | Access and policy boundary |
| Repository | Named collection of artifacts |
| Artifact | OCI manifest identified by digest |
| Tag | Human-readable reference to an artifact |
| Digest | Content-addressed immutable identifier |
| Robot account | Non-human credentials for automation |

## Docker commands

```bash
export REGISTRY=harbor.example.com
export IMAGE=$REGISTRY/mlops/iris-classifier

docker login "$REGISTRY"
docker build -t "$IMAGE:1.0.0" .
docker push "$IMAGE:1.0.0"
docker pull "$IMAGE:1.0.0"
docker run --rm "$IMAGE:1.0.0"
docker logout "$REGISTRY"
```

| Command | Purpose |
|---|---|
| `docker images` | List local images |
| `docker tag SOURCE TARGET` | Assign registry tag |
| `docker push IMAGE:TAG` | Upload image |
| `docker pull IMAGE:TAG` | Download image |
| `docker image inspect IMAGE` | Inspect local metadata |
| `docker buildx imagetools inspect IMAGE:TAG` | Inspect remote manifest and digest |
| `docker image rm IMAGE:TAG` | Remove local reference, not registry artifact |

### Mirror an upstream image

```bash
docker pull nginx:1.27
docker tag nginx:1.27 harbor.example.com/mlops/nginx:1.27
docker push harbor.example.com/mlops/nginx:1.27
```

The tag above is illustrative, not a recommendation to deploy that particular nginx version. Verify upstream provenance and vulnerabilities. For multi-architecture images, use a manifest-aware copying tool such as Skopeo with `--all` rather than relying on a single-platform Docker pull.

### Pull by digest

```bash
docker pull harbor.example.com/mlops/iris-classifier@sha256:REPLACE_WITH_DIGEST
```

Use digest references for reproducible deployments; a mutable tag can otherwise point to a different artifact later.

## TLS and private certificate authorities

Use certificates with the correct DNS subject alternative name and a complete trust chain. When using a private CA, install its public certificate on every client that needs registry access.

Linux Docker Engine example (default HTTPS port):

```bash
sudo mkdir -p /etc/docker/certs.d/harbor.example.com
sudo cp organisation-ca.crt /etc/docker/certs.d/harbor.example.com/ca.crt
sudo systemctl restart docker
```

For non-default ports include the port in the directory name. Docker Desktop and containerd have their own certificate configuration. Never distribute the CA private key or disable certificate verification to solve trust problems.

```bash
curl --cacert organisation-ca.crt -I https://harbor.example.com/v2/
openssl s_client -connect harbor.example.com:443 \
  -servername harbor.example.com -verify_return_error \
  -CAfile organisation-ca.crt </dev/null
```

A `401` with a registry authentication challenge is normal for an unauthenticated private endpoint.

## Robot accounts and access control

Create project-scoped robot accounts under the project's Robot Accounts section. Use separate identities for publishing and deployment. Retain the generated secret securely; rotate it before expiry.

| Identity | Recommended scope |
|---|---|
| CI publisher | Pull and push in target project |
| Kubernetes runtime | Pull only |
| Replication service | Minimum source/destination privileges |
| Administrator | Human administrative operations |

Harbor requires pull permission alongside push permission for robot accounts. Use the exact generated robot username, including its prefix, rather than constructing it manually.

```bash
printf '%s' "$HARBOR_ROBOT_SECRET" | docker login harbor.example.com \
  --username "$HARBOR_ROBOT_USER" --password-stdin
```

Use a credential store or short-lived runner; Docker's configuration can otherwise contain recoverable credentials. Do not print secrets in logs.

## Kubernetes integration

Create the registry credentials in the same namespace as the workload. The values below are placeholders supplied through a secure provisioning process.

```bash
kubectl create namespace mlops
kubectl -n mlops create secret docker-registry harbor-pull \
  --docker-server=harbor.example.com \
  --docker-username="$HARBOR_PULL_USER" \
  --docker-password="$HARBOR_PULL_SECRET"
```

The command-line password may be visible to local process inspection. For production, provision the Secret through an approved secrets manager or GitOps secrets integration. Kubernetes Secrets are not inherently encrypted at rest.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: iris-classifier
  namespace: mlops
spec:
  replicas: 2
  selector:
    matchLabels:
      app: iris-classifier
  template:
    metadata:
      labels:
        app: iris-classifier
    spec:
      imagePullSecrets:
        - name: harbor-pull
      containers:
        - name: inference
          image: harbor.example.com/mlops/iris-classifier:1.0.0
          ports:
            - containerPort: 8080
```

```bash
kubectl apply -f deployment.yml
kubectl -n mlops rollout status deployment/iris-classifier
kubectl -n mlops get pods
kubectl -n mlops describe pod POD_NAME
kubectl -n mlops rollout undo deployment/iris-classifier
```

Install the private CA on every relevant Kubernetes node/container runtime. An `imagePullSecret` provides authentication but does not establish TLS trust. For containerd consult the registry hosts configuration for the installed containerd version.

## GitHub Actions integration

This example builds and publishes an image with a Git commit tag using a project-scoped robot account. It assumes a trusted, Docker-enabled self-hosted runner with registry connectivity and CA trust already configured.

```yaml
name: Build and Publish Image
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    runs-on: self-hosted
    env:
      REGISTRY: harbor.example.com
      IMAGE: harbor.example.com/mlops/iris-classifier
    steps:
      - uses: actions/checkout@v4
      - name: Login
        env:
          ROBOT_USER: ${{ secrets.HARBOR_ROBOT_USER }}
          ROBOT_SECRET: ${{ secrets.HARBOR_ROBOT_SECRET }}
        run: |
          printf '%s' "$ROBOT_SECRET" | docker login "$REGISTRY" \
            --username "$ROBOT_USER" --password-stdin
      - name: Build and push
        run: |
          docker build -t "$IMAGE:$GITHUB_SHA" .
          docker push "$IMAGE:$GITHUB_SHA"
      - name: Logout
        if: always()
        run: docker logout "$REGISTRY"
```

Pin action revisions to reviewed commit SHAs for hardened environments. Avoid executing untrusted pull-request code on privileged self-hosted runners. For fully disconnected CI, mirror action dependencies and base images and use an appropriately provisioned internal CI environment.

## MLflow deployment pattern

```mermaid
flowchart TD
    A[MLflow Champion Alias] --> B[Resolve Immutable Model Version]
    B --> C[Build Inference Image]
    C --> D[Push Image to Harbor]
    D --> E[Scan and Approve Artifact]
    E --> F[Deploy Image Digest to Kubernetes]
    F --> G[Monitor Inference]
    G --> H[Rollback to Previous Digest if Required]
```

```bash
export MODEL_URI=models:/iris-classifier/2
export IMAGE=harbor.example.com/mlops/iris-classifier:2
mlflow models build-docker -m "$MODEL_URI" -n "$IMAGE"
docker push "$IMAGE"
docker buildx imagetools inspect "$IMAGE"
```

Resolve the `champion` alias once before building, retain the model version and image digest in deployment metadata, and deploy by digest. Changing an MLflow alias does not update a running Kubernetes workload. The build environment requires access to MLflow artifacts and model dependencies.

## Vulnerability scanning

Configure and register Trivy, then enable scan-on-push in project settings if appropriate. Select an artifact in the UI to initiate a scan or inspect its vulnerability report.

| Control | Purpose |
|---|---|
| Scan on push | Automatically queue new artifact scans |
| Scheduled scans | Reassess stored artifacts |
| Vulnerability threshold | Block pulls according to configured policy |
| CVE allowlist | Document approved exceptions |
| Immutable tags | Prevent approved tags being overwritten |

Scanning is asynchronous: a successful push does not imply a successful security assessment. CI should wait for a completed scan and evaluate its result before promoting an image. Scanning is not proof of artifact safety or authenticity.

## Tag retention, immutability and garbage collection

| Feature | Effect |
|---|---|
| Retention policy | Removes artifacts/tags according to matching rules |
| Tag immutability | Protects matching tags against modification/deletion |
| Garbage collection | Reclaims unreferenced storage blobs |
| Project quota | Limits project storage consumption |

Recommended approach:

- Protect release tags with immutability rules.
- Retain deployed digests and rollback candidates.
- Dry-run retention and garbage collection where available.
- Review the affected artifacts before executing destructive jobs.
- Schedule garbage collection and monitor storage usage.

Deleting tags does not necessarily free disk space immediately. Garbage collection operates on unreferenced content and cannot replace a backup strategy.

## Replication and proxy cache

| Feature | Purpose |
|---|---|
| Push replication | Copy artifacts to another registry |
| Pull replication | Import artifacts from a remote registry |
| Proxy cache | Cache artifacts retrieved from an upstream registry |

In Administration, configure a registry endpoint, test connectivity, then create a replication rule with source filters, destination, direction and trigger. Test one repository before enabling broad replication.

A proxy-cache project is for pulling cached upstream content, not publishing arbitrary images. An uncached image cannot be retrieved from an unreachable upstream; prepopulate all required artifacts before disconnecting.

## Air-gapped installation and operation

```mermaid
flowchart LR
    A[Connected Registry] --> B[Approved Export]
    B --> C[Integrity and Security Verification]
    C --> D[Approved Transfer]
    D --> E[Offline Harbor]
    E --> F[Offline Kubernetes]
```

Prepare the offline installer, Docker/Compose or Kubernetes dependencies, all required images and charts, CA certificates and scanner databases in advance. Verify vendor signatures or trusted checksums and follow the approved transfer process.

### Transfer a container image manually

Connected system:

```bash
docker pull nginx:1.27
docker save -o nginx.tar nginx:1.27
sha256sum nginx.tar > nginx.tar.sha256
```

Disconnected system, after authorised transfer:

```bash
sha256sum -c nginx.tar.sha256
docker load -i nginx.tar
docker tag nginx:1.27 harbor.example.com/mlops/nginx:1.27
docker push harbor.example.com/mlops/nginx:1.27
```

Docker save/load is suitable for simple image transfers; it does not guarantee preservation of all multi-platform manifests, signatures, SBOMs and OCI referrers. Use an OCI-aware export/import process where these are required. A checksum alone does not establish authenticity.

For offline vulnerability scanning, follow Harbor's version-specific offline Trivy database import instructions. Provision compatible vulnerability and Java databases where needed, disable unsupported online updates and establish a regular approved database refresh process. Monitor database age.

## OCI Helm charts

```bash
helm registry login harbor.example.com
helm package ./my-chart
helm push my-chart-0.1.0.tgz oci://harbor.example.com/mlops
helm pull oci://harbor.example.com/mlops/my-chart --version 0.1.0
helm install my-release oci://harbor.example.com/mlops/my-chart \
  --version 0.1.0 --namespace mlops
```

OCI chart names and versions come from chart metadata. Create the target Harbor project first.

## Install Harbor on Kubernetes using Helm

For a connected installation:

```bash
helm repo add harbor https://helm.goharbor.io
helm repo update
helm search repo harbor/harbor --versions
helm show values harbor/harbor > harbor-values.yml
```

Configure ingress or load balancer, TLS, external URL, persistent storage, database/Redis and secrets according to the selected chart version. Review the values rather than deploying defaults blindly.

```bash
helm upgrade --install harbor harbor/harbor \
  --namespace harbor --create-namespace \
  --version "$HARBOR_CHART_VERSION" \
  -f harbor-values.yml
```

Set `HARBOR_CHART_VERSION` to a reviewed chart release first. Chart versions and Harbor application versions are distinct. For high availability, use supported shared/object storage, resilient database and Redis configurations; replica counts alone do not establish HA. For offline installation mirror every chart and component image referenced by the selected values.

## REST API

The management API is separate from the image distribution endpoint. The API explorer is normally available at `https://harbor.example.com/devcenter-api-2.0`.

```bash
export HARBOR_URL=https://harbor.example.com
# curl prompts for the password when only a username is supplied.
curl --fail-with-body -u "$HARBOR_USER" \
  "$HARBOR_URL/api/v2.0/projects?page=1&page_size=100"
```

| Method | Endpoint (under `/api/v2.0`) |
|---|---|
| GET | `/health` |
| GET | `/systeminfo` |
| GET | `/projects` |
| POST | `/projects` |
| GET | `/projects/{project}/repositories` |
| GET | `/projects/{project}/repositories/{repository}/artifacts` |
| GET | `/projects/{project}/repositories/{repository}/artifacts/{reference}` |
| POST | `/projects/{project}/repositories/{repository}/artifacts/{reference}/scan` |
| DELETE | `/projects/{project}/repositories/{repository}/artifacts/{reference}` |

Use appropriate credentials, pagination and URL encoding. Nested repository names may require double URL encoding in Harbor management API paths. Verify against the API explorer for the installed version.

### Create private project

```bash
curl --fail-with-body -u "$HARBOR_USER" \
  -X POST "$HARBOR_URL/api/v2.0/projects" \
  -H 'Content-Type: application/json' \
  -d '{"project_name":"mlops","metadata":{"public":"false"}}'
```

### List artifacts

```bash
curl --fail-with-body -u "$HARBOR_USER" \
  "$HARBOR_URL/api/v2.0/projects/mlops/repositories/iris-classifier/artifacts?page=1&page_size=100"
```

### Start artifact scan

```bash
curl --fail-with-body -u "$HARBOR_USER" -X POST \
  "$HARBOR_URL/api/v2.0/projects/mlops/repositories/iris-classifier/artifacts/1.0.0/scan"
```

Use an approved secret injection mechanism for unattended API requests. The examples intentionally prompt for credentials.

## Monitoring, backup and recovery

Monitor registry availability, request failures, disk capacity, database health, job queue age, replication failures, scanner database age and certificate expiry. Configure Harbor's Prometheus metrics support where appropriate and restrict access to metrics endpoints.

```bash
curl --fail https://harbor.example.com/api/v2.0/health
docker compose ps
docker compose logs --tail=100 registry
docker compose logs --tail=100 jobservice
df -h
```

Back up database metadata, artifact storage, configuration, TLS material and Harbor encryption/signing secrets using a consistent, version-specific procedure. Protect backups and test restoration. A registry blob backup without corresponding metadata is not a complete Harbor recovery plan.

Before upgrading, review supported upgrade paths and breaking changes, back up all state and test the migration on a representative environment. Rollback can require restoring both database and storage, not merely reverting a container tag.

## Troubleshooting

| Symptom | Check |
|---|---|
| `x509: certificate signed by unknown authority` | Install CA on actual client/runtime |
| Certificate hostname mismatch | DNS and certificate SAN |
| `unauthorized` | Credentials, expiry and registry hostname |
| `denied: requested access` | Project membership and robot scope |
| `manifest unknown` | Repository path, tag or digest |
| `ImagePullBackOff` | Pod events, credentials, runtime TLS and network |
| `413 Request Entity Too Large` | Reverse proxy upload limits |
| Push timeouts | Proxy, storage latency, bandwidth and disk |
| Scan failed | Scanner availability and database compatibility |
| Replication failed | Endpoint connectivity, trust, filters and permissions |
| Disk remains full after deletion | Retention, references and garbage collection |

## Production checklist

- Use HTTPS and trusted certificates; keep projects private by default.
- Use separate least-privilege robot accounts for push and pull.
- Rotate secrets and restrict administrative access.
- Pin production images by digest and preserve rollback artifacts.
- Scan artifacts and enforce explicit approval policies.
- Verify image signatures/provenance through supported tooling and admission controls where required.
- Maintain tested backups, storage quotas and monitoring.
- Keep Harbor and its components patched.
- Test disconnected operation, including scanner database refresh and image availability.
- Do not put credentials, private keys or sensitive infrastructure details into source control.

## References

- [Harbor documentation](https://goharbor.io/docs/)
- [Harbor releases](https://github.com/goharbor/harbor/releases)
- [Installation and configuration](https://goharbor.io/docs/main/install-config/)
- [Harbor configuration file](https://goharbor.io/docs/main/install-config/configure-yml-file/)
- [Robot accounts](https://goharbor.io/docs/main/administration/robot-accounts/)
- [Harbor Helm chart](https://github.com/goharbor/harbor-helm)
- [Harbor API specification](https://github.com/goharbor/harbor/blob/main/api/v2.0/swagger.yaml)
- [Docker certificate configuration](https://docs.docker.com/engine/security/certificates/)
- [Kubernetes private registry images](https://kubernetes.io/docs/tasks/configure-pod-container/pull-image-private-registry/)
- [Harbor security advisories](https://github.com/goharbor/harbor/security/advisories)

## Implementation notes

Examples use Bash, a hypothetical registry hostname and illustrative image tags. Commands and manifests are reference examples, not an executed or production-hardened deployment. Verify settings against the selected Harbor version, chart and runtime. Mermaid diagrams use standard fenced Markdown syntax and can be rendered by GitHub or a compatible HTML converter.
