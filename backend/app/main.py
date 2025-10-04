from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel
from uuid import uuid4
import os
from .db import SessionLocal, init_db
from .models import Ebook, User
from .tasks import create_ebook_task
from dotenv import load_dotenv
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from .schemas import UserCreate, Token
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from fastapi import Request

load_dotenv()

app = FastAPI(title="AI eBook Generator")

# Rate limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(429, _rate_limit_exceeded_handler)

# Ensure DB
init_db()

# Auth settings
JWT_SECRET = os.getenv('JWT_SECRET', 'change-me')
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(token: str = Depends(lambda request: request.headers.get('Authorization', '').replace('Bearer ', ''))):
    if not token:
        raise HTTPException(status_code=401, detail='Missing token')
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail='Invalid token')
    except JWTError:
        raise HTTPException(status_code=401, detail='Invalid token')
    db = SessionLocal()
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail='User not found')
    return user


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post('/auth/register')
def register(u: UserCreate):
    db = SessionLocal()
    existing = db.query(User).filter(User.username == u.username).first()
    if existing:
        raise HTTPException(status_code=400, detail='User exists')
    user = User(id=str(uuid4()), username=u.username, hashed_password=get_password_hash(u.password))
    db.add(user)
    db.commit()
    return {"msg": "registered"}


@app.post('/auth/login', response_model=Token)
def login(u: UserCreate):
    db = SessionLocal()
    user = db.query(User).filter(User.username == u.username).first()
    if not user or not verify_password(u.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


class CreateEbookRequest(BaseModel):
    title: str
    prompt: str
    author: str = "Anonymous"
    style: str = "informal"


@app.post("/ebooks/create")
@limiter.limit("10/minute")
def create_ebook(req: CreateEbookRequest, user: User = Depends(get_current_user)):
    db = SessionLocal()
    ebook = Ebook(id=str(uuid4()), title=req.title, prompt=req.prompt, author=req.author, status='queued')
    db.add(ebook)
    db.commit()
    db.refresh(ebook)
    # enqueue task
    create_ebook_task.delay(ebook.id, req.title, req.prompt, req.author, req.style)
    return {"ebook_id": ebook.id, "status": ebook.status}


@app.get("/ebooks/status/{ebook_id}")
def ebook_status(ebook_id: str):
    db = SessionLocal()
    ebook = db.query(Ebook).filter(Ebook.id == ebook_id).first()
    if not ebook:
        raise HTTPException(status_code=404, detail="Not found")
    return {"ebook_id": ebook.id, "status": ebook.status, "output_path": ebook.output_path}


@app.get("/ebooks/download/{ebook_id}")
def ebook_download(ebook_id: str):
    db = SessionLocal()
    ebook = db.query(Ebook).filter(Ebook.id == ebook_id).first()
    if not ebook or not ebook.output_path:
        raise HTTPException(status_code=404, detail="Not available")
    return FileResponse(path=ebook.output_path, filename=os.path.basename(ebook.output_path), media_type='application/pdf')
