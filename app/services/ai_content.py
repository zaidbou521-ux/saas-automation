"""
توليد كابشن/نص المنشور من فكرة خام باستخدام Claude API.
"""
import anthropic
from app.config import settings

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def generate_caption(idea_text: str, brand_voice_prompt: str) -> str:
    system_prompt = (
        f"أنت كاتب محتوى محترف لإدارة حسابات انستقرام. {brand_voice_prompt} "
        "اكتب كابشن جاهز للنشر مباشرة يتضمن: جملة افتتاحية جذابة، شرح مختصر، "
        "دعوة لاتخاذ إجراء (Call To Action)، و 5-8 هاشتاقات مناسبة. "
        "لا تكتب أي شرح أو مقدمات، فقط النص النهائي للكابشن."
    )
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=system_prompt,
        messages=[{"role": "user", "content": f"الفكرة: {idea_text}"}],
    )
    return "".join(block.text for block in message.content if block.type == "text").strip()


def generate_image_prompt(idea_text: str) -> str:
    """يحوّل الفكرة الخام إلى وصف بصري دقيق (prompt) لمولّد الصور."""
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        system=(
            "حوّل الفكرة التالية إلى وصف بصري (image prompt) بالإنجليزية، مفصّل وواضح، "
            "مناسب لتصميم بوستر إعلاني احترافي لمنصات التواصل الاجتماعي. "
            "أعد فقط نص الوصف بدون أي شرح إضافي."
        ),
        messages=[{"role": "user", "content": idea_text}],
    )
    return "".join(block.text for block in message.content if block.type == "text").strip()
