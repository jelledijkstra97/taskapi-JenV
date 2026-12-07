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

    # Basic auth
    basic_auth_enabled: bool = False
    basic_auth_username: str | None = None
    basic_auth_password: str | None = None

    # Azure blob settings
    azure_blob_endpoint: str | None = None
    azure_blob_account_name: str | None = None
    azure_blob_account_key: str | None = None
    azure_blob_container: str = 'taskapi'

    def azure_connection_string(self):
        """If the env specifies an azure blob endpoint, this function returns the connection string"""

        if self.azure_blob_endpoint is not None:
            parts = {
                'DefaultEndpointsProtocol': 'http' if self.azure_blob_endpoint.startswith('http://') else 'https',
                'AccountName': self.azure_blob_account_name,
                'AccountKey': self.azure_blob_account_key,
                'BlobEndpoint': self.azure_blob_endpoint,
            }

            return ";".join([f'{k}={v}' for k, v in parts.items()])

        return None