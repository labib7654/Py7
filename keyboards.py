from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

# ====== لوحة المستخدم الرئيسية ======
def main_menu_keyboard():
    keyboard = [
        [KeyboardButton("🛍️ الخدمات"), KeyboardButton("📦 طلباتي")],
        [KeyboardButton("💰 شحن الرصيد"), KeyboardButton("👤 حسابي")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ====== لوحة الأدمن ======
def admin_menu_keyboard():
    keyboard = [
        [KeyboardButton("👥 المستخدمين"), KeyboardButton("📊 الإحصائيات")],
        [KeyboardButton("📁 الأقسام"), KeyboardButton("🛒 الخدمات")],
        [KeyboardButton("💵 طلبات الشحن"), KeyboardButton("📋 إدارة الطلبات")],
        [KeyboardButton("💳 طرق الدفع"), KeyboardButton("📢 إذاعة")],
        [KeyboardButton("🏠 القائمة الرئيسية")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ====== الفئات كأزرار inline ======
def categories_keyboard(categories):
    buttons = []
    for cat in categories:
        buttons.append([InlineKeyboardButton(
            f"{cat['emoji']} {cat['name']}", callback_data=f"cat_{cat['id']}"
        )])
    buttons.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_main")])
    return InlineKeyboardMarkup(buttons)

# ====== الخدمات كأزرار inline ======
def services_keyboard(services, cat_id):
    buttons = []
    for svc in services:
        buttons.append([InlineKeyboardButton(
            f"{svc['name']} - ${svc['price']}", callback_data=f"svc_{svc['id']}"
        )])
    buttons.append([InlineKeyboardButton("🔙 رجوع للأقسام", callback_data="back_cats")])
    return InlineKeyboardMarkup(buttons)

# ====== تفاصيل الخدمة ======
def service_detail_keyboard(service_id):
    buttons = [
        [InlineKeyboardButton("✅ طلب الخدمة", callback_data=f"order_{service_id}")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_cats")],
    ]
    return InlineKeyboardMarkup(buttons)

# ====== إلغاء ======
def cancel_keyboard():
    return ReplyKeyboardMarkup([[KeyboardButton("❌ إلغاء")]], resize_keyboard=True)

# ====== تأكيد الطلب ======
def confirm_order_keyboard(service_id):
    buttons = [
        [InlineKeyboardButton("✅ تأكيد الطلب", callback_data=f"confirm_order_{service_id}")],
        [InlineKeyboardButton("❌ إلغاء", callback_data="cancel_order")],
    ]
    return InlineKeyboardMarkup(buttons)

# ====== إدارة الطلب (أدمن) ======
def manage_order_keyboard(order_id, user_id):
    buttons = [
        [
            InlineKeyboardButton("✅ إكمال", callback_data=f"complete_{order_id}_{user_id}"),
            InlineKeyboardButton("❌ رفض", callback_data=f"reject_order_{order_id}_{user_id}")
        ]
    ]
    return InlineKeyboardMarkup(buttons)

# ====== إدارة الشحن (أدمن) ======
def manage_recharge_keyboard(req_id, user_id, amount):
    buttons = [
        [
            InlineKeyboardButton("✅ قبول", callback_data=f"approve_{req_id}_{user_id}_{amount}"),
            InlineKeyboardButton("❌ رفض", callback_data=f"reject_{req_id}")
        ]
    ]
    return InlineKeyboardMarkup(buttons)
