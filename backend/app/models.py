from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class Ebook(Base):
    __tablename__ = 'ebooks'
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    prompt = Column(Text, nullable=True)
    author = Column(String, nullable=True)
    status = Column(String, default='queued')
    output_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class User(Base):
    __tablename__ = 'users'
    id = Column(String, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
