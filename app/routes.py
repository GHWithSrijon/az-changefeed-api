from __future__ import annotations

from datetime import datetime
from http import HTTPStatus

from flask import Blueprint, current_app, jsonify, request

bp = Blueprint("changefeed", __name__)


def _parse_datetime(value: str | None, param_name: str):
    """Parse an ISO-8601 datetime string; return 400 on failure."""
    if value is None:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        from flask import abort
        abort(
            HTTPStatus.BAD_REQUEST,
            description=f"Invalid datetime format for '{param_name}'. Use ISO-8601 (e.g. 2024-01-01T00:00:00Z).",
        )


@bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@bp.get("/events")
def list_events():
    """
    Query Azure Blob Change Feed events.

    Query parameters:
      start             ISO-8601 datetime — beginning of the time window
      end               ISO-8601 datetime — end of the time window
      continuation_token  Opaque token returned by a previous response for pagination
      limit             Max events to return (default: DEFAULT_PAGE_LIMIT, max: MAX_PAGE_LIMIT)
    """
    cfg = current_app.config

    # --- parse & validate limit ---
    raw_limit = request.args.get("limit", cfg["DEFAULT_PAGE_LIMIT"])
    try:
        limit = int(raw_limit)
    except (TypeError, ValueError):
        return jsonify({"error": "'limit' must be an integer"}), HTTPStatus.BAD_REQUEST

    if limit < 1:
        return jsonify({"error": "'limit' must be >= 1"}), HTTPStatus.BAD_REQUEST
    if limit > cfg["MAX_PAGE_LIMIT"]:
        return (
            jsonify({"error": f"'limit' cannot exceed {cfg['MAX_PAGE_LIMIT']}"}),
            HTTPStatus.BAD_REQUEST,
        )

    start = _parse_datetime(request.args.get("start"), "start")
    end = _parse_datetime(request.args.get("end"), "end")
    continuation_token = request.args.get("continuation_token")

    service = current_app.extensions["changefeed_service"]

    try:
        result = service.get_events(
            start=start,
            end=end,
            continuation_token=continuation_token,
            limit=limit,
        )
    except Exception as exc:
        current_app.logger.exception("Failed to fetch change feed events")
        return jsonify({"error": str(exc)}), HTTPStatus.INTERNAL_SERVER_ERROR

    return jsonify(result), HTTPStatus.OK
