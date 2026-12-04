from flask import Blueprint, jsonify
from src.api.response import success_response

health_bp = Blueprint("health", __name__)

@health_bp.get("/health")
def health():
    return success_response()