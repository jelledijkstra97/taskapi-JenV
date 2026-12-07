from src.db import Base
from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship, Mapped
from typing import List

from src.models.task_attachment import TaskAttachment

class Task(Base):
    __tablename__ = 'task'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    deadline = Column(DateTime)

    attachments: Mapped[List["TaskAttachment"]] = relationship(lazy="selectin")