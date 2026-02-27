import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def send_telegram(message):
    """텔레그램 봇으로 메시지를 전송한다."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
    }

    response = requests.post(url, json=payload)
    response.raise_for_status()
    print("📨 텔레그램 전송 완료!")
    return response.json()


def get_updates(offset=None):
    """텔레그램 봇의 새 메시지를 가져온다 (long polling)."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    params = {"timeout": 30}
    if offset is not None:
        params["offset"] = offset

    response = requests.get(url, params=params, timeout=35)
    response.raise_for_status()
    return response.json().get("result", [])


def send_reply(chat_id, text):
    """특정 chat_id에 메시지를 전송한다."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    if len(text) > 4000:
        text = text[:4000] + "\n\n... (메시지가 너무 길어서 잘렸습니다)"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }
    response = requests.post(url, json=payload)
    response.raise_for_status()
    return response.json()
