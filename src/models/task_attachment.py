from src.db import Base
from sqlalchemy import Column, Integer, String, ForeignKey

class TaskAttachment(Base):
    __tablename__ = 'task_attachment'

    # UUID id
    id = Column(String, primary_key=True)
    task_id = Column(Integer, ForeignKey('task.id'))
    name = Column(String)
    size = Column(Integer) # Size in bytes
    file_type = Column(String) # Mimetype of the attachment
