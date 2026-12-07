from src.file_storage.base import FileStorageBase
from azure.core.exceptions import ResourceExistsError
from azure.storage.blob import BlobServiceClient

class AzureBlobFileStorage(FileStorageBase):
    """Azure Blob Storage implementation of the abstract FileStorageBase class"""

    def __init__(self, connection_string: str, container_name: str) -> None:
        service = BlobServiceClient.from_connection_string(connection_string)
        self.container = service.get_container_client(container_name)

        # Create the container if it doesn't exist yet
        try:
            self.container.create_container()
        except ResourceExistsError:
            pass

    def save(self, name: str, data: bytes) -> None:
        self.container.upload_blob(name, data, overwrite=True)

    def load(self, name: str) -> bytes:
        return self.container.download_blob(name).readall()

    def delete(self, name: str) -> None:
        self.container.delete_blob(name)