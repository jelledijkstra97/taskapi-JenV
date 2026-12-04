from flask import Blueprint, jsonify
from src.models.task import Task
from src.api.response import success_response, error_response

def create_tasks_blueprint(session_factory):
    bp = Blueprint('tasks', __name__, url_prefix='/tasks')

    @bp.route('/')
    def list():
        try:
            with session_factory() as session:
                tasks = session.query(Task).all()

            return success_response(tasks)
        except Exception as e:
            return error_response(exc=e)

    return bp