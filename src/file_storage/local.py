from src.file_storage.base import FileStorageBase
from pathlib import Path
import os

class LocalFileStorageBase(FileStorageBase):
    """Local File Storage implementation of the abstract FileStorageBase class"""

    base_path: Path

    def __init__(self, base_path: Path | str):
        self.base_path = Path(base_path)

    def save(self, name: str, data: bytes):
        """Save a file to the local filesystem"""

        with open(self.__file_path(name), "wb") as f:
            f.write(data)

    def load(self, name: str) -> bytes:
        """Load a file from the local filesystem"""

        with open(self.__file_path(name), "rb") as f:
            return f.read()

    def delete(self, name: str):
        """Delete a file from the local filesystem"""

        os.remove(self.__file_path(name))

    def __file_path(self, name: str) -> Path:
        p = Path(self.base_path / name)

        os.makedirs(p.parent, exist_ok=True)

        return p



