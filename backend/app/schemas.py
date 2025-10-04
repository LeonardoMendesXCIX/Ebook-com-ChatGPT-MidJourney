from pydantic import BaseModel
from typing import Optional

class EbookCreate(BaseModel):
    title: str
    prompt: str
    author: Optional[str] = 'Anonymous'

class EbookStatus(BaseModel):
    ebook_id: str
    status: str
    output_path: Optional[str]


class UserCreate(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
