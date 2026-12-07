from uuid import uuid4
from src.file_storage.base import FileStorageBase
from src.models.task_attachment import TaskAttachment

class TaskAttachmentNotFoundException(Exception):

    def __init__(self, task_id: int, task_attachment_id: str):
        self.message = f"TaskAttachment with id '{task_attachment_id}' and task_id '{task_id}' not found"
        super().__init__(self, self.message)

class TaskAttachmentRepository:

    def __init__(self, session_factory, file_storage: FileStorageBase):
        self.session_factory = session_factory
        self.file_storage = file_storage

    def add(self, task_id: int, name: str, file_type: str, data: bytes) -> str:
        """Adds an attachment by uploading it to the file storage and inserting its id and metadata in the database"""

        id = str(uuid4())

        self.file_storage.save(id, data)

        attachment = TaskAttachment(id=id, task_id=task_id, name=name, file_type=file_type, size=len(data))

        with self.session_factory() as session:
            session.add(attachment)
            session.commit()

        return id

    def get(self, task_id: int, attachment_id) -> TaskAttachment:
        """
        Gets attachment

        :raises TaskAttachmentNotFoundException if attachment does not exist or is not connected to the task
        """

        with self.session_factory() as session:
            attachment = session.query(TaskAttachment)\
                .filter(TaskAttachment.task_id == task_id)\
                .filter(TaskAttachment.id == attachment_id)\
                .first()

            if attachment is None:
                raise TaskAttachmentNotFoundException(task_id, attachment_id)

            return attachment

    def download(self, task_id: int, attachment_id: str) -> bytes:
        """
        Downloads attachment. First checks if the attachment exists and belongs to the task

        :raises TaskAttachmentNotFoundException if attachment does not exist or is not connected to the task
        """

        # Check existence
        self.get(task_id, attachment_id)

        return self.file_storage.load(attachment_id)

    def delete(self, task_id: int, attachment_id: str) -> None:
        """
        Deletes attachment

        :raises TaskAttachmentNotFoundException if attachment does not exist or is not connected to the task
        """

        attachment = self.get(task_id, attachment_id)

        # Delete from DB
        with self.session_factory() as session:
            session.delete(attachment)
            session.commit()

        self.file_storage.delete(attachment_id)
