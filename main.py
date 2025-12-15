from flask import Flask, request
import telebot
import json
import threading
import os

TOKEN = "8213837322:AAEBjQa-b9SFtoXL5W6ox5y0suVJ6DG48eI"
ADMIN_CHAT_ID = 8421735649
API_KEY = "MINETOOLS_SECRET"

app = Flask(__name__)
bot = telebot.TeleBot(TOKEN)

STATS_FILE = "stats.json"

if not os.path.exists(STATS_FILE):
    with open(STATS_FILE, "w") as f:
        json.dump({}, f)


def load_stats():
    with open(STATS_FILE, "r") as f:
        return json.load(f)


def save_stats(data):
    with open(STATS_FILE, "w") as f:
        json.dump(data, f, indent=2)


@app.route("/update", methods=["POST"])
def update_stats():
    if request.headers.get("X-API-KEY") != API_KEY:
        return "Forbidden", 403

    data = request.json
    stats = load_stats()
    stats[data["nickname"]] = data
    save_stats(stats)
    return "OK"


@bot.message_handler(commands=["allstats"])
def allstats(message):
    if message.chat.id != ADMIN_CHAT_ID:
        return

    stats = load_stats()
    if not stats:
        bot.send_message(message.chat.id, "❌ Статистика пуста")
        return

    text = "📊 MineTools — статистика игроков\n\n"
    for nick, s in stats.items():
        text += (
            f"👤 {nick}\n"
            f"⛏ Всего: {s['totalMined']}\n"
            f"💎 Алмазы: {s['diamond']}\n"
            f"🧱 Камень: {s['stone']}\n\n"
        )

    bot.send_message(message.chat.id, text)


def run_flask():
    app.run(host="0.0.0.0", port=10000)


threading.Thread(target=run_flask).start()
bot.infinity_polling()
