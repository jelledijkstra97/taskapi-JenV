from typing import Any
from flask import jsonify
from logging import getLogger
from pydantic import ValidationError
from src.db import DeclarativeBase

logger = getLogger(__name__)

def success_response(data: Any, code: int = 200) -> Any:
    resp = {"status": "ok"}

    if data is not None:
        if isinstance(data, DeclarativeBase):
            data = data.to_dict()
        elif isinstance(data, list) and len(data) > 0 and isinstance(data[0], DeclarativeBase):
            data = [item.to_dict() for item in data]

        resp["data"] = data

    return jsonify(resp), code

def error_response(code: int = 500, message: str = "Unexpected error", exc: Exception | None = None) -> Any:
    resp = {"status": "error", "message": message}

    if exc is not None:
        logger.error(exc)
        resp["detail"] = str(exc)

    return jsonify(resp), code

def validation_error_response(e: ValidationError) -> Any:
    resp = {
        "status": "error",
        "message": "Invalid data",
        "detail": e.errors()
    }

    return jsonify(resp), 400
