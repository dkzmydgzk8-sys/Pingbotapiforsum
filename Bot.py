import requests
import asyncio
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")

# ---------- BASIC ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 Check Host Bot\n\n"
        "Commands:\n"
        "/ping <host>\n"
        "/http <url>\n"
        "/tcp <host> <port>\n"
        "/dns <domain>\n"
        "/info <ip>\n"
        "/whois <domain>\n"
        "/check <host>"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

# ---------- CHECK-HOST ----------

async def check_host(update, host, check_type):
    try:
        r = requests.get(f"https://check-host.net/check-{check_type}?host={host}")
        data = r.json()

        request_id = data["request_id"]
        nodes = data["nodes"]

        await update.message.reply_text(f"⏳ Running {check_type} check...")

        await asyncio.sleep(6)

        result = requests.get(
            f"https://check-host.net/check-result/{request_id}"
        ).json()

        msg = f"🌍 {check_type.upper()} results for {host}:\n\n"

        for node in nodes:
            name = nodes[node][0]

            if node in result and result[node]:
                msg += f"{name}: {result[node]}\n"
            else:
                msg += f"{name}: ❌\n"

        await update.message.reply_text(msg[:4000])

    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

# ---------- COMMANDS ----------

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        await check_host(update, context.args[0], "ping")
    else:
        await update.message.reply_text("Usage: /ping <host>")

async def http(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        await check_host(update, context.args[0], "http")
    else:
        await update.message.reply_text("Usage: /http <url>")

async def tcp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) >= 2:
        host = context.args[0]
        port = context.args[1]
        await check_host(update, f"{host}:{port}", "tcp")
    else:
        await update.message.reply_text("Usage: /tcp <host> <port>")

async def dns(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        await check_host(update, context.args[0], "dns")
    else:
        await update.message.reply_text("Usage: /dns <domain>")

# ---------- INFO ----------

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /info <ip>")
        return

    ip = context.args[0]

    res = requests.get(f"http://ip-api.com/json/{ip}").json()

    msg = (
        f"🌍 IP Info\n\n"
        f"IP: {res.get('query')}\n"
        f"Country: {res.get('country')}\n"
        f"Region: {res.get('regionName')}\n"
        f"City: {res.get('city')}\n"
        f"ISP: {res.get('isp')}"
    )

    await update.message.reply_text(msg)

async def whois(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /whois <domain>")
        return

    domain = context.args[0]

    try:
        res = requests.get(f"https://api.hackertarget.com/whois/?q={domain}")
        await update.message.reply_text(res.text[:4000])
    except:
        await update.message.reply_text("Error fetching WHOIS")

# ---------- COMBO ----------

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /check <host>")
        return

    await ping(update, context)
    await http(update, context)

# ---------- RUN ----------

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("ping", ping))
app.add_handler(CommandHandler("http", http))
app.add_handler(CommandHandler("tcp", tcp))
app.add_handler(CommandHandler("dns", dns))
app.add_handler(CommandHandler("info", info))
app.add_handler(CommandHandler("whois", whois))
app.add_handler(CommandHandler("check", check))

print("Bot is running...")
app.run_polling()
