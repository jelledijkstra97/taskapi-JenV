from pydantic_settings import BaseSettings
from pathlib import Path

# This class represents the environment of the application
# The APP_ENV variable for example is stored in app_env
class Settings(BaseSettings):
    app_env: str = 'local'

    # The location of the SQLite database
    # Relative paths are resolved from the directory of this file
    database_location: Path = Path('/app/data/sqlite.db')

    # Path where files are stored when a local file storage driver is used
    local_file_storage_path: Path = Path('/app/data/fs')