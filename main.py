import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
import logging
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, CallbackQueryHandler
)
from config import BOT_TOKEN, ADMIN_ID
from database.db import init_db
from handlers.user_handler import (
    start, my_account, services_menu, my_orders,
    category_selected, service_selected, back_to_categories,
    get_order_conversation, get_recharge_conversation
)
from handlers.admin_handler import (
    admin_panel, stats, all_users,
    list_categories, del_cat,
    list_services, del_svc,
    pending_recharges, approve_recharge, reject_recharge,
    manage_orders, complete_order, reject_order,
    list_payment_methods, del_pm, back_to_main,
    get_add_cat_conversation, get_add_svc_conversation,
    get_add_pm_conversation, get_broadcast_conversation
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

def main():
    asyncio.get_event_loop().run_until_complete(init_db())
    
    app = Application.builder().token(BOT_TOKEN).build()

    # ====== Conversations (أولاً) ======
    app.add_handler(get_order_conversation())
    app.add_handler(get_recharge_conversation())
    app.add_handler(get_add_cat_conversation())
    app.add_handler(get_add_svc_conversation())
    app.add_handler(get_add_pm_conversation())
    app.add_handler(get_broadcast_conversation())

    # ====== Commands ======
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("delcat", del_cat))
    app.add_handler(CommandHandler("delsvc", del_svc))
    app.add_handler(CommandHandler("delpm", del_pm))

    # ====== Callbacks ======
    app.add_handler(CallbackQueryHandler(category_selected, pattern="^cat_"))
    app.add_handler(CallbackQueryHandler(service_selected, pattern="^svc_"))
    app.add_handler(CallbackQueryHandler(back_to_categories, pattern="^back_cats$"))
    app.add_handler(CallbackQueryHandler(approve_recharge, pattern="^approve_"))
    app.add_handler(CallbackQueryHandler(reject_recharge, pattern=r"^reject_\d+$"))
    app.add_handler(CallbackQueryHandler(complete_order, pattern="^complete_"))
    app.add_handler(CallbackQueryHandler(reject_order, pattern="^reject_order_"))

    # ====== Messages ======
    app.add_handler(MessageHandler(filters.Regex("^🛍️ الخدمات$"), services_menu))
    app.add_handler(MessageHandler(filters.Regex("^📦 طلباتي$"), my_orders))
    app.add_handler(MessageHandler(filters.Regex("^👤 حسابي$"), my_account))
    app.add_handler(MessageHandler(filters.Regex("^📊 الإحصائيات$"), stats))
    app.add_handler(MessageHandler(filters.Regex("^👥 المستخدمين$"), all_users))
    app.add_handler(MessageHandler(filters.Regex("^📁 الأقسام$"), list_categories))
    app.add_handler(MessageHandler(filters.Regex("^🛒 الخدمات$"), list_services))
    app.add_handler(MessageHandler(filters.Regex("^💵 طلبات الشحن$"), pending_recharges))
    app.add_handler(MessageHandler(filters.Regex("^📋 إدارة الطلبات$"), manage_orders))
    app.add_handler(MessageHandler(filters.Regex("^💳 طرق الدفع$"), list_payment_methods))
    app.add_handler(MessageHandler(filters.Regex("^🏠 القائمة الرئيسية$"), back_to_main))

    print("✅ البوت يعمل...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
