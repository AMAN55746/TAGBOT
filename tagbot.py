from telethon import TelegramClient, events, Button
import asyncio
import json
import os

# ========= CONFIG =========
API_ID = 39179502
API_HASH = "83a65977981bc29a77dda80c7fbd3d2f"
BOT_TOKEN = "8417391755:AAGkofmBEDzwrGAxeSaLye64bBKePJxokwg"
OWNER_ID = 7997219207
GROUPS_FILE = "groups.json"
# ==========================

client = TelegramClient("tagger", API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# ---------- GROUP STORAGE ----------
if os.path.exists(GROUPS_FILE):
    with open(GROUPS_FILE, "r") as f:
        GROUPS = set(json.load(f))
else:
    GROUPS = set()

def save_groups():
    with open(GROUPS_FILE, "w") as f:
        json.dump(list(GROUPS), f)

# ---------- AUTO REGISTER GROUP ----------
@client.on(events.NewMessage)
async def auto_register(event):
    if event.is_group:
        if event.chat_id not in GROUPS:
            GROUPS.add(event.chat_id)
            save_groups()

# ---------- START ----------
@client.on(events.NewMessage(pattern="/start"))
async def start(event):
    if event.is_private:
        await event.reply(
            "👋 **Welcome!**\n\n"
            "🤖 I’m a **FREE Tagger Bot**\n\n"
            "✨ What I do:\n"
            "• Tag all members in groups\n"
            "• Fast & safe\n"
            "• No payment required\n\n"
            "📌 How to use:\n"
            "1️⃣ Add me to your group\n"
            "2️⃣ Make me **ADMIN**\n"
            "3️⃣ Use `/tagall`\n\n"
            "ℹ️ Type /help for help",
            buttons=[
                [Button.inline("➕ How to Make Admin", b"make_admin")]
            ]
        )
    else:
        await event.reply(
            "✅ **I’m active here!**\n"
            "👑 Admins can use `/tagall`"
        )

# ---------- HELP ----------
@client.on(events.NewMessage(pattern="/help"))
async def help_cmd(event):
    await event.reply(
        "🤖 **Help Menu**\n\n"
        "🔹 `/tagall`\n"
        "• Tags all members\n"
        "• Group owner & admins only\n\n"
        "🛡 Bot must be **ADMIN**\n"
        "💯 Completely FREE\n\n"
        "❓ Need admin help? Click below",
        buttons=[
            [Button.inline("➕ Make Bot Admin", b"make_admin")]
        ]
    )

# ---------- INLINE BUTTON ----------
@client.on(events.CallbackQuery(data=b"make_admin"))
async def make_admin_info(event):
    await event.answer()
    await event.edit(
        "🛡 **How to Make Bot Admin**\n\n"
        "1️⃣ Open your group\n"
        "2️⃣ Go to *Group Settings*\n"
        "3️⃣ Open *Administrators*\n"
        "4️⃣ Add this bot\n"
        "5️⃣ Enable these permissions:\n"
        "   • Delete messages\n"
        "   • Pin messages\n"
        "   • Manage messages\n\n"
        "✅ Done! Now `/tagall` will work."
    )

# ---------- BOT ADDED ----------
@client.on(events.ChatAction)
async def bot_added(event):
    if event.user_added or event.user_joined:
        me = await client.get_me()
        if event.user_id == me.id:
            await event.reply(
                "👋 **Thanks for adding me!**\n\n"
                "🛡 Please make me **ADMIN** to work.\n"
                "👑 Admins can use `/tagall`\n\n"
                "ℹ️ I’m **FREE** & safe."
            )

# ---------- TAG ALL (ADMINS) ----------
@client.on(events.NewMessage(pattern="/tagall"))
async def tag_all(event):
    if not event.is_group:
        return

    try:
        sender = await event.get_sender()
        perms = await client.get_permissions(event.chat_id, sender.id)
        if not (perms.is_admin or perms.is_creator):
            await event.reply(
                "🚫 **Only group owner or admins can use this.**"
            )
            return
    except:
        await event.reply("❌ Admin check failed")
        return

    mentions = []
    async for user in client.iter_participants(event.chat_id):
        if user.bot:
            continue
        if user.username:
            mentions.append(f"@{user.username}")
        else:
            name = user.first_name or "User"
            mentions.append(f"[{name}](tg://user?id={user.id})")

    text = ""
    for m in mentions:
        if len(text + m) > 3900:
            await event.reply(text)
            text = ""
            await asyncio.sleep(1)
        text += m + " "

    if text:
        await event.reply(text)

# ---------- SENDALL (OWNER ONLY | HIDDEN) ----------
@client.on(events.NewMessage(pattern=r"/sendall (.+)"))
async def send_all(event):
    if event.sender_id != OWNER_ID:
        return  # silent ignore

    message = event.pattern_match.group(1)

    for gid in list(GROUPS):
        try:
            await client.send_message(gid, message)
            await asyncio.sleep(1)
        except:
            continue

print("🤖 Bot running (polished mode)")
client.run_until_disconnected()
