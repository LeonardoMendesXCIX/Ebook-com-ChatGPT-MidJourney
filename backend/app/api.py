# Pequeno roteador adicional (opcional) - expõe lista de ebooks
from fastapi import APIRouter
from .db import SessionLocal
from .models import Ebook

router = APIRouter()

@router.get('/ebooks')
def list_ebooks():
    db = SessionLocal()
    items = db.query(Ebook).order_by(Ebook.created_at.desc()).all()
    return [ { 'id': e.id, 'title': e.title, 'status': e.status, 'output_path': e.output_path } for e in items ]
