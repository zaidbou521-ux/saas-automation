"""
توليد صورة البوستر بالكامل من نص، ثم رفعها لتصبح رابطًا عامًا (Instagram يشترط image_url عام).
يدعم مزوّدين: OpenAI (DALL-E) أو Stability AI. اختر عبر IMAGE_PROVIDER في .env
في الإنتاج: استبدل التخزين المحلي بـ S3 / Cloudflare R2 / Google Cloud Storage
حتى يكون الرابط متاحًا لسيرفرات Meta.
"""
import os
import uuid
import httpx
from app.config import settings

STATIC_DIR = "app/static/generated"
os.makedirs(STATIC_DIR, exist_ok=True)


async def _download_and_store(image_bytes: bytes) -> str:
    filename = f"{uuid.uuid4()}.png"
    path = os.path.join(STATIC_DIR, filename)
    with open(path, "wb") as f:
        f.write(image_bytes)
    # ملاحظة: هذا الرابط يجب أن يكون عامًا فعليًا (دومينك + /static/generated/..)
    # لازم تخدمه عبر HTTPS من نفس التطبيق أو من CDN/S3
    return f"{settings.FRONTEND_URL}/static/generated/{filename}"


async def _generate_openai(prompt: str) -> bytes:
    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(
            "https://api.openai.com/v1/images/generations",
            headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
            json={
                "model": "gpt-image-1",
                "prompt": prompt,
                "size": "1024x1024",
                "response_format": "b64_json",
            },
        )
        resp.raise_for_status()
        import base64
        b64 = resp.json()["data"][0]["b64_json"]
        return base64.b64decode(b64)


async def _generate_stability(prompt: str) -> bytes:
    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(
            "https://api.stability.ai/v2beta/stable-image/generate/core",
            headers={
                "Authorization": f"Bearer {settings.STABILITY_API_KEY}",
                "Accept": "image/*",
            },
            files={"none": ""},
            data={"prompt": prompt, "output_format": "png"},
        )
        resp.raise_for_status()
        return resp.content


async def generate_poster_image(prompt: str) -> str:
    """يولّد صورة من النص ويرجع رابطها العام."""
    if settings.IMAGE_PROVIDER == "openai":
        image_bytes = await _generate_openai(prompt)
    elif settings.IMAGE_PROVIDER == "stability":
        image_bytes = await _generate_stability(prompt)
    else:
        raise ValueError(f"مزوّد صور غير مدعوم: {settings.IMAGE_PROVIDER}")

    return await _download_and_store(image_bytes)
