# services/chat-service/services/storage_service.py

import json
import os
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)

STORAGE_DIR = os.getenv("STORAGE_DIR", "storage")
HISTORY_FILE = os.path.join(STORAGE_DIR, "search_history.json")
FAVORITES_FILE = os.path.join(STORAGE_DIR, "favorites.json")


class StorageService:

    @staticmethod
    def initialize_storage():
        os.makedirs(STORAGE_DIR, exist_ok=True)
        for filepath, default in [
            (HISTORY_FILE, {"searches": []}),
            (FAVORITES_FILE, {"favorites": []}),
        ]:
            if not os.path.exists(filepath):
                with open(filepath, "w") as f:
                    json.dump(default, f, indent=2)
                logger.info(f"Created: {filepath}")

    @staticmethod
    def save_search(data: dict):
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
            data["timestamp"] = datetime.utcnow().isoformat()
            history["searches"].append(data)
            history["searches"] = history["searches"][-100:]  # keep last 100
            with open(HISTORY_FILE, "w") as f:
                json.dump(history, f, indent=2)
        except Exception as e:
            logger.warning(f"Storage save failed: {e}")
