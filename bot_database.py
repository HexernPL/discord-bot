"""
Schemat bazy danych dla bota Discorda.
Zawiera tabele do przechowywania konfiguracji serwerów, logów, ticketów itp.
"""

import aiosqlite
import sqlite3
from pathlib import Path

DB_PATH = Path("bot_data.db")


async def init_database():
    """Inicjalizacja bazy danych i tworzenie tabel."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS server_config (
                guild_id INTEGER PRIMARY KEY,
                guild_name TEXT,
                log_channel_id INTEGER,
                verification_channel_id INTEGER,
                verification_role_id INTEGER,
                member_count_channel_id INTEGER,
                ban_log_channel_id INTEGER,
                boost_log_channel_id INTEGER,
                join_leave_log_channel_id INTEGER,
                ticket_category_id INTEGER,
                ticket_support_role_id INTEGER,
                giveaway_channel_id INTEGER,
                donator_role_id INTEGER,
                donator_plus_role_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS server_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                log_type TEXT NOT NULL,
                user_id INTEGER,
                target_user_id INTEGER,
                action TEXT,
                reason TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (guild_id) REFERENCES server_config(guild_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                channel_id INTEGER UNIQUE,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                closed_at TIMESTAMP,
                status TEXT DEFAULT 'open',
                FOREIGN KEY (guild_id) REFERENCES server_config(guild_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS giveaways (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                message_id INTEGER UNIQUE,
                channel_id INTEGER NOT NULL,
                prize TEXT NOT NULL,
                winners_count INTEGER DEFAULT 1,
                end_time TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (guild_id) REFERENCES server_config(guild_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS giveaway_participants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                giveaway_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (giveaway_id) REFERENCES giveaways(id),
                UNIQUE(giveaway_id, user_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS verified_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                verified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(guild_id, user_id),
                FOREIGN KEY (guild_id) REFERENCES server_config(guild_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS donators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                donator_tier TEXT DEFAULT 'donator',
                purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                amount REAL,
                UNIQUE(guild_id, user_id),
                FOREIGN KEY (guild_id) REFERENCES server_config(guild_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS bot_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                channel_id INTEGER NOT NULL,
                message_id INTEGER UNIQUE,
                message_type TEXT,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (guild_id) REFERENCES server_config(guild_id)
            )
        """)

        # Tworzenie indeksów dla szybszych zapytań
        await db.execute("CREATE INDEX IF NOT EXISTS idx_logs_guild ON server_logs(guild_id)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_logs_type ON server_logs(log_type)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_tickets_guild ON tickets(guild_id)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_giveaways_guild ON giveaways(guild_id)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_verified_guild ON verified_users(guild_id)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_donators_guild ON donators(guild_id)")

        await db.commit()
        print("✓ Baza danych zainicjalizowana pomyślnie")


# Funkcje pomocnicze do operacji na bazie danych

async def get_server_config(guild_id: int):
    """Pobiera konfigurację serwera."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        async with db.execute(
            "SELECT * FROM server_config WHERE guild_id = ?", (guild_id,)
        ) as cursor:
            return await cursor.fetchone()


async def save_server_config(guild_id: int, config: dict):
    """Zapisuje konfigurację serwera."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        # Sprawdzenie czy już istnieje
        existing = await get_server_config(guild_id)
        
        if existing:
            # Aktualizacja
            fields = ", ".join([f"{k} = ?" for k in config.keys()])
            values = list(config.values()) + [guild_id]
            await db.execute(
                f"UPDATE server_config SET {fields} WHERE guild_id = ?",
                values
            )
        else:
            # Wstawienie nowego
            fields = ", ".join(config.keys())
            placeholders = ", ".join(["?" for _ in config])
            values = list(config.values())
            await db.execute(
                f"INSERT INTO server_config (guild_id, {fields}) VALUES (?, {placeholders})",
                [guild_id] + values
            )
        
        await db.commit()


async def add_log(guild_id: int, log_type: str, user_id: int = None, 
                  target_user_id: int = None, action: str = None, reason: str = None):
    """Dodaje wpis do logów."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT INTO server_logs 
               (guild_id, log_type, user_id, target_user_id, action, reason)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (guild_id, log_type, user_id, target_user_id, action, reason)
        )
        await db.commit()


async def get_logs(guild_id: int, log_type: str = None, limit: int = 50):
    """Pobiera logi serwera."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        if log_type:
            async with db.execute(
                """SELECT * FROM server_logs 
                   WHERE guild_id = ? AND log_type = ?
                   ORDER BY timestamp DESC LIMIT ?""",
                (guild_id, log_type, limit)
            ) as cursor:
                return await cursor.fetchall()
        else:
            async with db.execute(
                """SELECT * FROM server_logs 
                   WHERE guild_id = ?
                   ORDER BY timestamp DESC LIMIT ?""",
                (guild_id, limit)
            ) as cursor:
                return await cursor.fetchall()


async def create_ticket(guild_id: int, channel_id: int, user_id: int):
    """Tworzy nowy ticket."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT INTO tickets (guild_id, channel_id, user_id)
               VALUES (?, ?, ?)""",
            (guild_id, channel_id, user_id)
        )
        await db.commit()


async def close_ticket(channel_id: int):
    """Zamyka ticket."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """UPDATE tickets SET status = 'closed', closed_at = CURRENT_TIMESTAMP
               WHERE channel_id = ?""",
            (channel_id,)
        )
        await db.commit()


async def get_ticket(channel_id: int):
    """Pobiera informacje o tickecie."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        async with db.execute(
            "SELECT * FROM tickets WHERE channel_id = ?", (channel_id,)
        ) as cursor:
            return await cursor.fetchone()


async def create_giveaway(guild_id: int, message_id: int, channel_id: int, 
                         prize: str, winners_count: int, end_time):
    """Tworzy nowy giveaway."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT INTO giveaways 
               (guild_id, message_id, channel_id, prize, winners_count, end_time)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (guild_id, message_id, channel_id, prize, winners_count, end_time)
        )
        await db.commit()


async def add_giveaway_participant(giveaway_id: int, user_id: int):
    """Dodaje uczestnika do giveaway."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        try:
            await db.execute(
                """INSERT INTO giveaway_participants (giveaway_id, user_id)
                   VALUES (?, ?)""",
                (giveaway_id, user_id)
            )
            await db.commit()
            return True
        except sqlite3.IntegrityError:
            return False


async def verify_user(guild_id: int, user_id: int):
    """Weryfikuje użytkownika."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        try:
            await db.execute(
                """INSERT INTO verified_users (guild_id, user_id)
                   VALUES (?, ?)""",
                (guild_id, user_id)
            )
            await db.commit()
            return True
        except sqlite3.IntegrityError:
            return False


async def is_verified(guild_id: int, user_id: int):
    """Sprawdza czy użytkownik jest zweryfikowany."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        async with db.execute(
            "SELECT * FROM verified_users WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id)
        ) as cursor:
            return await cursor.fetchone() is not None


async def add_donator(guild_id: int, user_id: int, tier: str = "donator", amount: float = 0):
    """Dodaje donatora."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        existing = await db.execute(
            "SELECT * FROM donators WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id)
        )
        existing_row = await existing.fetchone()
        
        if existing_row:
            await db.execute(
                """UPDATE donators SET donator_tier = ?, amount = ?
                   WHERE guild_id = ? AND user_id = ?""",
                (tier, amount, guild_id, user_id)
            )
        else:
            await db.execute(
                """INSERT INTO donators (guild_id, user_id, donator_tier, amount)
                   VALUES (?, ?, ?, ?)""",
                (guild_id, user_id, tier, amount)
            )
        
        await db.commit()


async def get_donator(guild_id: int, user_id: int):
    """Pobiera informacje o donatorze."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        async with db.execute(
            "SELECT * FROM donators WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id)
        ) as cursor:
            return await cursor.fetchone()
