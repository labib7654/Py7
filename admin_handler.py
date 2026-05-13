from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from database import db
from utils.keyboards import *
from config import ADMIN_ID

# States
ADD_CAT_NAME, ADD_CAT_EMOJI = range(20, 22)
ADD_SVC_CAT, ADD_SVC_NAME, ADD_SVC_DESC, ADD_SVC_PRICE = range(22, 26)
ADD_PM_NAME, ADD_PM_DETAILS = range(26, 28)
BROADCAST_MSG = 30

def admin_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != ADMIN_ID:
            return
        return await func(update, context)
    return wrapper

# ====== لوحة الأدمن ======
@admin_only
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎛️ **لوحة التحكم**\nمرحباً أيها المدير!",
        reply_markup=admin_menu_keyboard(),
        parse_mode="Markdown"
    )

# ====== الإحصائيات ======
@admin_only
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = await db.get_stats()
    text = (
        f"📊 **الإحصائيات:**\n\n"
        f"👥 المستخدمين: {s['total_users']}\n"
        f"📦 إجمالي الطلبات: {s['total_orders']}\n"
        f"⏳ طلبات معلقة: {s['pending_orders']}\n"
        f"💰 إجمالي الإيرادات: ${s['total_revenue']:.2f}\n"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

# ====== المستخدمين ======
@admin_only
async def all_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = await db.get_all_users()
    text = f"👥 **المستخدمين ({len(users)}):**\n\n"
    for u in users[:20]:
        text += f"• {u['full_name']} (`{u['user_id']}`) - ${u['balance']:.2f}\n"
    await update.message.reply_text(text, parse_mode="Markdown")

# ====== الأقسام ======
@admin_only
async def list_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cats = await db.get_categories()
    if not cats:
        text = "📁 لا توجد أقسام."
    else:
        text = "📁 **الأقسام:**\n\n"
        for c in cats:
            text += f"• [{c['id']}] {c['emoji']} {c['name']}\n"
    text += "\nأرسل /addcat لإضافة قسم\nأرسل /delcat [id] لحذف قسم"
    await update.message.reply_text(text, parse_mode="Markdown")

# ====== إضافة قسم ======
@admin_only
async def add_cat_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📝 أرسل **اسم القسم:**", reply_markup=cancel_keyboard(), parse_mode="Markdown")
    return ADD_CAT_NAME

async def add_cat_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("إلغاء.", reply_markup=admin_menu_keyboard())
        return ConversationHandler.END
    context.user_data['cat_name'] = update.message.text
    await update.message.reply_text("😊 أرسل **إيموجي القسم** (مثال: 📦):", parse_mode="Markdown")
    return ADD_CAT_EMOJI

async def add_cat_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE):
    emoji = update.message.text
    name = context.user_data['cat_name']
    await db.add_category(name, emoji)
    await update.message.reply_text(f"✅ تم إضافة القسم: {emoji} {name}", reply_markup=admin_menu_keyboard())
    return ConversationHandler.END

# ====== حذف قسم ======
@admin_only
async def del_cat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        cat_id = int(context.args[0])
        await db.delete_category(cat_id)
        await update.message.reply_text(f"✅ تم حذف القسم #{cat_id}")
    except:
        await update.message.reply_text("❌ استخدم: /delcat [id]")

# ====== الخدمات ======
@admin_only
async def list_services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cats = await db.get_categories()
    text = "🛒 **الخدمات:**\n\n"
    for c in cats:
        svcs = await db.get_services(c['id'])
        if svcs:
            text += f"{c['emoji']} **{c['name']}:**\n"
            for s in svcs:
                text += f"  [{s['id']}] {s['name']} - ${s['price']}\n"
            text += "\n"
    text += "\nأرسل /addsvc لإضافة خدمة\nأرسل /delsvc [id] لحذف خدمة"
    await update.message.reply_text(text, parse_mode="Markdown")

# ====== إضافة خدمة ======
@admin_only
async def add_svc_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cats = await db.get_categories()
    if not cats:
        await update.message.reply_text("❌ أضف قسماً أولاً.")
        return ConversationHandler.END
    text = "📁 **اختر رقم القسم:**\n\n"
    for c in cats:
        text += f"{c['id']}. {c['emoji']} {c['name']}\n"
    await update.message.reply_text(text, reply_markup=cancel_keyboard(), parse_mode="Markdown")
    context.user_data['cats_list'] = cats
    return ADD_SVC_CAT

async def add_svc_cat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("إلغاء.", reply_markup=admin_menu_keyboard())
        return ConversationHandler.END
    try:
        cat_id = int(update.message.text)
        context.user_data['svc_cat'] = cat_id
    except:
        await update.message.reply_text("❌ أرسل رقم القسم فقط.")
        return ADD_SVC_CAT
    await update.message.reply_text("📝 أرسل **اسم الخدمة:**", parse_mode="Markdown")
    return ADD_SVC_NAME

async def add_svc_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['svc_name'] = update.message.text
    await update.message.reply_text("📄 أرسل **وصف الخدمة** (أو أرسل - للتخطي):", parse_mode="Markdown")
    return ADD_SVC_DESC

async def add_svc_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['svc_desc'] = update.message.text if update.message.text != "-" else ""
    await update.message.reply_text("💰 أرسل **سعر الخدمة** (بالدولار):", parse_mode="Markdown")
    return ADD_SVC_PRICE

async def add_svc_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price = float(update.message.text)
    except:
        await update.message.reply_text("❌ أرسل رقماً صحيحاً.")
        return ADD_SVC_PRICE
    
    await db.add_service(
        context.user_data['svc_cat'],
        context.user_data['svc_name'],
        context.user_data['svc_desc'],
        price
    )
    await update.message.reply_text(
        f"✅ تم إضافة الخدمة: **{context.user_data['svc_name']}** بسعر ${price:.2f}",
        reply_markup=admin_menu_keyboard(),
        parse_mode="Markdown"
    )
    return ConversationHandler.END

# ====== حذف خدمة ======
@admin_only
async def del_svc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        svc_id = int(context.args[0])
        await db.delete_service(svc_id)
        await update.message.reply_text(f"✅ تم حذف الخدمة #{svc_id}")
    except:
        await update.message.reply_text("❌ استخدم: /delsvc [id]")

# ====== طلبات الشحن ======
@admin_only
async def pending_recharges(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reqs = await db.get_pending_recharges()
    if not reqs:
        await update.message.reply_text("✅ لا توجد طلبات شحن معلقة.")
        return
    for r in reqs:
        text = (
            f"💰 **طلب شحن #{r['id']}**\n"
            f"👤 {r['full_name']} (`{r['user_id']}`)\n"
            f"💵 المبلغ: ${r['amount']:.2f}\n"
            f"📝 الإثبات: `{r['proof']}`"
        )
        await update.message.reply_text(
            text,
            reply_markup=manage_recharge_keyboard(r['id'], r['user_id'], r['amount']),
            parse_mode="Markdown"
        )

# ====== قبول/رفض شحن ======
async def approve_recharge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("❌ غير مصرح.")
        return
    await query.answer()
    
    parts = query.data.split("_")
    req_id = int(parts[1])
    user_id = int(parts[2])
    amount = float(parts[3])
    
    await db.approve_recharge(req_id, user_id, amount)
    await query.edit_message_text(f"✅ تم قبول الشحن #{req_id} بمبلغ ${amount:.2f}")
    
    try:
        await query.get_bot().send_message(
            user_id,
            f"✅ **تم شحن رصيدك!**\n💰 المبلغ المضاف: ${amount:.2f}",
            parse_mode="Markdown"
        )
    except:
        pass

async def reject_recharge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("❌ غير مصرح.")
        return
    await query.answer()
    
    req_id = int(query.data.split("_")[1])
    await db.reject_recharge(req_id)
    await query.edit_message_text(f"❌ تم رفض طلب الشحن #{req_id}")

# ====== إدارة الطلبات ======
@admin_only
async def manage_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    orders = await db.get_all_orders()
    if not orders:
        await update.message.reply_text("📭 لا توجد طلبات.")
        return
    
    for o in orders[:10]:
        if o['status'] == 'pending':
            status = "⏳ معلق"
        elif o['status'] == 'completed':
            status = "✅ مكتمل"
        else:
            status = "❌ مرفوض"
        
        text = (
            f"📦 **طلب #{o['id']}** - {status}\n"
            f"👤 {o['user_name']} (`{o['user_id']}`)\n"
            f"🛍️ {o['service_name']}\n"
            f"🔗 `{o['link']}`\n"
            f"🔢 الكمية: {o['quantity']} | 💰 ${o['total_price']:.2f}"
        )
        
        kb = manage_order_keyboard(o['id'], o['user_id']) if o['status'] == 'pending' else None
        await update.message.reply_text(text, reply_markup=kb, parse_mode="Markdown")

async def complete_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("❌ غير مصرح.")
        return
    await query.answer()
    
    parts = query.data.split("_")
    order_id = int(parts[1])
    user_id = int(parts[2])
    
    await db.update_order_status(order_id, "completed")
    await query.edit_message_text(f"✅ تم إكمال الطلب #{order_id}")
    
    try:
        await query.get_bot().send_message(
            user_id,
            f"✅ **تم إكمال طلبك #{order_id}!**\nشكراً لتعاملك معنا.",
            parse_mode="Markdown"
        )
    except:
        pass

async def reject_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("❌ غير مصرح.")
        return
    await query.answer()
    
    parts = query.data.split("_")
    order_id = int(parts[2])
    user_id = int(parts[3])
    
    await db.update_order_status(order_id, "rejected")
    await query.edit_message_text(f"❌ تم رفض الطلب #{order_id}")
    
    try:
        await query.get_bot().send_message(
            user_id,
            f"❌ **تم رفض طلبك #{order_id}.**\nتواصل مع الدعم لمزيد من التفاصيل.",
            parse_mode="Markdown"
        )
    except:
        pass

# ====== طرق الدفع ======
@admin_only
async def list_payment_methods(update: Update, context: ContextTypes.DEFAULT_TYPE):
    methods = await db.get_payment_methods()
    if not methods:
        text = "💳 لا توجد طرق دفع.\n"
    else:
        text = "💳 **طرق الدفع:**\n\n"
        for m in methods:
            text += f"[{m['id']}] **{m['name']}**\n{m['details']}\n\n"
    text += "\nأرسل /addpm لإضافة طريقة\nأرسل /delpm [id] لحذف طريقة"
    await update.message.reply_text(text, parse_mode="Markdown")

@admin_only
async def add_pm_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📝 أرسل **اسم طريقة الدفع:**", reply_markup=cancel_keyboard(), parse_mode="Markdown")
    return ADD_PM_NAME

async def add_pm_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("إلغاء.", reply_markup=admin_menu_keyboard())
        return ConversationHandler.END
    context.user_data['pm_name'] = update.message.text
    await update.message.reply_text("📄 أرسل **تفاصيل الدفع** (رقم الحساب، اسم المستلم...):", parse_mode="Markdown")
    return ADD_PM_DETAILS

async def add_pm_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await db.add_payment_method(context.user_data['pm_name'], update.message.text)
    await update.message.reply_text("✅ تم إضافة طريقة الدفع!", reply_markup=admin_menu_keyboard())
    return ConversationHandler.END

@admin_only
async def del_pm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        pm_id = int(context.args[0])
        await db.delete_payment_method(pm_id)
        await update.message.reply_text(f"✅ تم حذف طريقة الدفع #{pm_id}")
    except:
        await update.message.reply_text("❌ استخدم: /delpm [id]")

# ====== إذاعة ======
@admin_only
async def broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📢 **أرسل الرسالة التي تريد إذاعتها:**",
        reply_markup=cancel_keyboard(),
        parse_mode="Markdown"
    )
    return BROADCAST_MSG

async def broadcast_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("إلغاء.", reply_markup=admin_menu_keyboard())
        return ConversationHandler.END
    
    msg = update.message.text
    users = await db.get_all_users()
    success = 0
    for u in users:
        try:
            await update.get_bot().send_message(u['user_id'], f"📢 **إذاعة:**\n\n{msg}", parse_mode="Markdown")
            success += 1
        except:
            pass
    
    await update.message.reply_text(
        f"✅ تم إرسال الرسالة لـ {success}/{len(users)} مستخدم.",
        reply_markup=admin_menu_keyboard()
    )
    return ConversationHandler.END

# ====== الرجوع للرئيسية ======
@admin_only
async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from handlers.user_handler import start
    await start(update, context)

# ====== ConversationHandlers ======
def get_add_cat_conversation():
    return ConversationHandler(
        entry_points=[CommandHandler("addcat", add_cat_start)],
        states={
            ADD_CAT_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_cat_name)],
            ADD_CAT_EMOJI: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_cat_emoji)],
        },
        fallbacks=[CommandHandler("start", lambda u, c: ConversationHandler.END)],
    )

def get_add_svc_conversation():
    return ConversationHandler(
        entry_points=[CommandHandler("addsvc", add_svc_start)],
        states={
            ADD_SVC_CAT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_svc_cat)],
            ADD_SVC_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_svc_name)],
            ADD_SVC_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_svc_desc)],
            ADD_SVC_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_svc_price)],
        },
        fallbacks=[CommandHandler("start", lambda u, c: ConversationHandler.END)],
    )

def get_add_pm_conversation():
    return ConversationHandler(
        entry_points=[CommandHandler("addpm", add_pm_start)],
        states={
            ADD_PM_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_pm_name)],
            ADD_PM_DETAILS: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_pm_details)],
        },
        fallbacks=[CommandHandler("start", lambda u, c: ConversationHandler.END)],
    )

def get_broadcast_conversation():
    return ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📢 إذاعة$"), broadcast_start)],
        states={
            BROADCAST_MSG: [MessageHandler(filters.TEXT & ~filters.COMMAND, broadcast_send)],
        },
        fallbacks=[CommandHandler("start", lambda u, c: ConversationHandler.END)],
    )
