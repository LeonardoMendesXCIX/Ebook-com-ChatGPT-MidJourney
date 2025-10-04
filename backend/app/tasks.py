import os
from celery import Celery
from dotenv import load_dotenv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image
from .db import SessionLocal
from .models import Ebook
import time
from .utils import call_openai_chat, generate_image_openai

load_dotenv()

REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', REDIS_URL)
CELERY_BACKEND = os.getenv('CELERY_BACKEND', REDIS_URL)

celery = Celery('tasks', broker=CELERY_BROKER_URL, backend=CELERY_BACKEND)


def create_pdf(ebook_id, title, author, chapters, images):
    out_dir = os.path.join('data', 'ebooks', ebook_id)
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, f"{ebook_id}.pdf")
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4
    # cover
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width/2, height - 200, title)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width/2, height - 240, f"Author: {author}")
    c.showPage()
    # toc
    c.setFont("Helvetica-Bold", 18)
    c.drawString(72, height - 72, "Sumário")
    y = height - 110
    for i, ch in enumerate(chapters, start=1):
        c.setFont("Helvetica", 12)
        c.drawString(90, y, f"{i}. {ch['title']}")
        y -= 20
        if y < 100:
            c.showPage()
            y = height - 72
    c.showPage()
    # chapters
    for i, ch in enumerate(chapters, start=1):
        c.setFont("Helvetica-Bold", 16)
        c.drawString(72, height - 72, ch['title'])
        # image
        img_path = images[i-1] if i-1 < len(images) else None
        if img_path and os.path.exists(img_path):
            try:
                img = ImageReader(img_path)
                c.drawImage(img, 72, height/2 - 100, width=400, preserveAspectRatio=True)
            except Exception:
                pass
        c.setFont("Helvetica", 12)
        text = ch['text']
        text_lines = text.split('\n')
        y = height/2 - 150
        for line in text_lines:
            if not line:
                y -= 14
                continue
            for chunk_start in range(0, len(line), 100):
                chunk = line[chunk_start:chunk_start+100]
                c.drawString(72, y, chunk)
                y -= 14
                if y < 72:
                    c.showPage()
                    y = height - 72
        c.showPage()
    # conclusion
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, height - 72, "Conclusão")
    c.setFont("Helvetica", 12)
    c.drawString(72, height - 100, "Obrigado por ler este eBook gerado automaticamente.")
    c.showPage()
    c.save()
    return pdf_path


@celery.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={'max_retries': 3})
def create_ebook_task(self, ebook_id, title, prompt, author, style='informal'):
    db = SessionLocal()
    ebook = db.query(Ebook).filter(Ebook.id == ebook_id).first()
    if not ebook:
        return
    try:
        ebook.status = 'generating'
        db.commit()
        # generate chapters (outline)
        chapters = []
        images = []
        # ask the model for an outline
        outline_prompt = f"Create a 5-item outline for an ebook about: {prompt}"
        outline_text = call_openai_chat(outline_prompt)
        # naive split by lines
        lines = [ln.strip() for ln in outline_text.split('\n') if ln.strip()][:5]
        if not lines:
            # fallback to generic chapters
            lines = [f"Capítulo {i}" for i in range(1, 6)]

        for i, ln in enumerate(lines, start=1):
            ch_title = ln if len(ln) < 100 else ln[:100]
            # generate chapter text
            ch_prompt = f"Write a detailed chapter ({i}) for the outline item: {ln}. Theme: {prompt}. Style: {style}."
            ch_text = call_openai_chat(ch_prompt)
            # generate image
            img_prompt = f"Illustration for chapter {i}: {ln}. Theme: {prompt}."
            img_path = generate_image_openai(img_prompt)
            chapters.append({'title': ch_title, 'text': ch_text})
            images.append(img_path)
            time.sleep(0.5)

        pdf_path = create_pdf(ebook_id, title, author, chapters, images)
        ebook.status = 'done'
        ebook.output_path = pdf_path
        db.commit()
    except Exception as e:
        try:
            ebook.status = 'failed'
            db.commit()
        except Exception:
            pass
        raise
