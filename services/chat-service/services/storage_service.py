# services/chat-service/services/storage_service.py

import os
import json
from datetime import datetime
import aiosqlite
from utils.logger import setup_logger

logger = setup_logger(__name__)

STORAGE_DIR = os.getenv("STORAGE_DIR", "storage")
DB_FILE = os.path.join(STORAGE_DIR, "travel_assistant.db")


class StorageService:

    @staticmethod
    async def initialize_storage():
        os.makedirs(STORAGE_DIR, exist_ok=True)
        try:
            async with aiosqlite.connect(DB_FILE) as db:
                await db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS search_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT,
                        query TEXT,
                        city TEXT,
                        intent TEXT,
                        tools_used TEXT,
                        timestamp TEXT
                    )
                    """
                )
                await db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS favorites (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        item_id TEXT,
                        item_type TEXT,
                        data TEXT,
                        timestamp TEXT
                    )
                    """
                )
                await db.commit()
            logger.info(f"SQLite database initialized at: {DB_FILE}")
        except Exception as e:
            logger.error(f"Failed to initialize SQLite database: {e}")

    @staticmethod
    async def save_search(data: dict):
        try:
            timestamp = datetime.utcnow().isoformat()
            tools_used = json.dumps(data.get("tools_used", []))
            async with aiosqlite.connect(DB_FILE) as db:
                await db.execute(
                    """
                    INSERT INTO search_history (session_id, query, city, intent, tools_used, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data.get("session_id"),
                        data.get("query"),
                        data.get("city"),
                        data.get("intent"),
                        tools_used,
                        timestamp,
                    )
                )
                
                # Keep only the last 100 searches to emulate the old behavior
                await db.execute(
                    """
                    DELETE FROM search_history 
                    WHERE id NOT IN (
                        SELECT id FROM search_history ORDER BY id DESC LIMIT 100
                    )
                    """
                )
                await db.commit()
        except Exception as e:
            logger.warning(f"Storage save failed: {e}")

