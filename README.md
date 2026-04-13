# az-changefeed-api

Flask API wrapper around [Azure Blob Storage Change Feed](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blob-change-feed).

Deployed within an Azure VNet with Private Endpoint access to the storage account. Authenticates via Service Principal.

## Requirements

- Python 3.11+
- Azure CLI (for setup script)
- Storage account with Change Feed enabled

## Setup

```bash
# 1. Provision Azure resources and generate .env
./scripts/setup_azure.sh

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
python run.py
```

## Configuration

All config is via environment variables (`.env` for local dev, injected in Azure).

| Variable | Required | Description |
|---|---|---|
| `AZURE_TENANT_ID` | yes | Service Principal tenant |
| `AZURE_CLIENT_ID` | yes | Service Principal client ID |
| `AZURE_CLIENT_SECRET` | yes | Service Principal secret |
| `AZURE_STORAGE_ACCOUNT_URL` | yes* | Full blob endpoint URL |
| `AZURE_STORAGE_ACCOUNT_NAME` | yes* | Account name (if URL not set) |
| `DEFAULT_PAGE_LIMIT` | no | Events per page, default `100` |
| `MAX_PAGE_LIMIT` | no | Max allowed limit, default `1000` |

\* Set one of `AZURE_STORAGE_ACCOUNT_URL` or `AZURE_STORAGE_ACCOUNT_NAME`.

## API

### `GET /health`

```json
{ "status": "ok" }
```

### `GET /events`

Query change feed events.

**Query parameters:**

| Parameter | Description |
|---|---|
| `start` | ISO-8601 start datetime (e.g. `2024-01-01T00:00:00Z`) |
| `end` | ISO-8601 end datetime |
| `limit` | Max events to return (default: 100) |
| `continuation_token` | Token from previous response for next page |

**Response:**

```json
{
  "events": [...],
  "continuation_token": "<token or null>",
  "count": 42
}
```

Pass `continuation_token` back as a query parameter to fetch the next page. A `null` token means no more pages.

## Production

```bash
gunicorn "run:app" --bind 0.0.0.0:8080 --workers 2
```
