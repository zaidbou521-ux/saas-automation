# منصة الأتمتة: فكرة في Google Sheets → منشور على Instagram بالذكاء الاصطناعي

منصة SaaS حقيقية متعددة المستخدمين (Multi-tenant). كل عميل يسجّل، يربط
حساب Google Sheets الخاص فيه + حساب Instagram Business، ثم كل ما يضيف
سطر جديد فيه فكرة بالشيت، النظام تلقائيًا:

1. يكتشف السطر الجديد (مراقبة دورية كل `SHEET_POLL_INTERVAL_SECONDS`)
2. يكتب كابشن احترافي بالذكاء الاصطناعي (Claude)
3. يصمم صورة/بوستر بالكامل بالذكاء الاصطناعي من نص الفكرة (DALL·E أو Stability)
4. ينشرها فعليًا على Instagram عبر Meta Graph API
5. يكتب رجوعًا في الشيت حالة "Posted" + رابط المنشور

## البنية

```
app/
  main.py                     نقطة الدخول + جدولة المراقب الخلفي
  models.py                   قاعدة بيانات متعددة المستأجرين (Organization/User/...)
  routers/
    auth_router.py            تسجيل / دخول
    integrations_google.py    ربط Google عبر OAuth حقيقي
    integrations_instagram.py ربط Instagram Business عبر Meta OAuth حقيقي
    automations_router.py     إنشاء/إدارة الأتمتة وعرض المنشورات
  services/
    google_sheets.py          قراءة/كتابة فعلية على الشيت (Google Sheets API)
    instagram_publisher.py    نشر فعلي على Instagram (Graph API)
    ai_content.py             توليد الكابشن (Claude API)
    ai_image.py                توليد صورة البوستر (OpenAI/Stability)
  workers/
    sheet_poller.py           المحرك: يربط كل الخطوات ببعضها تلقائيًا
```

## قبل التشغيل: ما تحتاج تجهّزه بنفسك (خارج هذا الكود)

هذي الأشياء **لازم تسويها أنت** لأنها تتطلب حسابات ومراجعات من Google وMeta،
ما أقدر أنشئها بدالك:

### 1. Google Cloud
- أنشئ مشروع في [Google Cloud Console](https://console.cloud.google.com)
- فعّل **Google Sheets API**
- أنشئ OAuth Client (Web Application) واحصل على `GOOGLE_CLIENT_ID` و`GOOGLE_CLIENT_SECRET`
- أضف `GOOGLE_REDIRECT_URI` (مثال: `https://yourdomain.com/api/integrations/google/callback`) في Authorized redirect URIs

### 2. Meta for Developers (Instagram)
- أنشئ تطبيق على [developers.facebook.com](https://developers.facebook.com)
- أضف منتج **Instagram Graph API**
- حساب Instagram يجب أن يكون **Business أو Creator** ومربوط بصفحة Facebook
- قدّم طلب **App Review** للصلاحيات: `instagram_basic`, `instagram_content_publish`,
  `pages_show_list`, `pages_read_engagement` — بدون هذا لن يعمل النشر لأي حساب غير حسابك أنت (Test users فقط تعمل قبل المراجعة)
- احصل على `META_APP_ID` و`META_APP_SECRET`

### 3. الذكاء الاصطناعي
- مفتاح Claude API من [console.anthropic.com](https://console.anthropic.com)
- مفتاح OpenAI (لتوليد الصور) أو Stability AI

### 4. استضافة الصور
الكود الحالي يخزّن الصور المولّدة محليًا في `app/static/generated` ويخدمها
عبر نفس السيرفر. **لازم يكون دومينك يعمل عبر HTTPS فعليًا** لأن Instagram
يشترط رابط صورة عام يقدر يوصله. للإنتاج يفضّل استبدال هذا بـ S3 / Cloudflare R2
(الكود في `app/services/ai_image.py` جاهز للتعديل بسهولة).

## التشغيل محليًا

```bash
cp .env.example .env
# عبّي كل المفاتيح في .env

docker-compose up --build
```

بعدها API شغّال على `http://localhost:8000` والتوثيق التفاعلي على
`http://localhost:8000/docs`

## تدفق الاستخدام (API)

```bash
# 1) تسجيل منظمة جديدة
curl -X POST localhost:8000/api/auth/signup -H "Content-Type: application/json" \
  -d '{"organization_name":"شركتي","email":"me@example.com","password":"12345678"}'
# يرجع access_token → استخدمه في كل الطلبات التالية كـ Bearer token

# 2) ربط Google
curl localhost:8000/api/integrations/google/connect -H "Authorization: Bearer TOKEN"
# يرجع authorization_url → افتحه بالمتصفح ووافق

# 3) ربط Instagram
curl localhost:8000/api/integrations/instagram/connect -H "Authorization: Bearer TOKEN"

# 4) إنشاء أتمتة تربط الشيت بحساب انستقرام
curl -X POST localhost:8000/api/automations -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" -d '{
    "google_connection_id": "...",
    "instagram_connection_id": "...",
    "spreadsheet_id": "1AbCDeFGhijk...",
    "sheet_name": "Sheet1",
    "idea_column": "A",
    "status_column": "B",
    "link_column": "C"
  }'

# 5) من الآن، أي فكرة تضيفها بعمود A بالشيت تُنشر تلقائيًا كل دقيقة (حسب الإعداد)
# أو شغّلها فورًا للاختبار:
curl -X POST localhost:8000/api/automations/{id}/run-now -H "Authorization: Bearer TOKEN"
```

## شكل الشيت المتوقع

| A (الفكرة)                          | B (الحالة)   | C (رابط المنشور)         |
|--------------------------------------|--------------|---------------------------|
| عرض خاص على القهوة هذا الأسبوع       | Posted ✅    | https://instagram.com/p/… |
| افتتاح فرع جديد في الرياض             |              |                            |

فقط اكتب في عمود الفكرة واترك عمود الحالة فارغًا — النظام يكتشفه تلقائيًا.

## ما يحتاج تطويرًا إضافيًا قبل الإطلاق الفعلي للعملاء

- **الفوترة**: ربط Stripe لخطط الاشتراك (مو مطلوب بالكود الأساسي لكن سهل الإضافة كـ router جديد)
- **الواجهة (Frontend)**: هذا الكود Backend كامل وظيفيًا؛ تحتاج بناء لوحة تحكم (React/Next.js) تستهلك هذا الـ API
- **معالجة الفيديو/الريلز**: حاليًا يدعم صور فقط؛ Graph API يدعم فيديو أيضًا بنفس النمط (container → publish)
- **Rate limiting** لكل منظمة عشان ما يستهلك عميل واحد كل حصة Meta/AI API
- **تخزين سحابي للصور** (S3/R2) بدل التخزين المحلي
- **Alembic migrations** بدل `create_all` في بيئة الإنتاج
