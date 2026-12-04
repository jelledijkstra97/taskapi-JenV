from src.db import Base
from sqlalchemy import Column, DateTime, Integer, String

class Task(Base):
    __tablename__ = 'task'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    deadline = Column(DateTime)