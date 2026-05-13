import aiosqlite
import os

DB_PATH = "shop.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                balance REAL DEFAULT 0.0,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                emoji TEXT DEFAULT '📦',
                active INTEGER DEFAULT 1
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                active INTEGER DEFAULT 1,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                service_id INTEGER,
                quantity INTEGER DEFAULT 1,
                total_price REAL,
                link TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (service_id) REFERENCES services(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS recharge_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount REAL,
                proof TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS payment_methods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                details TEXT NOT NULL,
                active INTEGER DEFAULT 1
            )
        """)
        await db.commit()

# ======== USERS ========
async def get_or_create_user(user_id, username, full_name):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id=?", (user_id,)) as cur:
            user = await cur.fetchone()
        if not user:
            await db.execute(
                "INSERT INTO users (user_id, username, full_name) VALUES (?,?,?)",
                (user_id, username, full_name)
            )
            await db.commit()
            async with db.execute("SELECT * FROM users WHERE user_id=?", (user_id,)) as cur:
                user = await cur.fetchone()
        return dict(user)

async def get_user(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
        return dict(row) if row else None

async def update_balance(user_id, amount):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (amount, user_id))
        await db.commit()

async def deduct_balance(user_id, amount):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET balance = balance - ? WHERE user_id=?", (amount, user_id))
        await db.commit()

async def get_all_users():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users") as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

# ======== CATEGORIES ========
async def get_categories():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM categories WHERE active=1") as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def add_category(name, emoji="📦"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO categories (name, emoji) VALUES (?,?)", (name, emoji))
        await db.commit()

async def delete_category(cat_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE categories SET active=0 WHERE id=?", (cat_id,))
        await db.commit()

# ======== SERVICES ========
async def get_services(category_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM services WHERE category_id=? AND active=1", (category_id,)) as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def get_service(service_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM services WHERE id=?", (service_id,)) as cur:
            row = await cur.fetchone()
        return dict(row) if row else None

async def add_service(category_id, name, description, price):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO services (category_id, name, description, price) VALUES (?,?,?,?)",
            (category_id, name, description, price)
        )
        await db.commit()

async def delete_service(service_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE services SET active=0 WHERE id=?", (service_id,))
        await db.commit()

# ======== ORDERS ========
async def create_order(user_id, service_id, quantity, total_price, link):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO orders (user_id, service_id, quantity, total_price, link) VALUES (?,?,?,?,?)",
            (user_id, service_id, quantity, total_price, link)
        )
        await db.commit()

async def get_user_orders(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT o.*, s.name as service_name FROM orders o
               JOIN services s ON o.service_id = s.id
               WHERE o.user_id=? ORDER BY o.created_at DESC LIMIT 20""",
            (user_id,)
        ) as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def get_all_orders():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT o.*, s.name as service_name, u.full_name as user_name 
               FROM orders o
               JOIN services s ON o.service_id = s.id
               JOIN users u ON o.user_id = u.user_id
               ORDER BY o.created_at DESC LIMIT 50"""
        ) as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def update_order_status(order_id, status):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
        await db.commit()

# ======== RECHARGE ========
async def create_recharge_request(user_id, amount, proof):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO recharge_requests (user_id, amount, proof) VALUES (?,?,?)",
            (user_id, amount, proof)
        )
        await db.commit()

async def get_pending_recharges():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT r.*, u.full_name FROM recharge_requests r
               JOIN users u ON r.user_id = u.user_id
               WHERE r.status='pending' ORDER BY r.created_at DESC"""
        ) as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def approve_recharge(req_id, user_id, amount):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE recharge_requests SET status='approved' WHERE id=?", (req_id,))
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (amount, user_id))
        await db.commit()

async def reject_recharge(req_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE recharge_requests SET status='rejected' WHERE id=?", (req_id,))
        await db.commit()

# ======== PAYMENT METHODS ========
async def get_payment_methods():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM payment_methods WHERE active=1") as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]

async def add_payment_method(name, details):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO payment_methods (name, details) VALUES (?,?)", (name, details))
        await db.commit()

async def delete_payment_method(pm_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE payment_methods SET active=0 WHERE id=?", (pm_id,))
        await db.commit()

# ======== STATS ========
async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cur:
            total_users = (await cur.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM orders") as cur:
            total_orders = (await cur.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM orders WHERE status='pending'") as cur:
            pending_orders = (await cur.fetchone())[0]
        async with db.execute("SELECT SUM(total_price) FROM orders WHERE status='completed'") as cur:
            total_revenue = (await cur.fetchone())[0] or 0
        return {
            "total_users": total_users,
            "total_orders": total_orders,
            "pending_orders": pending_orders,
            "total_revenue": total_revenue
        }
