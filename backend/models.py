
from sqlalchemy import Column, String, JSON, DateTime, ForeignKey
from .database import Base
import datetime

class TaskRecord(Base):
    __tablename__ = "task_records"
    id = Column(String, primary_key=True)
    task_type = Column(String) # ABE, CBE, PE, sgRNA
    status = Column(String) # PENDING, PROCESSING, COMPLETED, FAILED
    input_data = Column(JSON)
    result_data = Column(JSON, nullable=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
