from typing import Any
from flask import jsonify
from logging import getLogger

logger = getLogger(__name__)

def success_response(data: Any) -> Any:
    resp = {"status": "ok"}

    if data is not None:
        resp["data"] = data

    return jsonify(resp)

def error_response(code: int = 500, message: str = "Unexpected error", exc: Exception | None = None) -> Any:
    resp = {"status": "error", "message": message}

    if exc is not None:
        logger.error(exc)
        resp["detail"] = str(exc)

    return jsonify(resp), code