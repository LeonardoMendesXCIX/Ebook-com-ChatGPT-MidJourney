"""Utilities: OpenAI wrappers, image providers, auth helpers."""
import os
import openai
from typing import Optional
from dotenv import load_dotenv
load_dotenv()

OPENAI_KEY = os.getenv('OPENAI_API_KEY')
openai.api_key = OPENAI_KEY


def call_openai_chat(prompt: str, system: Optional[str] = None) -> str:
    """Call OpenAI ChatCompletion (ChatGPT) and return text.

    Falls back to a placeholder if OPENAI_KEY is not set.
    """
    if not OPENAI_KEY:
        return f"(Placeholder) Generated text for prompt: {prompt}"
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    resp = openai.ChatCompletion.create(model="gpt-4o-mini", messages=messages, max_tokens=800)
    # model choice can be changed via env
    return resp.choices[0].message.content.strip()


def generate_image_openai(prompt: str, size: str = "1024x1024") -> Optional[str]:
    """Generate an image via OpenAI Image API (DALL·E) and return a local path to the PNG.

    Falls back to a generated placeholder image if no key.
    """
    from PIL import Image, ImageDraw, ImageFont
    import base64
    import io

    out_dir = os.path.join(os.getcwd(), 'data', 'images')
    os.makedirs(out_dir, exist_ok=True)

    if not OPENAI_KEY:
        # create a placeholder
        img = Image.new('RGB', (1200, 800), color=(50, 60, 90))
        d = ImageDraw.Draw(img)
        try:
            font = ImageFont.load_default()
        except Exception:
            font = None
        d.text((40, 380), f'Placeholder for: {prompt[:60]}', fill=(255, 255, 255), font=font)
        path = os.path.join(out_dir, f"placeholder_{abs(hash(prompt)) % 100000}.png")
        img.save(path)
        return path

    try:
        result = openai.Image.create(prompt=prompt, size=size)
        b64 = result.data[0].b64_json
        image_data = base64.b64decode(b64)
        img = Image.open(io.BytesIO(image_data)).convert('RGB')
        filename = f"img_{abs(hash(prompt)) % 100000}.png"
        path = os.path.join(out_dir, filename)
        img.save(path)
        return path
    except Exception:
        # fallback placeholder
        img = Image.new('RGB', (1200, 800), color=(50, 60, 90))
        d = ImageDraw.Draw(img)
        d.text((40, 380), f'Fallback for: {prompt[:60]}', fill=(255, 255, 255))
        path = os.path.join(out_dir, f"fallback_{abs(hash(prompt)) % 100000}.png")
        img.save(path)
        return path
