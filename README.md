# سیستم هوشمند پاسخگویی خودکار (AI-Powered Support System with RAG Architecture)

این پروژه یک سیستم سازمانی جامع، مقیاس‌پذیر و ماژولار است که بر پایه معماری **RAG (Retrieval-Augmented Generation)** طراحی شده است. این سیستم اسناد رسمی شرکت (فایل‌های `PDF` و `TXT`) را با استفاده از **ChromaDB** و مدل‌های **OpenAI Embeddings** پردازش کرده و از طریق یک بات غیرهمگام تلگرام (**Telegram Async Bot**) و همچنین وب‌سرویس **Flask** با رعایت الگوی طراحی **Factory Pattern** به کاربران و مشتریان شرکت پاسخ‌های دقیق و مستند ارائه می‌دهد.

---

## 📐 نمودار درختی و معماری سیستم (Tree Structure & Directory Architecture)

```text
SSAB/
│
├── config.py                     # پیکربندی جامع سیستم و مدیریت متغیرهای محیطی با تایپ‌هینتینگ کامل
├── requirements.txt              # لیست وابستگی‌ها با نسخه‌های دقیق (Pinned Versions)
├── run.py                        # نقطه ورود اصلی (Entry Point) جهت اجرای همزمان یا مستقل Flask و Telegram Bot
├── .env.example                  # نمونه فایل متغیرهای محیطی سیستم
├── README.md                     # مستندات جامع پروژه، معماری و راهنمای نصب
│
├── app/                          # هسته مرکزی اپلیکیشن وب و موتور RAG (Backend Core)
│   ├── __init__.py               # پیاده‌سازی Factory Pattern (متد create_app و مدیریت خطا سراسری)
│   ├── models/                   # ساختارهای داده و مدل‌های سیستم (Data Models & Schemas)
│   │   ├── __init__.py
│   │   └── document.py           # مدل‌های متادیتا، درخواست‌ها و پاسخ‌های RAG مبتنی بر Pydantic
│   │
│   ├── services/                 # لایه منطق تجاری سیستم (Business Logic & AI Engine)
│   │   ├── __init__.py
│   │   ├── vector_db.py          # مدیریت ChromaDB، اتصالات Singleton و عملیات برداری
│   │   ├── ingestion_service.py  # پایپ‌لاین پردازش، چانک‌بندی (Chunking) و ایندکسینگ اسناد
│   │   └── rag_service.py        # موتور اصلی RAG، مدیریت حافظه مکالمات و مهندسی پرامپت (LangChain)
│   │
│   ├── routes/                   # کنترلرها و مسیرهای API و پنل ادمین (Flask Blueprints)
│   │   ├── __init__.py
│   │   ├── auth.py               # احراز هویت ادمین (Login/Logout Check)
│   │   └── admin.py              # مدیریت اسناد (آپلود داینامیک، استعلام وضعیت و حذف فایل‌ها)
│   │
│   ├── utils/                    # ابزارهای کمکی (Utilities & Helpers)
│   │   ├── __init__.py
│   │   ├── logger.py             # پیکربندی سیستم لاگینگ ساختاریافته و هم‌زمان
│   │   └── security.py           # دکوریتور احراز هویت Basic Auth، اعتبارسنجی فایل و محاسبه هش SHA256
│   │
│   └── templates/                # قالب‌های رابط کاربری وب پنل مدیریت
│       └── admin_dashboard.html  # داشبورد وب کارفرما جهت آپلود اسناد و تست زنده پاسخگویی RAG
│
├── bot/                          # پکیج مستقل بات تلگرام (Async Telegram Bot API v21+)
│   ├── __init__.py
│   ├── telegram_bot.py           # مدیریت چرخه حیات بات با استفاده از ApplicationBuilder
│   └── handlers.py               # مدیریت غیرهمگام دستورات (/start, /help, /clear)، پیام‌ها و خطاها
│
└── data/                         # پوشه نگهداری داده‌ها (توسط سیستم ایجاد و مدیریت می‌شود)
    ├── uploads/                  # ذخیره‌سازی فایل‌های خام آپلودی (PDF و TXT)
    └── chroma_db/                # حافظه پایدار پایگاه‌داده برداری ChromaDB (Persisted Storage)
```

---

## 🔍 توضیح نقش ماژول‌ها و ساختار دایرکتوری‌ها

۱. **پوشه `app/` (Backend Core):**
   - **`__init__.py`:** الگوی استاندارد **Factory Pattern** را برای ساخت شیء Flask پیاده‌سازی می‌کند. این روش امکان تست‌نویسی آسان، ایزوله‌سازی محیط‌های توسعه/پروداکشن و ثبت بلوپرینت‌ها را به صورت کاملاً ساختاریافته فراهم می‌سازد.
   - **`models/document.py`:** تعریف دقیق اسکیمای داده‌ها با `Pydantic` جهت تضمین یکپارچگی ساختار متادیتای فایل‌ها، چانک‌ها، تاریخچه چت و پاسخ‌های نهایی.
   - **`services/vector_db.py`:** رابط یکتا (Singleton) با پایگاه‌داده برداری **ChromaDB** با استفاده از `OpenAIEmbeddings` (`text-embedding-3-small`).
   - **`services/ingestion_service.py`:** مدیریت **Ingestion Pipeline**؛ خواندن اسناد `PDF` و `TXT`، تقسیم‌بندی به چانک‌های بهینه با `RecursiveCharacterTextSplitter`، محاسبه هش جهت جلوگیری از تکرار و افزودن به وکتور استور.
   - **`services/rag_service.py`:** مدیریت **RAG Engine** با استفاده از `LangChain`؛ ترکیب پرامپت مهندسی‌شده سازمانی، اسناد بازیابی‌شده و تاریخچه مکالمات کاربر برای تولید پاسخ‌های مستند توسط مدل زبانی (`gpt-4o-mini` / `gpt-4`).
   - **`routes/admin.py`:** تأمین نقاط پایانی (Endpoints) امن برای پنل کارفرما؛ امکان آپلود لحظه‌ای اسناد جدید، استعلام وضعیت و حذف اسناد قدیمی.
   - **`utils/security.py` & `logger.py`:** تأمین امنیت از طریق `HTTP Basic Authentication` و اعتبارسنجی پسوند و حجم فایل‌ها، به همراه سیستم لاگینگ جامع با فرمت استاندارد پایتون.

۲. **پوشه `bot/` (Async Telegram Bot):**
   - **`telegram_bot.py`:** ساخت و اجرای غیرهمگام بات با کتابخانه `python-telegram-bot` نسخه ۲۱+.
   - **`handlers.py`:** مدیریت کامل تعاملات تلگرامی؛ نمایش وضعیت تایپ (`ChatAction.TYPING`)، استعلام پاسخ از `RAGService`، ارسال منابع مستند به کاربر و مدیریت خطاهای احتمالی جهت جلوگیری از توقف بات.

---

## ⚡ مکانیزم آپدیت لحظه‌ای اسناد (Dynamic Knowledge Update)

یکی از مهم‌ترین ویژگی‌های معماری طراحی‌شده در این پروژه، قابلیت **به‌روزرسانی آنی و پویا (Dynamic Knowledge Update)** بدون نیاز به راه‌اندازی مجدد سرور (Zero-Downtime Reload) است:

1. **آپلود و ایندکس آنی:** به محض آنکه مدیر سیستم فایلی را از طریق پنل ادمین (`POST /api/admin/upload`) آپلود می‌کند، `IngestionService` بلافاصله محتوای متنی را استخراج و چانک‌بندی کرده و با فراخوانی متد `vector_db_service.add_documents()` آن را درون **ChromaDB** ایندکس و در دیسک (`data/chroma_db`) ذخیره می‌کند.
2. **ارتباط زنده با موتور بازیابی (Active Retriever Link):** موتور استنتاج (`RAGService`) در هر بار پرسش کاربر، به صورت در لحظه (Dynamic Querying) از شیء `Retriever` وکتور استور استفاده می‌کند (`vector_db_service.similarity_search_with_score`). در نتیجه، هر سند جدیدی که کسری از ثانیه قبل آپلود شده باشد، بلافاصله در نتایج جستجوی برداری سوال کاربر حاضر خواهد بود.
3. **حذف و جایگزینی پویا:** در صورتی که مدیر فایلی را حذف یا نسخه جدیدی از آن را آپلود کند، ابتدا تمام چانک‌های قدیمی آن فایل با شناسه `filename` از وکتور استور پاک می‌شوند (`vector_db_service.delete_by_filename`) و سپس چانک‌های جدید اضافه می‌گردند. این فرآیند تضمین می‌کند که هوش مصنوعی هرگز به اطلاعات منسوخ استناد نخواهد کرد.

---

## 🛡️ استانداردهای کدنویسی و مدیریت خطا (Robust Engineering Standards)

- **Type Hinting کامل:** تمامی توابع، متدها و متغیرها در سراسر پروژه دارای Type Annotations مشخص (نظیر `Optional[str]`، `List[Document]`، `Tuple[bool, str]`) هستند.
- **مدیریت خطای چندسطحی (Comprehensive Try-Except):** در تمامی لایه‌ها (کنترلرهای وب، پایپ‌لاین ایندکس، سرویس RAG و هندلرهای تلگرام)، کدهای اجرایی درون بلوک‌های `try...except` محصور شده‌اند. در صورت بروز هرگونه خطای شبکه، خطای API یا خطای استخراج متن، رویداد در لاگر ثبت شده و یک پاسخ جایگزین (Fallback Response) محترمانه به کاربر ارسال می‌شود تا بات هرگز کرش نکند.
- **مستندسازی استاندارد به زبان فارسی:** تمامی کلاس‌ها و توابع دارای Docstring دقیق به زبان فارسی می‌باشند که ساختار پارامترها و خروجی‌ها را توضیح می‌دهد.

---

## 🚀 راهنمای نصب و راه‌اندازی (Installation & Quick Start)

### ۱. پیش‌نیازها
- پایتون نسخه **3.10** یا بالاتر
- دسترسی به کلید API اوپن‌ایاآی (`OPENAI_API_KEY`) یا سرورهای جایگزین (Local/Azure)
- توکن ربات تلگرام از BotFather (`TELEGRAM_BOT_TOKEN`)

### ۲. ایجاد محیط مجازی و نصب وابستگی‌ها
```bash
# ایجاد محیط مجازی
python3 -m venv venv
source venv/bin/activate  # در لینوکس/مک
# یا در ویندوز: venv\Scripts\activate

# نصب پکیج‌ها با نسخه‌های دقیق (Pinned Versions)
pip install -r requirements.txt
```

### ۳. تنظیم متغیرهای محیطی
فایل `.env.example` را به `.env` کپی کرده و مقادیر خود را وارد کنید:
```bash
cp .env.example .env
```
نمونه محتوای فایل `.env`:
```ini
FLASK_SECRET_KEY=super_secure_secret_key_2026
OPENAI_API_KEY=sk-proj-xxxx...
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHI...
ADMIN_USERNAME=admin
ADMIN_PASSWORD=SuperSecurePassword2026!
```

### ۴. اجرای سیستم
با استفاده از اسکریپت `run.py` می‌توانید سرور وب، بات تلگرام یا هر دو را به صورت همزمان اجرا کنید:

```bash
# اجرای همزمان سرور وب پنل مدیریت (پورت 5000) و بات غیرهمگام تلگرام (پیش‌فرض)
python run.py --mode both

# فقط اجرای پنل مدیریت وب
python run.py --mode web

# فقط اجرای بات تلگرام
python run.py --mode bot
```

### ۵. دسترسی به پنل مدیریت وب
پس از اجرای سرور، مرورگر خود را باز کرده و به آدرس زیر مراجعه کنید:
- **آدرس:** `http://localhost:5000/admin`
- **نام کاربری پیش‌فرض:** `admin` (قابل تغییر در `.env`)
- **رمز عبور پیش‌فرض:** `SuperSecurePassword2026!`

در این پنل می‌توانید فایل‌های اسناد شرکت را با درگ و دراپ آپلود کرده، وضعیت اسناد موجود را مشاهده و یا سوالات آزمایشی خود را مستقیماً از هوش مصنوعی RAG استعلام فرمایید.
