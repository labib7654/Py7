from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from database import db
from utils.keyboards import *
from config import ADMIN_ID, BOT_NAME, CURRENCY

# States
WAITING_LINK, WAITING_QUANTITY, CONFIRM_ORDER = range(3)
WAITING_RECHARGE_AMOUNT, WAITING_RECHARGE_PROOF = range(10, 12)

# ====== /start ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await db.get_or_create_user(user.id, user.username, user.full_name)
    
    is_admin = user.id == ADMIN_ID
    text = (
        f"👋 أهلاً بك في بوت {BOT_NAME}!\n\n"
        f"💰 رصيدك الحالي: 0.00 $\n\n"
        f"اختر من القائمة أدناه 👇"
    )
    
    u = await db.get_user(user.id)
    text = (
        f"👋 أهلاً بك في بوت {BOT_NAME}!\n\n"
        f"💰 رصيدك الحالي: {u['balance']:.2f} $\n\n"
        f"اختر من القائمة أدناه 👇"
    )
    
    kb = admin_menu_keyboard() if is_admin else main_menu_keyboard()
    await update.message.reply_text(text, reply_markup=kb)

# ====== حسابي ======
async def my_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    u = await db.get_user(user.id)
    orders = await db.get_user_orders(user.id)
    
    text = (
        f"👤 **حسابي**\n\n"
        f"🆔 الآيدي: `{user.id}`\n"
        f"👤 الاسم: {user.full_name}\n"
        f"💰 الرصيد: **{u['balance']:.2f} $**\n"
        f"📦 عدد الطلبات: {len(orders)}\n"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

# ====== الخدمات ======
async def services_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cats = await db.get_categories()
    if not cats:
        await update.message.reply_text("❌ لا توجد خدمات متاحة حالياً.")
        return
    await update.message.reply_text(
        "🛍️ **اختر القسم:**",
        reply_markup=categories_keyboard(cats),
        parse_mode="Markdown"
    )

# ====== اختيار قسم ======
async def category_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cat_id = int(query.data.split("_")[1])
    
    services = await db.get_services(cat_id)
    if not services:
        await query.edit_message_text("❌ لا توجد خدمات في هذا القسم.")
        return
    
    context.user_data['current_cat'] = cat_id
    await query.edit_message_text(
        "📋 **اختر الخدمة:**",
        reply_markup=services_keyboard(services, cat_id),
        parse_mode="Markdown"
    )

# ====== اختيار خدمة ======
async def service_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    svc_id = int(query.data.split("_")[1])
    
    svc = await db.get_service(svc_id)
    if not svc:
        await query.edit_message_text("❌ الخدمة غير موجودة.")
        return
    
    context.user_data['selected_service'] = svc
    text = (
        f"📌 **{svc['name']}**\n\n"
        f"📝 {svc['description'] or 'لا يوجد وصف'}\n\n"
        f"💰 السعر: **${svc['price']:.2f}**\n\n"
        f"اضغط لطلب الخدمة 👇"
    )
    await query.edit_message_text(
        text,
        reply_markup=service_detail_keyboard(svc_id),
        parse_mode="Markdown"
    )

# ====== بدء الطلب ======
async def start_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    svc_id = int(query.data.split("_")[1])
    
    svc = await db.get_service(svc_id)
    context.user_data['order_service'] = svc
    
    await query.message.reply_text(
        "🔗 **أرسل الرابط أو المعرف المطلوب:**",
        reply_markup=cancel_keyboard(),
        parse_mode="Markdown"
    )
    return WAITING_LINK

async def got_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("❌ تم إلغاء الطلب.", reply_markup=main_menu_keyboard())
        return ConversationHandler.END
    
    context.user_data['order_link'] = update.message.text
    svc = context.user_data['order_service']
    
    await update.message.reply_text(
        f"🔢 **كم الكمية؟**\n_(السعر: ${svc['price']:.2f} للوحدة)_",
        reply_markup=cancel_keyboard(),
        parse_mode="Markdown"
    )
    return WAITING_QUANTITY

async def got_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("❌ تم إلغاء الطلب.", reply_markup=main_menu_keyboard())
        return ConversationHandler.END
    
    try:
        qty = int(update.message.text)
        if qty <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ أدخل رقماً صحيحاً.")
        return WAITING_QUANTITY
    
    svc = context.user_data['order_service']
    total = svc['price'] * qty
    context.user_data['order_qty'] = qty
    context.user_data['order_total'] = total
    
    u = await db.get_user(update.effective_user.id)
    
    text = (
        f"📋 **تأكيد الطلب:**\n\n"
        f"🛍️ الخدمة: {svc['name']}\n"
        f"🔗 الرابط: `{context.user_data['order_link']}`\n"
        f"🔢 الكمية: {qty}\n"
        f"💰 السعر الإجمالي: **${total:.2f}**\n"
        f"💳 رصيدك: **${u['balance']:.2f}**\n\n"
    )
    
    if u['balance'] < total:
        text += "❌ رصيدك غير كافٍ! يرجى شحن الرصيد أولاً."
        await update.message.reply_text(text, reply_markup=main_menu_keyboard(), parse_mode="Markdown")
        return ConversationHandler.END
    
    await update.message.reply_text(
        text,
        reply_markup=confirm_order_keyboard(svc['id']),
        parse_mode="Markdown"
    )
    return CONFIRM_ORDER

async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "cancel_order":
        await query.message.reply_text("❌ تم إلغاء الطلب.", reply_markup=main_menu_keyboard())
        return ConversationHandler.END
    
    user_id = query.from_user.id
    svc = context.user_data['order_service']
    total = context.user_data['order_total']
    qty = context.user_data['order_qty']
    link = context.user_data['order_link']
    
    await db.deduct_balance(user_id, total)
    await db.create_order(user_id, svc['id'], qty, total, link)
    
    u = await db.get_user(user_id)
    
    await query.message.reply_text(
        f"✅ **تم إرسال طلبك بنجاح!**\n\n"
        f"💰 رصيدك المتبقي: ${u['balance']:.2f}",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown"
    )
    
    # إشعار الأدمن
    try:
        await query.get_bot().send_message(
            ADMIN_ID,
            f"🆕 **طلب جديد!**\n\n"
            f"👤 المستخدم: {query.from_user.full_name} (`{user_id}`)\n"
            f"🛍️ الخدمة: {svc['name']}\n"
            f"🔗 الرابط: `{link}`\n"
            f"🔢 الكمية: {qty}\n"
            f"💰 المبلغ: ${total:.2f}",
            parse_mode="Markdown"
        )
    except:
        pass
    
    return ConversationHandler.END

# ====== طلباتي ======
async def my_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    orders = await db.get_user_orders(update.effective_user.id)
    if not orders:
        await update.message.reply_text("📭 لا توجد طلبات سابقة.")
        return
    
    text = "📦 **طلباتك الأخيرة:**\n\n"
    for o in orders[:10]:
        status_emoji = {"pending": "⏳", "completed": "✅", "rejected": "❌"}.get(o['status'], "❓")
        text += (
            f"{status_emoji} #{o['id']} - {o['service_name']}\n"
            f"   💰 ${o['total_price']:.2f} | كمية: {o['quantity']}\n"
            f"   🔗 `{o['link'][:30]}...`\n\n"
        )
    await update.message.reply_text(text, parse_mode="Markdown")

# ====== شحن الرصيد ======
async def recharge_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    methods = await db.get_payment_methods()
    if not methods:
        await update.message.reply_text("❌ لا توجد طرق دفع متاحة حالياً. تواصل مع الأدمن.")
        return ConversationHandler.END
    
    text = "💳 **طرق الدفع المتاحة:**\n\n"
    for m in methods:
        text += f"• **{m['name']}**\n{m['details']}\n\n"
    text += "💵 **أدخل المبلغ المراد شحنه:**"
    
    await update.message.reply_text(text, reply_markup=cancel_keyboard(), parse_mode="Markdown")
    return WAITING_RECHARGE_AMOUNT

async def got_recharge_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("❌ تم الإلغاء.", reply_markup=main_menu_keyboard())
        return ConversationHandler.END
    
    try:
        amount = float(update.message.text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ أدخل مبلغاً صحيحاً.")
        return WAITING_RECHARGE_AMOUNT
    
    context.user_data['recharge_amount'] = amount
    await update.message.reply_text(
        f"📸 **أرسل صورة إثبات الدفع أو رقم العملية** للمبلغ **${amount:.2f}**:",
        reply_markup=cancel_keyboard(),
        parse_mode="Markdown"
    )
    return WAITING_RECHARGE_PROOF

async def got_recharge_proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ إلغاء":
        await update.message.reply_text("❌ تم الإلغاء.", reply_markup=main_menu_keyboard())
        return ConversationHandler.END
    
    user_id = update.effective_user.id
    amount = context.user_data['recharge_amount']
    
    # حفظ الإثبات (نص أو صورة)
    if update.message.photo:
        proof = update.message.photo[-1].file_id
    else:
        proof = update.message.text
    
    await db.create_recharge_request(user_id, amount, proof)
    
    await update.message.reply_text(
        "✅ **تم إرسال طلب الشحن!**\n\nسيتم مراجعته والرد عليك قريباً.",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown"
    )
    
    # إشعار الأدمن
    try:
        recharges = await db.get_pending_recharges()
        req = recharges[-1] if recharges else None
        if req:
            await update.get_bot().send_message(
                ADMIN_ID,
                f"💰 **طلب شحن جديد!**\n\n"
                f"👤 {update.effective_user.full_name} (`{user_id}`)\n"
                f"💵 المبلغ: ${amount:.2f}",
                reply_markup=manage_recharge_keyboard(req['id'], user_id, amount),
                parse_mode="Markdown"
            )
    except:
        pass
    
    return ConversationHandler.END

# ====== رجوع ======
async def back_to_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cats = await db.get_categories()
    await query.edit_message_text(
        "🛍️ **اختر القسم:**",
        reply_markup=categories_keyboard(cats),
        parse_mode="Markdown"
    )

# ====== ConversationHandlers ======
def get_order_conversation():
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(start_order, pattern="^order_")],
        states={
            WAITING_LINK: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_link)],
            WAITING_QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_quantity)],
            CONFIRM_ORDER: [CallbackQueryHandler(confirm_order, pattern="^(confirm_order_|cancel_order)")],
        },
        fallbacks=[CommandHandler("start", start)],
        per_message=False
    )

def get_recharge_conversation():
    return ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^💰 شحن الرصيد$"), recharge_start)],
        states={
            WAITING_RECHARGE_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, got_recharge_amount)],
            WAITING_RECHARGE_PROOF: [MessageHandler(filters.TEXT | filters.PHOTO, got_recharge_proof)],
        },
        fallbacks=[CommandHandler("start", start)],
        per_message=False
    )
