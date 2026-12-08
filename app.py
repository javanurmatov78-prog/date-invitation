
import os
import requests
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

@app.route("/send", methods=["POST"])
def send():
    if not BOT_TOKEN or not CHAT_ID:
        return jsonify({"error": "Server is not configured"}), 500

    data = request.get_json(silent=True) or {}
    date = data.get("date", "")
    time = data.get("time", "")
    activity = data.get("activity", "")

    if not date or not time or activity not in [
        "Ужин", "Прогулка в парке", "Кино", "Шахматы"
    ]:
        return jsonify({"error": "Invalid selection"}), 400

    message = (
        "❤️ Новое приглашение принято!\n\n"
        f"📅 Дата: {date}\n"
        f"🕒 Время: {time}\n"
        f"💕 Свидание: {activity}"
    )

    response = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": message},
        timeout=15
    )

    if not response.ok:
        return jsonify({"error": "Telegram delivery failed"}), 502

    return jsonify({"success": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
