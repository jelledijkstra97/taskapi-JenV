from flask import Blueprint, request
from src.api.response import success_response, error_response, validation_error_response
from src.api.task_attachments import TaskAttachmentResponseModel
from pydantic import BaseModel, ValidationError, MISSING, field_validator, ConfigDict
from datetime import datetime
from src.repositories.tasks import TaskRepository, TaskFilterAndSorting, TaskNotFoundException, TaskSortOnFieldNotAllowedException
from src.repositories.pagination import Pagination
from typing import Dict, Literal, List

class CreateTaskRequest(BaseModel):
    """Input model for creating a task"""

    name: str
    deadline: datetime | None = None

class UpdateTaskRequest(BaseModel):
    """Input model for updating a task"""

    name: str | MISSING = MISSING
    deadline: datetime | None | MISSING = MISSING

class GetTasksRequest(BaseModel):
    """Input model for getting all tasks"""

    search_string: str | None = None
    page_size: int = None
    # Human readable page numbering
    page: int | None = None
    # dict with columns as key and direction as value, defaulted to ascending
    # In the query this is a comma separated string, field1:desc,field2,field3
    sort_by: Dict[str, Literal['asc', 'desc']] | None = None

    @field_validator('sort_by', mode='before')
    @classmethod
    def parse_sort_by(cls, value) -> dict | None:
        """Parses the string from the query to a dict"""

        if isinstance(value, str):
            sort_set = {}

            fields = value.split(',')
            for field in fields:
                elements = field.split(':')
                sort_set[elements[0]] = elements[1] if len(elements) == 2 and elements[1] == 'desc' else 'asc'

            return sort_set
        elif value is None:
            return None

        raise Exception('Invalid sort_by')

class TaskResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    deadline: datetime | None

    attachments: List[TaskAttachmentResponseModel] = []

def create_tasks_blueprint(task_repo: TaskRepository):
    """Route group for all task endpoints"""

    bp = Blueprint('tasks', __name__, url_prefix='/tasks')

    @bp.errorhandler(TaskNotFoundException)
    def handle_task_not_found(e):
        return error_response(404, e.message)

    @bp.post('/')
    def create():
        """Endpoint for creating a task"""

        # Validate the request
        # If any of the required fields are missing or fields have wrong types, return 400
        try:
            data: CreateTaskRequest = CreateTaskRequest.model_validate(request.get_json())
        except ValidationError as e:
            return validation_error_response(e)

        created_task = task_repo.create(data.model_dump())
        response_model = TaskResponseModel.model_validate(created_task)

        return success_response(response_model)

    @bp.get('/')
    def paginate():
        """Endpoint for getting all tasks, paginated and optionally filtered and sorted"""

        # Validate the request
        # If any of the required fields are missing or fields have wrong types, return 400
        try:
            data: CreateTaskRequest = GetTasksRequest.model_validate(request.args)
        except ValidationError as e:
            return validation_error_response(e)

        pagination = Pagination(page=data.page, page_size=data.page_size)
        filter_and_sort = TaskFilterAndSorting(search_string=data.search_string, sort_by=data.sort_by)

        try:
            paginated_data = task_repo.paginate(pagination, filter_and_sort)
        except TaskSortOnFieldNotAllowedException as e:
            return error_response(400, e.message, exc=e)

        response_model = paginated_data.map_items(TaskResponseModel.model_validate)

        return success_response(response_model)

    @bp.get('/all')
    def list():
        """Endpoint for listing all tasks, optionally filtered and sorted"""

        task_list = task_repo.list()
        response_model = [
            TaskResponseModel.model_validate(task)
                for task in task_list
        ]

        return success_response(response_model)

    @bp.get('/<int:task_id>')
    def get(task_id: int):
        """Endpoint for getting a task by id"""

        task = task_repo.get(task_id)
        response_model = TaskResponseModel.model_validate(task)

        return success_response(response_model)

    @bp.delete('/<int:task_id>')
    def delete(task_id: int):
        """Endpoint for deleting a task by id"""

        task_repo.delete(task_id)

        return success_response(None, 204)

    @bp.put('/<int:task_id>')
    def update(task_id: int):
        """Endpoint for updating a task by id"""

        # Validate the request, if any of the fields have wrong types, return 400
        try:
            data: UpdateTaskRequest = UpdateTaskRequest.model_validate(request.get_json())
        except ValidationError as e:
            return validation_error_response(e)

        updated_task = task_repo.update(task_id, data.model_dump())
        response_model = TaskResponseModel.model_validate(updated_task)

        return success_response(response_model)

    return bp