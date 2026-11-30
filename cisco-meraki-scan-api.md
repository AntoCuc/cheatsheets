# Cisco Meraki Scanning API - Integration Cheat Sheet

## Overview

The Cisco Meraki Scanning API provides wireless device
presence and location telemetry through a push-based
HTTP integration.

Typical use cases include:

- Building occupancy analytics.
- Workplace utilisation.
- Device presence detection.
- Floor-level occupancy estimation.
- Location analytics.
- Bluetooth asset tracking.
- Data lake integration.

| Property | Value |
|---|---|
| Product | Cisco Meraki |
| API | Scanning API / Location API |
| Reference version | 3.0 |
| Last reviewed | 2026-11-30 |
| Integration pattern | Push / Webhook |
| Transport | HTTPS |
| Data format | JSON |
| Authentication | Shared secret |
| Receiver validation | HTTP GET validator |
| Data delivery | HTTP POST |
| Supported radio types | Wi-Fi and BLE |
| Example language | Python 3.12 |
| Example infrastructure | AWS |

## Table of Contents

- [Architecture](#architecture)
- [API Comparison](#api-comparison)
- [Prerequisites](#prerequisites)
- [Meraki Dashboard Configuration](#meraki-dashboard-configuration)
- [Integration Protocol](#integration-protocol)
- [Payload Structure](#payload-structure)
- [WiFi Observations](#wifi-observations)
- [Bluetooth Observations](#bluetooth-observations)
- [RSSI](#rssi)
- [Location Accuracy](#location-accuracy)
- [Python Receiver](#python-receiver)
- [Local Testing](#local-testing)
- [AWS Integration](#aws-integration)
- [AWS Lambda Receiver](#aws-lambda-receiver)
- [Terraform](#terraform)
- [Data Normalisation](#data-normalisation)
- [Data Lake Integration](#data-lake-integration)
- [Occupancy Analytics](#occupancy-analytics)
- [Meraki Dashboard API](#meraki-dashboard-api)
- [Monitoring](#monitoring)
- [Security and Privacy](#security-and-privacy)
- [Troubleshooting](#troubleshooting)
- [Best Practices](#best-practices)
- [References](#references)

## Architecture

### Basic Integration

```mermaid
flowchart LR
    A[WiFi and BLE Devices] --> B[Meraki Access Points]
    B --> C[Meraki Cloud]
    C -->|HTTPS POST| D[Scanning API Receiver]
    D --> E[Data Processing]
    E --> F[(Data Storage)]
    F --> G[Analytics]
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| Wireless devices | Generate detectable radio transmissions |
| Meraki APs | Observe wireless devices |
| Meraki Cloud | Aggregate observations and estimate locations |
| Receiver | Validate and accept observation payloads |
| Processing layer | Transform, filter and enrich observations |
| Data store | Persist processed telemetry |
| Analytics layer | Calculate occupancy and utilisation |

The receiver communicates with the Meraki Cloud rather
than directly with individual access points.

## API Comparison

The Scanning API should not be confused with the
Meraki Dashboard API.

| Feature | Scanning API | Dashboard API |
|---|---|---|
| Integration | Push | Pull / REST |
| Initiator | Meraki Cloud | External application |
| Authentication | Shared secret | API key |
| Device observations | Yes | Endpoint dependent |
| Network management | No | Yes |
| AP inventory | Limited observation metadata | Yes |
| Floor plan management | No | Yes |
| Configuration management | No | Yes |
| Typical use | Location telemetry | Management and enrichment |

Both APIs can be used together within the same platform.

## Prerequisites

- Cisco Meraki MR wireless infrastructure.
- Compatible access point firmware.
- Administrative access to the Meraki Dashboard.
- Location analytics and scanning enabled.
- HTTPS receiver accessible from the Meraki Cloud.
- Valid TLS certificate.
- Receiver validator.
- Configured shared secret.
- Correct AP placement and floor plans for location estimation.
- Appropriate security and data protection approvals.

## Meraki Dashboard Configuration

1. Log in to the Meraki Dashboard.
2. Select the appropriate organisation and network.
3. Navigate to Network-wide > General.
4. Locate the Location and Scanning API configuration.
5. Enable the Location API.
6. Retrieve the validator from the Dashboard.
7. Configure the receiver POST URL.
8. Configure a strong shared secret.
9. Select Scanning API version 3.
10. Select the required radio type.
11. Validate the receiver.
12. Enable data delivery.

Example configuration:

| Setting | Example |
|---|---|
| Receiver URL | https://telemetry.example.com/meraki |
| API version | 3 |
| Radio type | Wi-Fi |
| Validator | Organisation-provided validator |
| Shared secret | Secure randomly generated secret |

Dashboard navigation may vary according to firmware,
network type and Dashboard updates.

## Integration Protocol

### Request Flow

```mermaid
sequenceDiagram
    participant M as Meraki Cloud
    participant R as Receiver
    participant Q as Processing Queue

    M->>R: GET /meraki
    R-->>M: 200 OK + Validator

    M->>R: POST /meraki + JSON Payload
    R->>R: Validate Shared Secret

    alt Valid Payload
        R->>Q: Persist or enqueue observations
        Q-->>R: Accepted
        R-->>M: 200 OK
    else Invalid Secret
        R-->>M: 403 Forbidden
    end
```

### GET Validation

Request:

```http
GET /meraki HTTP/1.1
Host: telemetry.example.com
```

Response:

```http
HTTP/1.1 200 OK
Content-Type: text/plain

YOUR_MERAKI_VALIDATOR
```

The validator must be returned as plain text.

Do not return a JSON object containing the validator.

### POST Observation Delivery

```http
POST /meraki HTTP/1.1
Host: telemetry.example.com
Content-Type: application/json
```

The request body contains:

- API version.
- Shared secret.
- Radio type.
- Network identifier.
- Device observations.

The validator and shared secret are different values.

### Recommended Receiver Status Codes

| Status | Meaning |
|---|---|
| 200 | Payload accepted successfully |
| 400 | Invalid JSON or payload structure |
| 403 | Invalid shared secret or network |
| 405 | Unsupported HTTP method |
| 413 | Payload exceeds receiver limit |
| 415 | Unsupported content type |
| 500 | Internal receiver failure |
| 503 | Temporary ingestion failure |

These are recommended receiver responses rather than
a guarantee of Meraki's retry behaviour.

Do not acknowledge successful delivery until the data
has been accepted by durable downstream storage.

### Delivery Frequency

Observations are aggregated by network and radio type.

Allow for:

- AP reporting delays.
- Cloud processing delays.
- Network latency.
- Variable delivery intervals.
- Payloads containing multiple observations.
- Missing or delayed observations.

Do not assume a guaranteed delivery interval.

## Payload Structure

### Root Properties

| Property | Type | Purpose |
|---|---|---|
| version | String | Scanning API schema version |
| secret | String | Receiver authentication secret |
| type | String | Radio observation type |
| data | Object | Network observation data |

### Data Properties

| Property | Type | Purpose |
|---|---|---|
| networkId | String | Meraki network identifier |
| observations | Array | Client observations |

Bluetooth payloads can additionally contain reporting
periods and reporting AP information.

### API Version Handling

The API can introduce additional properties through
minor version updates.

Accept compatible 3.x payloads rather than hardcoding
support for only the exact string "3.0".

```python
version = str(payload.get("version", ""))

major_version = version.split(".")[0]

if major_version != "3":
    raise ValueError("Unsupported API version")
```

## WiFi Observations

### Example WiFi Payload

The following is a synthetic example illustrating
the v3 observation structure.

```json
{
  "version": "3.0",
  "secret": "example-secret",
  "type": "WiFi",
  "data": {
    "networkId": "L_123456789",
    "observations": [
      {
        "clientMac": "02:00:00:00:00:01",
        "ipv4": "192.0.2.10",
        "ipv6": null,
        "ssid": "Corporate-WiFi",
        "manufacturer": null,
        "os": null,
        "userId": null,
        "locations": [
          {
            "time": "2026-11-30T10:00:00Z",
            "lat": 51.5000,
            "lng": -0.1200,
            "x": "12.5",
            "y": "8.3",
            "variance": 3.2,
            "floorPlanId": "g_123456789",
            "floorPlanName": "First Floor",
            "nearestApTags": [
              "building-a",
              "floor-1"
            ],
            "rssiRecords": [
              {
                "apMac": "02:00:00:00:10:01",
                "rssi": -48
              },
              {
                "apMac": "02:00:00:00:10:02",
                "rssi": -65
              }
            ]
          }
        ],
        "latestRecord": {
          "time": "2026-11-30T10:00:30Z",
          "nearestApMac": "02:00:00:00:10:01",
          "nearestApRssi": "-48"
        }
      }
    ]
  }
}
```

### Observation Properties

| Property | Purpose |
|---|---|
| clientMac | Observed client MAC address |
| ipv4 | Client IPv4 address, if available |
| ipv6 | Client IPv6 address, if available |
| ssid | Associated wireless network, if available |
| manufacturer | Inferred manufacturer |
| os | Inferred operating system |
| userId | User identity, if available |
| locations | Estimated location history |
| latestRecord | Latest available AP observation |

### Location Properties

| Property | Purpose |
|---|---|
| time | Observation timestamp |
| lat | Estimated latitude |
| lng | Estimated longitude |
| x | Floor plan horizontal offset in metres |
| y | Floor plan vertical offset in metres |
| variance | Location uncertainty indicator |
| floorPlanId | Floor plan identifier |
| floorPlanName | Floor plan name |
| nearestApTags | Tags associated with nearby AP |
| rssiRecords | Signal measurements from APs |

Values may be null, absent or represented as numeric
strings. Normalise fields before downstream processing.

### Latest Record

A client may be detected without sufficient information
to calculate its physical location.

```json
{
  "clientMac": "02:00:00:00:00:01",
  "locations": [],
  "latestRecord": {
    "time": "2026-11-30T10:00:30Z",
    "nearestApMac": "02:00:00:00:10:01",
    "nearestApRssi": "-57"
  }
}
```

Use the AP inventory to associate the observation with
a building or floor where appropriate.

Do not discard an observation solely because the
locations array is empty.

## Bluetooth Observations

Bluetooth Low Energy scanning can provide observations
of compatible nearby Bluetooth devices and beacons.

### Example Bluetooth Payload

```json
{
  "version": "3.0",
  "secret": "example-secret",
  "type": "Bluetooth",
  "data": {
    "networkId": "L_123456789",
    "startTime": "2026-11-30T10:00:00Z",
    "endTime": "2026-11-30T10:01:00Z",
    "reportingAps": [],
    "observations": [
      {
        "clientMac": "02:00:00:00:00:02",
        "name": null,
        "locations": [],
        "bleBeacons": [
          {
            "bleType": "iBeacon",
            "uuid": "00000000-0000-4000-8000-000000000001",
            "major": 1,
            "minor": 10,
            "txPower": -59
          }
        ],
        "latestRecord": {
          "time": "2026-11-30T10:00:30Z",
          "nearestApMac": "02:00:00:00:10:01",
          "nearestApRssi": -65
        }
      }
    ]
  }
}
```

### BLE-Specific Properties

| Property | Purpose |
|---|---|
| startTime | Reporting period start |
| endTime | Reporting period end |
| reportingAps | Participating AP information |
| bleBeacons | Detected beacon metadata |
| bleType | Beacon protocol |
| uuid | Beacon identifier |
| major | Beacon grouping value |
| minor | Beacon-specific value |
| txPower | Beacon transmission calibration or power metadata |

### Radio Type Normalisation

Cisco documentation uses both BLE and Bluetooth
terminology. The documented BLE JSON example uses
the type value Bluetooth.

A defensive parser can support both representations.

```python
RADIO_TYPES = {
    "wifi": "wifi",
    "bluetooth": "ble",
    "ble": "ble"
}

radio = RADIO_TYPES.get(
    str(payload.get("type", "")).lower()
)
```

### BLE Floor Plan Structure

Bluetooth location observations can represent floor
plan metadata as a nested object.

```json
{
  "floorPlan": {
    "id": "g_123456789",
    "name": "First Floor",
    "x": 12.5,
    "y": 8.3
  }
}
```

Do not assume WiFi and Bluetooth observation schemas
are identical.

## RSSI

Received Signal Strength Indicator (RSSI) measures
received radio signal strength.

RSSI is normally expressed in dBm.

| RSSI | Indicative Signal Strength |
|---|---|
| -30 dBm | Extremely strong |
| -50 dBm | Strong |
| -60 dBm | Good |
| -67 dBm | Moderate |
| -75 dBm | Weak |
| -85 dBm | Very weak |
| -90 dBm | Near detection limits |

These thresholds are illustrative and should be
calibrated for the actual radio environment.

### Identify Strongest AP

```python
records = location.get("rssiRecords") or []

valid_records = [
    record
    for record in records
    if record.get("rssi") is not None
]

strongest_ap = max(
    valid_records,
    key=lambda record: float(record["rssi"]),
    default=None
)
```

A value of -45 dBm is stronger than -75 dBm.

### Approximate Distance

A simplified log-distance propagation model:

```text
distance = 10 ^ ((reference_rssi - rssi) / (10 * n))
```

Where:

- reference_rssi is the measured RSSI at one metre.
- rssi is the observed RSSI.
- n is the environmental path-loss exponent.

```python
def estimate_distance(rssi, reference_rssi=-59, n=3):
    return 10 ** ((reference_rssi - rssi) / (10 * n))
```

RSSI-based distance is highly sensitive to walls,
interference, antenna orientation and device behaviour.

Do not treat it as a precise distance measurement.

## Location Accuracy

Meraki estimates client location using observations
from multiple access points.

Accuracy is affected by:

- AP placement.
- AP density.
- Floor plan alignment.
- Building construction.
- Radio interference.
- Client transmission frequency.
- Device orientation.
- Availability of multiple AP measurements.

### Suggested Location Classification

| Classification | Description |
|---|---|
| Estimated location | Usable calculated coordinates |
| AP proximity | Device associated with nearby AP |
| Unknown location | Insufficient location information |

Use the uncertainty indicator and AP metadata to
determine whether a location is suitable for analytics.

## Python Receiver

### Create Conda Environment

```bash
conda create -n meraki-scanning python=3.12 pip -y
conda activate meraki-scanning

python -m pip install flask boto3 pytest
```

For production, pin and lock dependency versions.

### Environment Variables

| Variable | Purpose |
|---|---|
| MERAKI_VALIDATOR | Dashboard validation string |
| MERAKI_SECRET | Shared authentication secret |
| MERAKI_NETWORK_IDS | Permitted network IDs |
| S3_BUCKET | Destination bucket |
| SQS_QUEUE_URL | Processing queue URL |
| AWS_DEFAULT_REGION | AWS region |

### Linux / macOS

```bash
export MERAKI_VALIDATOR="example-validator"
export MERAKI_SECRET="example-secret"
export MERAKI_NETWORK_IDS="L_123456789"
```

### Windows PowerShell

```powershell
$env:MERAKI_VALIDATOR = "example-validator"
$env:MERAKI_SECRET = "example-secret"
$env:MERAKI_NETWORK_IDS = "L_123456789"
```

Use a secrets manager for production credentials.

### Flask Receiver

```python
import hmac
import os

from flask import Flask, Response, request

app = Flask(__name__)

VALIDATOR = os.environ["MERAKI_VALIDATOR"]
SECRET = os.environ["MERAKI_SECRET"]

NETWORK_IDS = {
    value.strip()
    for value in os.environ["MERAKI_NETWORK_IDS"].split(",")
    if value.strip()
}

# Example receiver limit. Adjust for expected batch sizes.
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


@app.get("/meraki")
def validate():

    return Response(
        VALIDATOR,
        status=200,
        mimetype="text/plain"
    )


@app.post("/meraki")
def receive():

    if not request.is_json:
        return {"error": "JSON required"}, 415

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return {"error": "Invalid payload"}, 400

    supplied_secret = payload.get("secret")

    if (
        not isinstance(supplied_secret, str)
        or not hmac.compare_digest(
            supplied_secret.encode("utf-8"),
            SECRET.encode("utf-8")
        )
    ):
        return {"error": "Forbidden"}, 403

    version = str(payload.get("version", ""))

    if version.split(".")[0] != "3":
        return {"error": "Unsupported version"}, 400

    data = payload.get("data")

    if not isinstance(data, dict):
        return {"error": "Invalid data"}, 400

    network_id = data.get("networkId")
    observations = data.get("observations")

    if (
        not isinstance(network_id, str)
        or not isinstance(observations, list)
    ):
        return {"error": "Invalid data"}, 400

    if network_id not in NETWORK_IDS:
        return {"error": "Forbidden"}, 403

    radio_type = str(payload.get("type", "")).lower()

    if radio_type not in {"wifi", "ble", "bluetooth"}:
        return {"error": "Unsupported radio type"}, 400

    # Remove authentication material immediately.
    payload.pop("secret", None)

    # Local demonstration only.
    # Replace with durable ingestion in production.
    app.logger.info(
        "Accepted network=%s observations=%d",
        network_id,
        len(observations)
    )

    return {"status": "accepted"}, 200
```

This local example validates requests but does not
persist observation data.

### Run Flask Locally

```bash
flask --app app run --host 127.0.0.1 --port 5000
```

### Production WSGI Server

On Linux:

```bash
python -m pip install gunicorn

gunicorn \
    --workers 4 \
    --bind 0.0.0.0:5000 \
    app:app
```

Place the production server behind an appropriately
configured HTTPS reverse proxy or load balancer.

## Local Testing

### Test Validator

```bash
curl -i http://localhost:5000/meraki
```

Expected response:

```text
HTTP/1.1 200 OK

example-validator
```

### Test Observation Delivery

Save an example payload as payload.json.

```bash
curl -i \
    -X POST http://localhost:5000/meraki \
    -H "Content-Type: application/json" \
    --data-binary @payload.json
```

On Windows PowerShell, use curl.exe where necessary.

### Python HTTP Client

```python
import requests

payload = {
    "version": "3.0",
    "secret": "example-secret",
    "type": "WiFi",
    "data": {
        "networkId": "L_123456789",
        "observations": []
    }
}

response = requests.post(
    "http://localhost:5000/meraki",
    json=payload,
    timeout=10
)

print(response.status_code)
```

Install the requests dependency first:

```bash
python -m pip install requests
```

### Pytest Example

```python
def test_validator(client):

    response = client.get("/meraki")

    assert response.status_code == 200
    assert response.data == b"example-validator"


def test_invalid_secret(client):

    response = client.post(
        "/meraki",
        json={"secret": "incorrect"}
    )

    assert response.status_code == 403


def test_valid_payload(client):

    response = client.post(
        "/meraki",
        json={
            "version": "3.0",
            "secret": "example-secret",
            "type": "WiFi",
            "data": {
                "networkId": "L_123456789",
                "observations": []
            }
        }
    )

    assert response.status_code == 200
```

Example conftest.py:

```python
import pytest


@pytest.fixture
def client(monkeypatch):

    monkeypatch.setenv(
        "MERAKI_VALIDATOR", "example-validator"
    )

    monkeypatch.setenv(
        "MERAKI_SECRET", "example-secret"
    )

    monkeypatch.setenv(
        "MERAKI_NETWORK_IDS", "L_123456789"
    )

    from app import app

    app.config["TESTING"] = True

    return app.test_client()
```

Execute tests:

```bash
python -m pytest -v
```

## AWS Integration

### Reference Serverless Architecture

```mermaid
flowchart TD
    A[Meraki Access Points] --> B[Meraki Cloud]
    B -->|HTTPS| C[API Gateway]
    C --> D[Receiver Lambda]
    E[AWS Secrets Manager] --> D
    D --> F[(S3 Landing Bucket)]
    F -->|Object Created Event| G[SQS Queue]
    G --> H[Processing Lambda]
    G --> I[Dead Letter Queue]
    H --> J[(S3 Processed Data)]
    K[(AP Inventory)] --> H
    J --> L[AWS Glue Data Catalog]
    J --> M[Amazon Athena]
    L --> M
    M --> N[Occupancy Analytics]
    D --> O[CloudWatch]
    H --> O
```

### AWS Components

| Component | AWS Service |
|---|---|
| HTTPS endpoint | API Gateway |
| Request validation | Lambda |
| Secret management | Secrets Manager |
| Durable ingestion | Amazon S3 |
| Event buffering | Amazon SQS |
| Transformation | Lambda or ECS Fargate |
| AP metadata | RDS PostgreSQL or DynamoDB |
| Data lake | Amazon S3 |
| Data catalogue | AWS Glue |
| Query engine | Amazon Athena |
| Monitoring | Amazon CloudWatch |
| Encryption | AWS KMS |
| DNS | Amazon Route 53 |
| Certificates | AWS Certificate Manager |
| Infrastructure as code | Terraform |

### Ingestion Pattern

Prefer the following approach for variable-size
observation batches:

1. Receive the HTTPS request.
2. Validate the shared secret.
3. Validate the payload structure.
4. Remove authentication material.
5. Persist the payload to S3.
6. Return HTTP 200 after successful persistence.
7. Trigger asynchronous downstream processing.
8. Normalise and enrich observations.
9. Store processed data in the data lake.

This separates receipt of telemetry from downstream
processing and avoids coupling receiver latency to
analytics workloads.

### SQS Message Pattern

Rather than placing the entire observation payload
on SQS, send an S3 object reference.

```json
{
  "bucket": "meraki-landing",
  "key": "landing/date=2026-11-30/payload.json"
}
```

This avoids requiring every Meraki batch to fit
within the configured SQS message size limit.

Native S3 event notifications use their own event
schema rather than this simplified example.

## AWS Lambda Receiver

### Required Environment Variables

```text
MERAKI_SECRET_ARN
S3_BUCKET
MERAKI_NETWORK_IDS
```

### Secrets Manager Secret

Example secret structure:

```json
{
  "validator": "example-validator",
  "shared_secret": "example-secret"
}
```

### Lambda Function

The following example uses API Gateway HTTP API
payload format version 2.0.

```python
import base64
import hashlib
import hmac
import json
import logging
import os

from datetime import datetime, timezone

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client("s3")
secrets_manager = boto3.client("secretsmanager")

BUCKET = os.environ["S3_BUCKET"]
SECRET_ARN = os.environ["MERAKI_SECRET_ARN"]

NETWORK_IDS = {
    value.strip()
    for value in os.environ["MERAKI_NETWORK_IDS"].split(",")
    if value.strip()
}


def response(status, body="", content_type="text/plain"):

    return {
        "statusCode": status,
        "headers": {
            "Content-Type": content_type
        },
        "body": body
    }


def get_credentials():

    result = secrets_manager.get_secret_value(
        SecretId=SECRET_ARN
    )

    return json.loads(result["SecretString"])


def lambda_handler(event, context):

    method = (
        event.get("requestContext", {})
        .get("http", {})
        .get("method")
    )

    try:
        credentials = get_credentials()
    except Exception:
        logger.error("Unable to retrieve receiver credentials")
        return response(503, "Service unavailable")

    if method == "GET":

        return response(
            200,
            credentials["validator"]
        )

    if method != "POST":
        return response(405, "Method not allowed")

    try:

        body = event.get("body") or ""

        if event.get("isBase64Encoded"):
            body = base64.b64decode(body).decode("utf-8")

        payload = json.loads(body)

    except (ValueError, TypeError, UnicodeError):
        return response(400, "Invalid JSON")

    if not isinstance(payload, dict):
        return response(400, "Invalid payload")

    supplied_secret = payload.get("secret")

    if not isinstance(supplied_secret, str):
        return response(403, "Forbidden")

    if not hmac.compare_digest(
        supplied_secret.encode("utf-8"),
        credentials["shared_secret"].encode("utf-8")
    ):
        return response(403, "Forbidden")

    version = str(payload.get("version", ""))

    if version.split(".")[0] != "3":
        return response(400, "Unsupported version")

    data = payload.get("data")

    if not isinstance(data, dict):
        return response(400, "Invalid data")

    network_id = data.get("networkId")
    observations = data.get("observations")

    if (
        not isinstance(network_id, str)
        or not isinstance(observations, list)
    ):
        return response(400, "Invalid data")

    if network_id not in NETWORK_IDS:
        return response(403, "Forbidden")

    radio = {
        "wifi": "wifi",
        "bluetooth": "ble",
        "ble": "ble"
    }.get(str(payload.get("type", "")).lower())

    if radio is None:
        return response(400, "Unsupported radio type")

    # Never persist the authentication secret.
    payload.pop("secret", None)

    canonical_payload = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")

    payload_hash = hashlib.sha256(
        canonical_payload
    ).hexdigest()

    received_at = datetime.now(timezone.utc)

    key = (
        f"landing/"
        f"date={received_at:%Y-%m-%d}/"
        f"radio={radio}/"
        f"{payload_hash}.json"
    )

    try:

        s3.put_object(
            Bucket=BUCKET,
            Key=key,
            Body=canonical_payload,
            ContentType="application/json"
        )

    except Exception:

        logger.error("Unable to persist observation payload")

        return response(503, "Service unavailable")

    logger.info(
        "Accepted radio=%s observation_count=%d",
        radio,
        len(observations)
    )

    return response(200, "OK")
```

### Implementation Notes

- The payload hash provides a deterministic batch key.
- Identical deliveries on the same ingestion date
  target the same S3 object.
- S3 notifications can still be delivered more than once.
- Downstream processors must remain idempotent.
- Cross-date replay requires additional deduplication.
- Secrets Manager calls should be cached appropriately
  in higher-throughput production implementations.
- The landing bucket contains sensitive telemetry even
  after the authentication secret has been removed.

## Terraform

The following snippets illustrate key components.
They are not a complete deployable Terraform module.

### API Gateway HTTP API

```hcl
resource "aws_apigatewayv2_api" "meraki" {
  name          = "meraki-scanning-api"
  protocol_type = "HTTP"
}
```

### Lambda Integration

```hcl
resource "aws_apigatewayv2_integration" "meraki" {
  api_id                 = aws_apigatewayv2_api.meraki.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.receiver.invoke_arn
  payload_format_version = "2.0"
}
```

### GET Route

```hcl
resource "aws_apigatewayv2_route" "validator" {
  api_id    = aws_apigatewayv2_api.meraki.id
  route_key = "GET /meraki"

  target = "integrations/${aws_apigatewayv2_integration.meraki.id}"
}
```

### POST Route

```hcl
resource "aws_apigatewayv2_route" "receiver" {
  api_id    = aws_apigatewayv2_api.meraki.id
  route_key = "POST /meraki"

  target = "integrations/${aws_apigatewayv2_integration.meraki.id}"
}
```

### Deployment Stage

```hcl
resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.meraki.id
  name        = "$default"
  auto_deploy = true

  default_route_settings {
    throttling_burst_limit = 100
    throttling_rate_limit  = 50
  }
}
```

Throttling values are illustrative. Size them according
to the expected network count and delivery patterns.

### Lambda Invocation Permission

```hcl
resource "aws_lambda_permission" "api_gateway" {
  statement_id  = "AllowMerakiAPIGateway"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.receiver.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.meraki.execution_arn}/*/*/meraki"
}
```

### Landing Bucket

```hcl
resource "aws_s3_bucket" "landing" {
  bucket = var.landing_bucket_name
}
```

### Block Public Access

```hcl
resource "aws_s3_bucket_public_access_block" "landing" {
  bucket = aws_s3_bucket.landing.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
```

### Server-Side Encryption

```hcl
resource "aws_s3_bucket_server_side_encryption_configuration" "landing" {
  bucket = aws_s3_bucket.landing.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
      kms_master_key_id = var.kms_key_arn
    }

    bucket_key_enabled = true
  }
}
```

### Processing Queue

```hcl
resource "aws_sqs_queue" "dlq" {
  name                      = "meraki-processing-dlq"
  message_retention_seconds = 1209600
  sqs_managed_sse_enabled   = true
}

resource "aws_sqs_queue" "processing" {
  name                       = "meraki-processing"
  visibility_timeout_seconds = 360
  message_retention_seconds  = 345600
  sqs_managed_sse_enabled    = true

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dlq.arn
    maxReceiveCount     = 5
  })
}
```

### S3 to SQS Queue Policy

```hcl
resource "aws_sqs_queue_policy" "processing" {
  queue_url = aws_sqs_queue.processing.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"

      Principal = {
        Service = "s3.amazonaws.com"
      }

      Action   = "sqs:SendMessage"
      Resource = aws_sqs_queue.processing.arn

      Condition = {
        ArnEquals = {
          "aws:SourceArn" = aws_s3_bucket.landing.arn
        }

        StringEquals = {
          "aws:SourceAccount" = var.aws_account_id
        }
      }
    }]
  })
}
```

### S3 Event Notification

```hcl
resource "aws_s3_bucket_notification" "landing" {
  bucket = aws_s3_bucket.landing.id

  queue {
    queue_arn     = aws_sqs_queue.processing.arn
    events        = ["s3:ObjectCreated:*"]
    filter_prefix = "landing/"
    filter_suffix = ".json"
  }

  depends_on = [
    aws_sqs_queue_policy.processing
  ]
}
```

### Processing Lambda Event Source

```hcl
resource "aws_lambda_event_source_mapping" "processing" {
  event_source_arn = aws_sqs_queue.processing.arn
  function_name    = aws_lambda_function.processor.arn

  batch_size = 10

  function_response_types = [
    "ReportBatchItemFailures"
  ]
}
```

Configure the SQS visibility timeout relative to the
processing Lambda timeout and batching configuration.

### Receiver IAM Permissions

| Action | Resource |
|---|---|
| secretsmanager:GetSecretValue | Receiver secret |
| s3:PutObject | Landing bucket prefix |
| kms:GenerateDataKey | Artifact encryption key |
| logs:CreateLogGroup | CloudWatch Logs |
| logs:CreateLogStream | CloudWatch Logs |
| logs:PutLogEvents | CloudWatch Logs |

Additional KMS permissions may be required depending
on encryption and upload behaviour.

### Processor IAM Permissions

| Action | Resource |
|---|---|
| sqs:ReceiveMessage | Processing queue |
| sqs:DeleteMessage | Processing queue |
| sqs:GetQueueAttributes | Processing queue |
| s3:GetObject | Landing bucket prefix |
| s3:PutObject | Processed data prefix |
| kms:Decrypt | Source encryption key |
| kms:GenerateDataKey | Destination encryption key |

Also grant the required permissions for metadata
storage and CloudWatch logging.

### Receiver Endpoint Output

```hcl
output "meraki_receiver_url" {
  value = "${aws_apigatewayv2_api.meraki.api_endpoint}/meraki"
}
```

Configure the output URL as the Meraki receiver URL.

## Data Normalisation

Convert vendor-specific payloads into a consistent
internal representation.

### Example Normalised Observation

```json
{
  "schema_version": "1.0",
  "source": "cisco-meraki",
  "radio_type": "wifi",
  "network_id": "L_123456789",
  "device_id": "pseudonymised-device-id",
  "building_id": "building-001",
  "floor_id": "floor-001",
  "ap_mac": "02:00:00:00:10:01",
  "rssi": -48,
  "observed_at": "2026-11-30T10:00:30Z",
  "ingested_at": "2026-11-30T10:02:00Z"
}
```

### MAC Address Pseudonymisation

Use a keyed HMAC rather than an unsalted MAC hash.

```python
import hashlib
import hmac
import re


def pseudonymise_mac(mac_address, key):

    normalised = re.sub(
        r"[:-]",
        "",
        mac_address.lower()
    )

    if not re.fullmatch(r"[0-9a-f]{12}", normalised):
        raise ValueError("Invalid MAC address")

    return hmac.new(
        key,
        normalised.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
```

Keep the pseudonymisation key separate from the
Meraki authentication secret.

Define the scope of the key according to the
approved analytics and privacy requirements.

### Numeric Conversion

```python
def safe_float(value):

    try:
        return float(value)

    except (ValueError, TypeError):
        return None


def safe_int(value):

    try:
        return int(value)

    except (ValueError, TypeError):
        return None
```

### Floor Plan Normalisation

```python
def normalise_floor_plan(location):

    floor_plan = location.get("floorPlan")

    if not isinstance(floor_plan, dict):
        floor_plan = {}

    return {
        "floor_id": (
            location.get("floorPlanId")
            or floor_plan.get("id")
        ),
        "floor_name": (
            location.get("floorPlanName")
            or floor_plan.get("name")
        ),
        "x": safe_float(
            location.get("x", floor_plan.get("x"))
        ),
        "y": safe_float(
            location.get("y", floor_plan.get("y"))
        )
    }
```

### Latest Observation Extraction

```python
def extract_latest_records(payload, pseudonym_key):

    data = payload["data"]

    radio = {
        "wifi": "wifi",
        "bluetooth": "ble",
        "ble": "ble"
    }[payload["type"].lower()]

    for observation in data.get("observations", []):

        mac = observation.get("clientMac")
        latest = observation.get("latestRecord") or {}

        if not mac or not isinstance(latest, dict):
            continue

        if not latest.get("time"):
            continue

        yield {
            "network_id": data["networkId"],
            "radio_type": radio,
            "device_id": pseudonymise_mac(
                mac,
                pseudonym_key
            ),
            "observed_at": latest["time"],
            "ap_mac": latest.get("nearestApMac"),
            "rssi": safe_int(
                latest.get("nearestApRssi")
            )
        }
```

This example extracts latest AP presence records only.
Process the locations array separately if historical
location estimates are required.

### Deduplication

A possible observation identity consists of:

```text
network_id + radio_type + device_id + timestamp + ap_mac
```

```python
def observation_id(observation):

    fields = [
        observation["network_id"],
        observation["radio_type"],
        observation["device_id"],
        observation["observed_at"],
        observation.get("ap_mac") or ""
    ]

    return hashlib.sha256(
        "|".join(fields).encode("utf-8")
    ).hexdigest()
```

Choose an identity appropriate to the observation
granularity and analytics requirements.

## Data Lake Integration

### Layered Architecture

```mermaid
flowchart LR
    A[Meraki Payload] --> B[Landing Layer]
    B --> C[Normalisation]
    C --> D[Enrichment]
    D --> E[Processed Layer]
    E --> F[Aggregation]
    F --> G[Analytics Layer]
```

| Layer | Purpose | Format |
|---|---|---|
| Landing | Authenticated vendor payload | JSON |
| Processed | Normalised and pseudonymised observations | Parquet |
| Analytics | Aggregated occupancy metrics | Parquet |
| Reporting | Business-level metrics | SQL / BI |

### Example S3 Partitioning

```text
s3://meraki-data-lake/
├── landing/
│   └── date=2026-11-30/
│       └── radio=wifi/
│           └── payload.json
├── processed/
│   └── year=2026/
│       └── month=11/
│           └── day=30/
│               └── observations.parquet
└── analytics/
    └── year=2026/
        └── month=11/
            └── day=30/
                └── occupancy.parquet
```

Use ingestion time for landing partitions and
observation event time for analytics partitions.

### AP Inventory Enrichment

Maintain a reference dataset mapping access points
to physical locations.

| Field | Example |
|---|---|
| ap_mac | 02:00:00:00:10:01 |
| network_id | L_123456789 |
| building_id | building-001 |
| floor_id | floor-001 |
| zone_id | meeting-area |
| ap_name | First Floor North |
| active | true |

Example PostgreSQL table:

```sql
CREATE TABLE access_points (
    ap_mac VARCHAR(17) PRIMARY KEY,
    network_id VARCHAR(100) NOT NULL,
    building_id VARCHAR(100) NOT NULL,
    floor_id VARCHAR(100),
    zone_id VARCHAR(100),
    ap_name VARCHAR(255),
    active BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
```

Normalise AP MAC addresses consistently before joins.

Maintain historical mappings where APs can be moved
between buildings or floors.

## Occupancy Analytics

### Important Distinction

```text
Observed devices != Number of people
```

Device observations must not be presented as exact
human occupancy counts.

Factors affecting the relationship include:

- Multiple devices per person.
- People carrying no detectable devices.
- MAC address randomisation.
- Stationary infrastructure devices.
- Devices outside the building.
- Sleeping or inactive devices.
- Radio coverage gaps.
- Delayed observations.

### Occupancy Processing Pipeline

```mermaid
flowchart LR
    A[Observations] --> B[Deduplication]
    B --> C[Signal Filtering]
    C --> D[Infrastructure Filtering]
    D --> E[Building Enrichment]
    E --> F[Presence Window]
    F --> G[Device Count]
    G --> H[Calibrated Occupancy Estimate]
```

### Illustrative Filtering Parameters

| Parameter | Example |
|---|---|
| Minimum RSSI | -75 dBm |
| Presence window | 10 minutes |
| Minimum observations | 2 |
| Aggregation interval | 15 minutes |
| Maximum location uncertainty | 10 metres |

These are application-level starting assumptions,
not Cisco-defined defaults.

Calibrate them against the deployment environment
and independently measured occupancy.

### Count Observed Devices

Example Athena query for 15-minute observation buckets.

Assumes observed_at is a UTC timestamp column.

```sql
SELECT
    building_id,

    date_trunc('hour', observed_at)
        + INTERVAL '15' MINUTE
        * CAST(
            floor(minute(observed_at) / 15.0)
            AS BIGINT
        ) AS observation_window,

    COUNT(DISTINCT device_id) AS observed_devices

FROM processed_observations

WHERE radio_type = 'wifi'
    AND rssi >= -75
    AND building_id IS NOT NULL

GROUP BY 1, 2

ORDER BY observation_window;
```

This produces distinct observed-device counts rather
than actual human occupancy.

### Calculate Building Utilisation

```text
Estimated utilisation =
    Estimated occupancy / Building capacity * 100
```

Use a calibrated occupancy estimate in the numerator,
not an unadjusted wireless device count.

### Data Quality Indicators

| Metric | Purpose |
|---|---|
| Active reporting networks | Detect missing network telemetry |
| Active AP coverage | Detect infrastructure gaps |
| Latest observation age | Measure data freshness |
| Unknown building percentage | Detect mapping problems |
| Duplicate observation percentage | Measure replay or duplication |
| Location availability | Assess coordinate completeness |
| Signal strength distribution | Support threshold calibration |

## Meraki Dashboard API

The Dashboard API can complement Scanning API
telemetry with infrastructure metadata.

### Base URL

```text
https://api.meraki.com/api/v1
```

### Authentication

```http
Authorization: Bearer YOUR_API_KEY
```

Alternatively:

```http
X-Cisco-Meraki-API-Key: YOUR_API_KEY
```

The Dashboard API key is independent of the
Scanning API receiver shared secret.

### Useful Endpoints

| Method | Endpoint |
|---|---|
| GET | /organizations |
| GET | /organizations/{organizationId}/networks |
| GET | /organizations/{organizationId}/devices |
| GET | /networks/{networkId}/devices |
| GET | /networks/{networkId}/floorPlans |
| GET | /devices/{serial} |
| GET | /organizations/{organizationId}/wireless/location/scanning/receivers |
| POST | /organizations/{organizationId}/wireless/location/scanning/receivers |

Endpoint availability can depend on API version,
permissions and supported network features.

### Install Python SDK

```bash
python -m pip install meraki
```

### Configure API Key

```bash
export MERAKI_DASHBOARD_API_KEY="your-api-key"
```

### Initialise SDK

```python
import os
import meraki

dashboard = meraki.DashboardAPI(
    api_key=os.environ["MERAKI_DASHBOARD_API_KEY"],
    output_log=False,
    print_console=False
)
```

### List Organisations

```python
organizations = (
    dashboard.organizations.getOrganizations()
)

for organization in organizations:

    print(
        organization["id"],
        organization["name"]
    )
```

### List Networks

```python
networks = (
    dashboard.organizations.getOrganizationNetworks(
        organizationId="ORGANIZATION_ID",
        total_pages="all"
    )
)
```

### List Network Devices

```python
devices = dashboard.networks.getNetworkDevices(
    networkId="NETWORK_ID"
)

for device in devices:

    print(
        device.get("mac"),
        device.get("serial"),
        device.get("name"),
        device.get("model")
    )
```

### Retrieve Floor Plans

```python
floor_plans = dashboard.networks.getNetworkFloorPlans(
    networkId="NETWORK_ID"
)
```

### Configure Scanning API Receiver

Example request for the organisation-level receiver
management endpoint.

```bash
curl -X POST \
    "https://api.meraki.com/api/v1/organizations/${ORG_ID}/wireless/location/scanning/receivers" \
    -H "Authorization: Bearer ${MERAKI_DASHBOARD_API_KEY}" \
    -H "Content-Type: application/json" \
    --data-binary @receiver.json
```

Example receiver.json:

```json
{
  "network": {
    "id": "L_123456789"
  },
  "url": "https://telemetry.example.com/meraki",
  "version": "3",
  "radio": {
    "type": "Wi-Fi"
  },
  "sharedSecret": "example-secret"
}
```

Generate the real request securely rather than storing
a production shared secret in source control.

### Dashboard API Rate Limiting

Handle:

- HTTP 429 responses.
- Retry-After headers.
- Pagination.
- Transient HTTP 5xx responses.
- Exponential backoff.
- Organisation-level request budgets.

These concerns apply to outbound Dashboard API calls,
not incoming Scanning API webhook requests.

## Monitoring

### Recommended CloudWatch Metrics

| Metric | Purpose |
|---|---|
| PayloadsReceived | Receiver throughput |
| PayloadsAccepted | Successful ingestion |
| PayloadsRejected | Invalid or unauthorised requests |
| ObservationsReceived | Observation volume |
| InvalidSecretCount | Authentication failures |
| UnsupportedVersionCount | Schema incompatibility |
| ProcessingErrors | Downstream failures |
| DuplicateCount | Replayed observations |
| UnknownAccessPointCount | Missing AP mappings |
| ObservationLagSeconds | Data freshness |
| DeadLetterQueueDepth | Failed processing backlog |

### Recommended Alarms

| Alarm | Condition |
|---|---|
| Receiver errors | Elevated API Gateway 5xx responses |
| Lambda errors | Repeated invocation failures |
| Lambda throttling | Invocations exceeding concurrency |
| Queue age | Oldest message exceeds processing SLA |
| DLQ depth | Messages present in DLQ |
| Missing telemetry | No observations within expected window |
| Authentication failures | Abnormal rejection rate |
| Unknown APs | Unexpected inventory mismatch |

Missing telemetry alerts should account for expected
delivery variability and genuine periods of inactivity.

### CloudWatch Logs Insights

Find receiver errors:

```sql
fields @timestamp, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 100
```

Count accepted payloads:

```sql
fields @timestamp, @message
| filter @message like /Accepted/
| stats count(*) as payloads by bin(5m)
```

Calculate Lambda execution duration:

```sql
filter @type = "REPORT"
| stats
    avg(@duration),
    max(@duration),
    pct(@duration, 95)
    by bin(5m)
```

### AWS CLI Diagnostics

```bash
aws logs tail /aws/lambda/meraki-receiver --follow
```

```bash
aws s3 ls s3://meraki-landing/ --recursive
```

```bash
aws sqs get-queue-attributes \
    --queue-url "$SQS_QUEUE_URL" \
    --attribute-names All
```

```bash
aws lambda get-function-configuration \
    --function-name meraki-receiver
```

## Security and Privacy

### Receiver Security

- Require HTTPS.
- Use a publicly trusted TLS certificate.
- Validate the shared secret for every POST.
- Use constant-time secret comparisons.
- Restrict accepted network identifiers.
- Validate supported API versions.
- Restrict request sizes.
- Implement API Gateway throttling.
- Avoid exposing detailed internal error messages.
- Apply least-privilege IAM policies.
- Store authentication values in Secrets Manager.
- Establish secret rotation procedures.
- Monitor abnormal ingestion behaviour.

The shared secret is included in the payload. It is
not a cryptographic signature of the request body.

Implement application-level replay detection where
required.

### Sensitive Observation Properties

| Property | Consideration |
|---|---|
| clientMac | Persistent or semi-persistent device identifier |
| userId | Potential direct personal identifier |
| ipv4 | Network identifier |
| ipv6 | Network identifier |
| ssid | Potentially sensitive network information |
| lat / lng | Physical location information |
| floorPlanId | Internal location information |
| timestamps | Behavioural and presence information |
| BLE identifiers | Potential persistent device identifiers |

### Data Minimisation

For aggregate building occupancy, the application
may not require:

- Usernames.
- Email addresses.
- Client IP addresses.
- Exact geographic coordinates.
- Raw client MAC addresses.
- Detailed individual movement histories.

Remove unnecessary fields as early as practical.

### UK GDPR Considerations

- Establish a lawful basis for processing.
- Define and document the processing purpose.
- Assess whether a DPIA is required.
- Provide appropriate privacy information.
- Minimise the personal information collected.
- Apply appropriate retention periods.
- Restrict access to observation-level telemetry.
- Prefer aggregate reporting where possible.
- Assess international data transfers.
- Document data controller and processor responsibilities.

Pseudonymised data can remain personal data.

Pseudonymisation alone does not establish GDPR
compliance or make a dataset anonymous.

### Logging

Never log:

- Shared secrets.
- API keys.
- Authentication headers.
- Entire observation payloads.
- Unnecessary raw device identifiers.
- User identity fields.

Prefer operational metadata:

```json
{
  "event": "payload_accepted",
  "radio": "wifi",
  "observation_count": 150,
  "status": "success"
}
```

### Retention Policy

Define retention periods based on documented
operational and legal requirements.

Apply independent retention policies to:

- Landing payloads.
- Processed observations.
- Aggregate occupancy statistics.
- Operational logs.
- Backups.
- Failed processing messages.

## Troubleshooting

| Problem | Possible Cause |
|---|---|
| Validator fails | Incorrect validator response |
| HTTP 403 | Secret or network mismatch |
| HTTP 404 | Incorrect receiver path |
| HTTP 405 | GET or POST route missing |
| HTTP 413 | Payload exceeds receiver limit |
| HTTP 429 | API Gateway throttling |
| HTTP 502 | Invalid Lambda integration response |
| HTTP 503 | Storage or secrets service failure |
| No observations | Scanning disabled or AP reporting issue |
| Empty locations | Insufficient location measurements |
| Unknown floor | Missing floor plan or AP inventory |
| Inflated counts | Duplicate or randomised device identifiers |
| Low device counts | Radio coverage or client inactivity |
| Incorrect building | Outdated AP inventory mapping |
| Missing BLE data | BLE scanning or hardware configuration |
| Processing backlog | Insufficient downstream throughput |

### Verify Receiver Connectivity

```bash
curl -i https://telemetry.example.com/meraki
```

Avoid copying validator output into shared logs.

### Verify TLS Certificate

```bash
openssl s_client \
    -connect telemetry.example.com:443 \
    -servername telemetry.example.com
```

### Verify DNS

```bash
nslookup telemetry.example.com
```

### Check API Gateway Endpoint

```bash
aws apigatewayv2 get-apis
```

### Check Lambda Logs

```bash
aws logs tail \
    /aws/lambda/meraki-receiver \
    --since 1h
```

### Check S3 Permissions

```bash
aws sts get-caller-identity
```

```bash
aws s3 ls s3://meraki-landing/
```

### Common Integration Errors

1. Confusing the validator with the shared secret.
2. Returning the validator as JSON.
3. Configuring different GET and POST URL paths.
4. Assuming all observations contain coordinates.
5. Assuming all RSSI values are integers.
6. Parsing v3 payloads using a v2 schema.
7. Logging entire payloads containing secrets.
8. Assuming one device represents one person.
9. Processing large batches synchronously.
10. Ignoring duplicate or delayed observations.
11. Assuming fixed delivery intervals.
12. Treating pseudonymised data as anonymous.

## Best Practices

### Architecture

- Separate ingestion from data processing.
- Persist accepted payloads durably.
- Use asynchronous processing.
- Implement dead letter queues.
- Design for horizontal scalability.
- Use infrastructure as code.
- Maintain independent environment configurations.
- Implement automated deployment pipelines.

### Data Engineering

- Version the internal observation schema.
- Normalise vendor-specific fields.
- Process observation timestamps in UTC.
- Distinguish event time from ingestion time.
- Implement observation-level deduplication.
- Maintain historical AP inventory mappings.
- Support missing and nullable properties.
- Use columnar storage for analytical workloads.
- Monitor data completeness and freshness.

### Analytics

- Distinguish device presence from human occupancy.
- Calibrate signal thresholds per building.
- Validate estimates using independent measurements.
- Account for device randomisation.
- Filter stationary infrastructure devices.
- Avoid publishing unjustified precision.
- Report uncertainty and data quality.

### Security

- Use encrypted transport and storage.
- Keep secrets outside source control.
- Pseudonymise device identifiers.
- Minimise personal information.
- Apply least-privilege access.
- Monitor authentication failures.
- Implement approved retention policies.

### Testing

- Maintain synthetic payload fixtures.
- Test WiFi and Bluetooth independently.
- Test empty observation batches.
- Test missing and nullable fields.
- Test numeric strings.
- Test unsupported API versions.
- Test invalid authentication.
- Test large batches.
- Test duplicate deliveries.
- Test downstream service failures.

## Suggested Repository Structure

```text
meraki-integration/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
├── infrastructure/
│   └── terraform/
│       ├── main.tf
│       ├── variables.tf
│       ├── outputs.tf
│       └── modules/
├── src/
│   ├── receiver/
│   │   └── handler.py
│   ├── processor/
│   │   └── handler.py
│   ├── enrichment/
│   └── common/
├── schemas/
│   ├── meraki-v3.json
│   └── normalised-observation.json
├── tests/
│   ├── fixtures/
│   │   ├── wifi.json
│   │   └── bluetooth.json
│   ├── unit/
│   └── integration/
├── sql/
├── docs/
├── environment.yml
├── requirements.txt
├── .gitignore
└── README.md
```

## References

- [Meraki Scanning API](https://developer.cisco.com/meraki/scanning-api/)
- [Scanning API v3 Overview](https://developer.cisco.com/meraki/scanning-api/overview/)
- [Scanning API v3 Payloads](https://developer.cisco.com/meraki/scanning-api/3-0/)
- [Enable Scanning API](https://developer.cisco.com/meraki/scanning-api/enable-scanning-api/)
- [Bluetooth Scanning](https://developer.cisco.com/meraki/scanning-api/bluetooth-scanning/)
- [Python Receiver Example](https://developer.cisco.com/meraki/build/scanning-api-receiver-with-python/)
- [Meraki Dashboard API](https://developer.cisco.com/meraki/api-v1/)
- [Create Scanning API Receiver](https://developer.cisco.com/meraki/api-v1/create-organization-wireless-location-scanning-receiver/)
- [Meraki Python SDK](https://github.com/meraki/dashboard-api-python)
- [AWS API Gateway](https://docs.aws.amazon.com/apigateway/)
- [AWS Lambda](https://docs.aws.amazon.com/lambda/)
- [Amazon SQS](https://docs.aws.amazon.com/sqs/)
- [Amazon Athena](https://docs.aws.amazon.com/athena/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [ICO UK GDPR Guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/)
