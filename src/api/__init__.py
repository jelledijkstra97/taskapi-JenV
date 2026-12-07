from src.api.health import health_bp
from src.api.response import error_response, success_response, validation_error_response
from src.api.tasks import create_tasks_blueprint
from src.api.task_attachments import create_task_attachments_blueprint
from src.api.auth import check_basic_auth