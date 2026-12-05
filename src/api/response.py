from typing import Any
from flask import jsonify
from logging import getLogger
from pydantic import ValidationError
from src.db import DeclarativeBase
from src.repositories.pagination import PaginatedData

logger = getLogger(__name__)

def success_response(data: Any | None = None, code: int = 200) -> Any:
    resp = {"status": "ok"}

    def _serialize(obj: Any) -> Any:
        if obj is not None:
            if isinstance(obj, DeclarativeBase):
                return obj.to_dict()
            elif isinstance(obj, list) and len(obj) > 0 and isinstance(obj[0], DeclarativeBase):
                return [_serialize(item) for item in obj]
            elif isinstance(obj, PaginatedData):
                return {
                    "page": obj.page,
                    "page_size": obj.page_size,
                    "total_records": obj.total_records,
                    "items": _serialize(obj.items)
                }

        return obj

    resp["data"] = _serialize(data)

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
