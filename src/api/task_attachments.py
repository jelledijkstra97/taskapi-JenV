from src.repositories.tasks import TaskRepository, TaskNotFoundException
from src.repositories.task_attachments import TaskAttachmentRepository, TaskAttachmentNotFoundException
from flask import Blueprint, request, Response
from src.api.response import error_response, success_response
from pydantic import BaseModel, ConfigDict

class TaskAttachmentResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    file_type: str

def create_task_attachments_blueprint(task_repo: TaskRepository, task_attachments_repo: TaskAttachmentRepository):
    """Route group for all task endpoints"""

    bp = Blueprint('task_attachments', __name__, url_prefix='/tasks/<int:task_id>/attachments')

    @bp.errorhandler(TaskNotFoundException)
    def handle_task_not_found(e):
        return error_response(404, e.message)

    @bp.errorhandler(TaskAttachmentNotFoundException)
    def handle_task_attachment_not_found(e):
        return error_response(404, e.message)

    @bp.post('/')
    def add(task_id: int):
        # Verifying task existence
        task_repo.get(task_id)

        added_ids = []
        for file in request.files.values():
            id = task_attachments_repo.add(task_id, file.filename, file.mimetype, file.read())
            added_ids.append(id)

        return success_response(added_ids)

    @bp.delete('/<attachment_id>')
    def delete(task_id: int, attachment_id: str):
        task_attachments_repo.delete(task_id, attachment_id)

        return success_response(code=204)

    @bp.get('/<attachment_id>')
    def get(task_id: int, attachment_id: str):
        attachment = task_attachments_repo.get(task_id, attachment_id)
        response_model = TaskAttachmentResponseModel.model_validate(attachment)

        return success_response(response_model)

    @bp.get('/<attachment_id>/download')
    def download(task_id: int, attachment_id: str):
        attachment = task_attachments_repo.get(task_id, attachment_id)

        # Downloading bytes, streaming would be nicer but not now
        file_bytes = task_attachments_repo.download(task_id, attachment_id)

        return Response(file_bytes, mimetype=attachment.file_type,
                        headers={"Content-disposition": "attachment"})

    return bp



