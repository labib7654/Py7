# 🤖 بوت المتجر - Follow Zone

## هيكل الملفات
```
telegram-shop-bot/
├── main.py              # الملف الرئيسي
├── config.py            # الإعدادات
├── requirements.txt     # المكتبات
├── render.yaml          # إعدادات Render
├── .env                 # المتغيرات (لا ترفعه على GitHub)
├── database/
│   └── db.py            # قاعدة البيانات SQLite
├── handlers/
│   ├── user_handler.py  # أوامر المستخدم
│   └── admin_handler.py # أوامر الأدمن
└── utils/
    └── keyboards.py     # لوحات المفاتيح
```

---

## ⚡ الرفع على Render (مجاني)

### الطريقة السريعة:

1. **ارفع الملفات على GitHub:**
   - أنشئ repo جديد على github.com
   - ارفع كل الملفات (ما عدا .env)

2. **على Render:**
   - اذهب إلى render.com وسجل دخول
   - اضغط **New** ← **Background Worker**
   - اربط حساب GitHub واختر الـ repo
   - ضع الإعدادات:
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `python main.py`
   - أضف Environment Variables:
     - `BOT_TOKEN` = توكنك
     - `ADMIN_ID` = آيديك
   - اضغط **Deploy**

---

## 📋 أوامر الأدمن

| الأمر | الوظيفة |
|-------|---------|
| `/addcat` | إضافة قسم جديد |
| `/delcat [id]` | حذف قسم |
| `/addsvc` | إضافة خدمة |
| `/delsvc [id]` | حذف خدمة |
| `/addpm` | إضافة طريقة دفع |
| `/delpm [id]` | حذف طريقة دفع |

## 🎛️ لوحة الأدمن (أزرار)
- 👥 المستخدمين
- 📊 الإحصائيات  
- 📁 الأقسام
- 🛒 الخدمات
- 💵 طلبات الشحن
- 📋 إدارة الطلبات
- 💳 طرق الدفع
- 📢 إذاعة

---

## ⚠️ ملاحظة مهمة
قاعدة البيانات SQLite تتحفظ محلياً. في الخطة المجانية على Render، تُحذف عند إعادة التشغيل.  
للحل الدائم: استخدم **Railway.app** أو **Supabase** مع PostgreSQL.
