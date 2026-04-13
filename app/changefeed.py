from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from azure.identity import ClientSecretCredential
from azure.storage.blob.changefeed import ChangeFeedClient


def _utc(dt: datetime) -> datetime:
    """Ensure a datetime is UTC-aware."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class ChangeFeedService:
    def __init__(self, account_url: str, tenant_id: str, client_id: str, client_secret: str) -> None:
        credential = ClientSecretCredential(
            tenant_id=tenant_id,
            client_id=client_id,
            client_secret=client_secret,
        )
        self._client = ChangeFeedClient(account_url=account_url, credential=credential)

    def get_events(
        self,
        *,
        start: datetime | None = None,
        end: datetime | None = None,
        continuation_token: str | None = None,
        limit: int = 100,
    ) -> dict[str, Any]:
        """
        Fetch change feed events.

        Supports filtering by time range and cursor-based pagination via
        continuation_token. Returns at most `limit` events per call.

        Returns:
            {
                "events": [...],
                "continuation_token": "<opaque string> | null",
                "count": <int>
            }
        """
        kwargs: dict[str, Any] = {}

        if continuation_token:
            kwargs["continuation_token"] = continuation_token
        else:
            if start:
                kwargs["start_time"] = _utc(start)
            if end:
                kwargs["end_time"] = _utc(end)

        page_iterator = self._client.list_changes(**kwargs).by_page()

        events: list[dict[str, Any]] = []
        last_token: str | None = None

        for page in page_iterator:
            for event in page:
                if len(events) >= limit:
                    break
                events.append(_serialize_event(event))
            last_token = page_iterator.continuation_token
            if len(events) >= limit:
                break

        return {
            "events": events,
            "continuation_token": last_token if len(events) >= limit else None,
            "count": len(events),
        }


def _serialize_value(v: Any) -> Any:
    """Recursively make a value JSON-serializable."""
    if isinstance(v, datetime):
        return v.isoformat()
    if isinstance(v, dict):
        return {k: _serialize_value(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_serialize_value(i) for i in v]
    # For SDK model objects, recurse into their __dict__
    if hasattr(v, "__dict__") and not isinstance(v, type):
        return {k: _serialize_value(val) for k, val in vars(v).items() if not k.startswith("_")}
    return v


def _serialize_event(event: Any) -> dict[str, Any]:
    """Convert a ChangeFeed event to a JSON-serializable dict."""
    if isinstance(event, dict):
        return {k: _serialize_value(v) for k, v in event.items()}
    return {k: _serialize_value(v) for k, v in vars(event).items() if not k.startswith("_")}
