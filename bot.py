import json
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

from config import (
    BOT_TOKEN,
    ADMIN_ID,
    AFFILIATE_LINK,
    SPONSORED_MESSAGE,
    CHANNEL_ID
)

# ================== DATA ==================
ANIME_LIST = {
    "action": ["Naruto", "Attack on Titan", "Demon Slayer"],
    "romance": ["Your Name", "Horimiya", "Clannad"],
    "fantasy": ["One Piece", "Black Clover", "Jujutsu Kaisen"]
}

# ================== FILE HELPERS ==================
def load(file):
    with open(file, "r") as f:
        return json.load(f)

def save(file, data):
    with open(file, "w") as f:
        json.dump(data, f)

def is_premium(user_id):
    return user_id in load("premium.json")

# ================== AUTH & BAN ==================
async def check_user(update: Update):
    user_id = update.effective_user.id

    if user_id in load("banned.json"):
        await update.message.reply_text("🚫 You are banned from using this bot.")
        return False

    users = load("users.json")
    if user_id not in users:
        users.append(user_id)
        save("users.json", users)

    return True

# ================== START ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_user(update):
        return

    keyboard = [
        [InlineKeyboardButton("🔥 Action", callback_data="action")],
        [InlineKeyboardButton("❤️ Romance", callback_data="romance")],
        [InlineKeyboardButton("✨ Fantasy", callback_data="fantasy")]
    ]

    await update.message.reply_text(
        "🎌 *Anime Discovery Bot*\nChoose a genre 👇",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ================== GENRE HANDLER ==================
async def genre_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    genre = query.data
    anime = random.choice(ANIME_LIST[genre])

    text = f"🎯 *Recommended Anime*\n\n🔥 {anime}\n\n"
    text += f"▶️ Watch here:\n{AFFILIATE_LINK}\n\n"

    if is_premium(user_id):
        text += "⭐ Premium User — Ads Free Experience"
    else:
        text += SPONSORED_MESSAGE

    await query.edit_message_text(text, parse_mode="Markdown")

# ================== AUTO POST ==================
async def auto_post(context: ContextTypes.DEFAULT_TYPE):
    anime = random.choice(sum(ANIME_LIST.values(), []))

    text = (
        f"🎌 *Anime of the Day*\n\n"
        f"🔥 {anime}\n\n"
        f"▶️ Watch here:\n{AFFILIATE_LINK}\n\n"
        f"{SPONSORED_MESSAGE}"
    )

    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text=text,
        parse_mode="Markdown"
    )

# ================== ADMIN ==================
async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    user_id = int(context.args[0])
    banned = load("banned.json")

    if user_id not in banned:
        banned.append(user_id)
        save("banned.json", banned)

    await update.message.reply_text(f"🚫 User {user_id} banned")

async def add_premium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    user_id = int(context.args[0])
    premium = load("premium.json")

    if user_id not in premium:
        premium.append(user_id)
        save("premium.json", premium)

    await update.message.reply_text(f"⭐ User {user_id} is now PREMIUM")

# ================== MAIN ==================
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(genre_handler))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("addpremium", add_premium))

    # 🔥 DAILY AUTO POST (24 HOURS)
    app.job_queue.run_repeating(
        auto_post,
        interval=86400,
        first=15
    )

    print("🤖 FINAL PRO ANIME BOT IS LIVE")
    app.run_polling()

if __name__ == "__main__":
    main()
