from flask import Flask, Blueprint
from src.api.health import health_bp
from src.api.tasks import create_tasks_blueprint
from src.api.response import error_response
from src.settings import Settings
from src.db import create_db_engine, Base, create_session_factory

# Import models so the database is aware of them
import src.models

# Main entrypoint of the Flask app
def create_app():
    app = Flask(__name__)

    # Load settings
    settings = Settings()

    # Setup database
    db_engine = create_db_engine(settings.database_location)
    Base.metadata.create_all(db_engine) # This creates all tables in the database, Alembic is a bit overpowered for this app
    session_factory = create_session_factory(db_engine)

    # Allow missing trailing slashes
    # Needs to be registered before the routes are registered
    app.url_map.strict_slashes = False

    # V1 of the API, prefix all routes with /api/v1
    v1 = Blueprint('v1', __name__, url_prefix='/api/v1')

    # Register all route groups
    v1.register_blueprint(health_bp)
    v1.register_blueprint(create_tasks_blueprint(session_factory))

    # Register all /api/v1 routes
    app.register_blueprint(v1)

    @app.errorhandler(Exception)
    def handle_exception(e):
        # Catch all exceptions, should happen but you never know
        return error_response(exc=e)

    return app
