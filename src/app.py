from flask import Flask, Blueprint
from src.api.health import health_bp
from src.api.tasks import create_tasks_blueprint
from src.api.task_attachments import create_task_attachments_blueprint
from src.api.response import error_response
from src.repositories.tasks import TaskRepository
from src.repositories.task_attachments import TaskAttachmentRepository
from src.settings import Settings
from src.db import create_db_engine, Base, create_session_factory
from src.file_storage.local import LocalFileStorage
from src.file_storage.azure_blob import AzureBlobFileStorage
from src.file_storage.base import FileStorageBase

# Import models so the database is aware of them
import src.models

# Main entrypoint of the Flask app
def create_app(db_engine = None):
    app = Flask(__name__)

    # Load settings
    settings = Settings()

    # Setup database
    db_engine = db_engine or create_db_engine(settings.database_location)
    Base.metadata.create_all(db_engine) # This creates all tables in the database, Alembic is a bit overpowered for this app
    session_factory = create_session_factory(db_engine)

    # Create FileStorage
    fs: FileStorageBase
    blob_connection_string = settings.azure_connection_string()
    if blob_connection_string is not None:
        fs = AzureBlobFileStorage(blob_connection_string, settings.azure_blob_container)
    else:
        fs = LocalFileStorage(settings.local_file_storage_path)

    # Setup repositories
    task_repo = TaskRepository(session_factory)
    task_attachments_repo = TaskAttachmentRepository(session_factory, fs)

    # Allow missing trailing slashes
    # Needs to be registered before the routes are registered
    app.url_map.strict_slashes = False

    # V1 of the API, prefix all routes with /api/v1
    v1 = Blueprint('v1', __name__, url_prefix='/api/v1')

    # Register all route groups
    v1.register_blueprint(health_bp)
    v1.register_blueprint(create_tasks_blueprint(task_repo))
    v1.register_blueprint(create_task_attachments_blueprint(task_repo, task_attachments_repo))

    # Register all /api/v1 routes
    app.register_blueprint(v1)

    @app.errorhandler(Exception)
    def handle_exception(e):
        # Catch all exceptions, should happen but you never know
        return error_response(exc=e)

    return app
