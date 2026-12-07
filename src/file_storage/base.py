from abc import ABC, abstractmethod

class FileStorageBase(ABC):
    @abstractmethod
    def save(self, name, data: bytes):
        pass
    @abstractmethod
    def load(self, name) -> bytes:
        pass
    @abstractmethod
    def delete(self, name):
        pass