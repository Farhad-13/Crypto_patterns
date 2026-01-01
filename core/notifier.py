import os
import requests
from dotenv import load_dotenv
from pathlib import Path
from .logger import logger_info, logger_error


env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID", "") 
CHAT_IDS = [chat.strip() for chat in CHAT_ID.split(",") if chat.strip()]

messages_file = Path(__file__).resolve().parent.parent / "Messages_sent_to_Telegram.txt"

def send_message(alert: str):
    """
    Send a message with the Telegram bot to the specified chat_id 
    and store it in Messages_sent_to_Telegram.txt to avoid duplicates
    """
    if not BOT_TOKEN or not CHAT_IDS:
        logger_error("BOT_TOKEN or CHAT_ID are not defined")
        return

    if not messages_file.exists():
        messages_file.touch()

    alert_norm = alert.strip()

    with messages_file.open("a+", encoding="utf-8") as f:
        f.seek(0) 
        for line in f:
            if line.strip() == alert_norm:
                return

        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        for chat_id in CHAT_IDS:
            payload = {
                "chat_id": chat_id,
                "text": alert
            }
            try:
                resp = requests.post(url, json=payload, timeout=10)
                data = resp.json()
                if not data.get("ok"):
                    logger_error(f"Error sending to {chat_id}: {resp.text}")
                else:
                    logger_info(f"alert sent to Telegram chat_id {chat_id} successfully.")
            except Exception as e:
                logger_error(f"Exception when alert message to Telegram chat_id {chat_id}: {e}")

        f.write(alert_norm + "\n")
        
    return  
