"""
النشر الفعلي على Instagram عبر Meta Graph API.
يتطلب:
  - Instagram Business/Creator Account مربوط بصفحة Facebook
  - Meta App تمّت مراجعته (App Review) وحصل على صلاحيات:
      instagram_basic, instagram_content_publish, pages_show_list, pages_read_engagement
  - long_lived_token صالح لكل عميل (مخزّن في InstagramConnection)

يتبع تدفق النشر الرسمي: create media container -> publish container.
الصورة يجب أن تكون متاحة على رابط عام (URL) وليس ملف محلي فقط.
"""
import httpx
from app.config import settings
from app.models import InstagramConnection

GRAPH_BASE = f"https://graph.facebook.com/{settings.GRAPH_API_VERSION}"


async def exchange_short_lived_for_long_lived(short_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{GRAPH_BASE}/oauth/access_token", params={
            "grant_type": "fb_exchange_token",
            "client_id": settings.META_APP_ID,
            "client_secret": settings.META_APP_SECRET,
            "fb_exchange_token": short_token,
        })
        resp.raise_for_status()
        return resp.json()  # {access_token, token_type, expires_in}


async def get_ig_business_account(page_access_token: str, page_id: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{GRAPH_BASE}/{page_id}", params={
            "fields": "instagram_business_account",
            "access_token": page_access_token,
        })
        resp.raise_for_status()
        return resp.json()


async def publish_image_post(conn: InstagramConnection, image_url: str, caption: str) -> dict:
    """
    ينشر صورة + كابشن على حساب Instagram Business المربوط.
    يرجع: {"id": media_id, "permalink": "..."}
    """
    async with httpx.AsyncClient(timeout=60) as client:
        # الخطوة 1: إنشاء container
        create_resp = await client.post(
            f"{GRAPH_BASE}/{conn.ig_user_id}/media",
            data={
                "image_url": image_url,
                "caption": caption,
                "access_token": conn.long_lived_token,
            },
        )
        create_resp.raise_for_status()
        creation_id = create_resp.json()["id"]

        # الخطوة 2: نشر الـ container
        publish_resp = await client.post(
            f"{GRAPH_BASE}/{conn.ig_user_id}/media_publish",
            data={
                "creation_id": creation_id,
                "access_token": conn.long_lived_token,
            },
        )
        publish_resp.raise_for_status()
        media_id = publish_resp.json()["id"]

        # الخطوة 3: جلب رابط المنشور
        info_resp = await client.get(
            f"{GRAPH_BASE}/{media_id}",
            params={"fields": "permalink", "access_token": conn.long_lived_token},
        )
        info_resp.raise_for_status()
        permalink = info_resp.json().get("permalink", "")

        return {"id": media_id, "permalink": permalink}
