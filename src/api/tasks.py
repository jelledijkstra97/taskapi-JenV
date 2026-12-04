from flask import Blueprint, jsonify, request
from src.models.task import Task
from src.api.response import success_response, error_response, validation_error_response
from pydantic import BaseModel, ValidationError, MISSING
from datetime import datetime

class CreateTaskRequest(BaseModel):
    """Input model for creating a task"""

    name: str
    deadline: datetime | None = None

class UpdateTaskRequest(BaseModel):
    """Input model for updating a task"""

    name: str | MISSING = MISSING
    deadline: datetime | None | MISSING = MISSING

def create_tasks_blueprint(session_factory):
    """Route group for all task endpoints"""

    bp = Blueprint('tasks', __name__, url_prefix='/tasks')

    @bp.post('/')
    def create():
        # Validate the request
        # If any of the required fields are missing or fields have wrong types, return 400
        try:
            data: CreateTaskRequest = CreateTaskRequest.model_validate(request.get_json())
        except ValidationError as e:
            return validation_error_response(e)

        with session_factory() as session:
            task = Task(**data.model_dump())
            session.add(task)
            session.commit()

        return success_response(task)

    @bp.get('/')
    def list():
        with session_factory() as session:
            tasks = session.query(Task).all()

        return success_response(tasks)

    @bp.get('/<task_id>')
    def get(task_id: int):
        with session_factory() as session:
            task = session.query(Task).filter(Task.id == task_id).first()
            if task is None:
                return error_response(404, 'Task not found')

        return success_response(task)

    @bp.delete('/<task_id>')
    def delete(task_id: int):
        with session_factory() as session:
            # Check if the task exists
            task = session.query(Task).filter(Task.id == task_id).first()
            if task is None:
                return error_response(404, 'Task not found')

            # Delete the task
            session.delete(task)
            session.commit()

        return success_response(None, 204)

    @bp.put('/<task_id>')
    def update(task_id: int):
        # Validate the request, if any of the fields have wrong types, return 400
        try:
            data: UpdateTaskRequest = UpdateTaskRequest.model_validate(request.get_json())
        except ValidationError as e:
            return validation_error_response(e)

        with session_factory() as session:
            # Check if the task exists
            task = session.query(Task).filter(Task.id == task_id).first()
            if task is None:
                return error_response(404, 'Task not found')

            # Overwrite fields
            for key, value in data.model_dump().items():
                setattr(task, key, value)

            # Save
            session.add(task)
            session.commit()

        return success_response(task)

    return bp