
import os
import requests
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")


def send_telegram(message):
    if not BOT_TOKEN or not CHAT_ID:
        return False

    response = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={
            "chat_id": CHAT_ID,
            "text": message
        },
        timeout=15
    )

    response.raise_for_status()
    return True


@app.route("/")
def home():
    try:
        now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        send_telegram(
            "💌 Кто-то открыл твоё приглашение!\n"
            f"🕒 Время: {now}"
        )
    except Exception as e:
        app.logger.error("Open notification failed: %s", e)

    return send_from_directory(".", "index.html")


@app.route("/send", methods=["POST"])
def send():
    data = request.get_json(silent=True) or {}

    date = data.get("date", "")
    time = data.get("time", "")
    activity = data.get("activity", "")

    if not date or not time or activity not in [
        "Ужин",
        "Прогулка в парке",
        "Кино",
        "Шахматы"
    ]:
        return jsonify({"error": "Invalid selection"}), 400

    message = (
        "❤️ Новое приглашение принято!\n\n"
        f"📅 Дата: {date}\n"
        f"🕒 Время: {time}\n"
        f"💕 Свидание: {activity}"
    )

    try:
        send_telegram(message)
        return jsonify({"success": True})
    except Exception as e:
        app.logger.error("Telegram notification failed: %s", e)
        return jsonify({"error": "Telegram delivery failed"}), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
