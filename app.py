import os, json, random
from telegram import *
from telegram.ext import *

TOKEN = os.getenv("8721085517:AAE6BGzjnjc3g-ajyjNjjZzsknpx8Blfv6A")
ADMIN_ID = 6454844200
CHANNEL = "@cherrypro8bph4cck"

DB = "database.json"

def load():
if not os.path.exists(DB):
return {"balance":{}, "stock":{}, "history":{}, "banned":[], "pending":{}, "resellers":[]}
return json.load(open(DB))

def save(d): json.dump(d, open(DB,"w"), indent=4)

---------- START ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
db = load()
user = str(update.effective_user.id)

if user in db["banned"]: return

db["balance"].setdefault(user, 0)
db["history"].setdefault(user, [])
save(db)

text = f"""

💻 <b>PROX STORE ULTRA</b>

👤 {update.effective_user.first_name}
🆔 {user}
💰 ₹{db['balance'][user]}

⚡ Select your system ⚡
"""

btn = [
    [InlineKeyboardButton("🎱 8 Ball Pool", callback_data="game")],
    [InlineKeyboardButton("💰 Deposit", callback_data="deposit")],
    [InlineKeyboardButton("📊 History", callback_data="history")],
    [InlineKeyboardButton("💼 Reseller", callback_data="reseller")],
    [InlineKeyboardButton("☎️ Support", url="https://t.me/CherryPro8ballpool")]
]

await update.message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(btn))

---------- PRODUCTS ----------

PRODUCTS = {
"Aim King 👑":[("3 Day (N)",450),("3 Day (F)",550),("7 Day (N)",750),("7 Day (F)",900),("30 Day (N)",1900),("30 Day (F)",2100)],
"Snake 🐍":[("3 Day",400),("10 Day",850),("30 Day",1650)],
"Wolf 🐺":[("1 Day (A)",160),("1 Day (i)",250),("7 Day (A)",550),("7 Day (i)",650),("30 Day (A)",1200),("30 Day (i)",1320)],
"Ninja":[("3 Day",550),("7 Day",800),("30 Day",1600)]
}

---------- BUTTONS ----------

async def btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
q = update.callback_query
await q.answer()
db = load()
user = str(q.from_user.id)

if q.data=="game":
    b = [
        [InlineKeyboardButton("🔥 KOS", callback_data="kos")],
        [InlineKeyboardButton("Snake 🐍", callback_data="Snake 🐍")],
        [InlineKeyboardButton("Ninja", callback_data="Ninja")],
        [InlineKeyboardButton("Wolf 🐺", callback_data="Wolf 🐺")],
        [InlineKeyboardButton("Aim King 👑", callback_data="Aim King 👑")]
    ]
    await q.message.edit_text("Select Product", reply_markup=InlineKeyboardMarkup(b))

elif q.data in PRODUCTS:
    plans = PRODUCTS[q.data]
    b = [[InlineKeyboardButton(f"{p} - ₹{pr}", callback_data=f"buy|{q.data}|{p}|{pr}")] for p,pr in plans]
    await q.message.edit_text(q.data, reply_markup=InlineKeyboardMarkup(b))

elif q.data=="kos":
    b=[
        [InlineKeyboardButton("Virtual", callback_data="kosv")],
        [InlineKeyboardButton("Mod Menu", callback_data="kosm")]
    ]
    await q.message.edit_text("KOS Options", reply_markup=InlineKeyboardMarkup(b))

elif q.data=="kosv":
    plans=[("1 Day (M)",130),("1 Day (A)",170),("7 Day (M)",450),("7 Day (A)",500),("15 Day (M)",700),("15 Day (A)",950),("30 Day (M)",1250),("30 Day (A)",1600)]
    b=[[InlineKeyboardButton(f"{p} - ₹{pr}", callback_data=f"buy|KOS VIRTUAL|{p}|{pr}")] for p,pr in plans]
    await q.message.edit_text("KOS VIRTUAL", reply_markup=InlineKeyboardMarkup(b))

elif q.data=="kosm":
    plans=[("7 Day",350),("15 Day",500),("30 Day",900)]
    b=[[InlineKeyboardButton(f"{p} - ₹{pr}", callback_data=f"buy|KOS MOD|{p}|{pr}")] for p,pr in plans]
    await q.message.edit_text("KOS MOD MENU", reply_markup=InlineKeyboardMarkup(b))

elif q.data.startswith("buy"):
    _, product, plan, price = q.data.split("|")
    price=int(price)

    discount = 20 if user in db["resellers"] else 0
    final_price = price - discount

    if db["balance"][user] < final_price:
        await q.message.reply_text("❌ Not enough balance\nContact @CherryPro8ballpool")
        return

    if product not in db["stock"] or not db["stock"][product]:
        await q.message.reply_text("❌ Out of stock")
        return

    key = db["stock"][product].pop(0)
    db["balance"][user] -= final_price
    db["history"][user].append(f"{product} - {plan}")
    save(db)

    await q.message.reply_text(f"🔥 KEY GENERATED 🔥\n\n🔑 {key}")

elif q.data=="deposit":
    await q.message.reply_text("💳 Pay via QR\nThen send screenshot")

elif q.data=="history":
    h="\n".join(db["history"][user]) or "No history"
    await q.message.reply_text(h)

elif q.data=="reseller":
    await q.message.reply_text("Send /resellerpass to activate")

---------- PAYMENT ----------

async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
db=load()
user=str(update.effective_user.id)

file_id = update.message.photo[-1].file_id
db["pending"][user]=file_id
save(db)

kb=[
    [InlineKeyboardButton("Approve", callback_data=f"ap|{user}")],
    [InlineKeyboardButton("Reject", callback_data=f"rej|{user}")]
]

await context.bot.send_photo(chat_id=ADMIN_ID, photo=file_id, caption=f"Payment from {user}", reply_markup=InlineKeyboardMarkup(kb))

async def admin_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
q=update.callback_query
await q.answer()
db=load()

action,user=q.data.split("|")

if action=="ap":
    db["balance"][user]+=500
    save(db)
    await context.bot.send_message(user,"✅ Payment Approved")

elif action=="rej":
    await context.bot.send_message(user,"❌ Payment Rejected")

---------- ADMIN ----------

async def addstock(update,context):
if update.effective_user.id!=ADMIN_ID:return
product=context.args[0]
key=context.args[1]
db=load()
db["stock"].setdefault(product,[]).append(key)
save(db)
await update.message.reply_text("Added")

async def addbal(update,context):
if update.effective_user.id!=ADMIN_ID:return
user=context.args[0]
amt=int(context.args[1])
db=load()
db["balance"][user]+=amt
save(db)
await update.message.reply_text("Done")

async def ban(update,context):
if update.effective_user.id!=ADMIN_ID:return
user=context.args[0]
db=load()
db["banned"].append(user)
save(db)

async def unban(update,context):
if update.effective_user.id!=ADMIN_ID:return
user=context.args[0]
db=load()
db["banned"].remove(user)
save(db)

async def broadcast(update,context):
if update.effective_user.id!=ADMIN_ID:return
msg=" ".join(context.args)
db=load()
for u in db["balance"]:
try: await context.bot.send_message(u,msg)
except: pass

---------- RUN ----------

app=ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start",start))
app.add_handler(CommandHandler("addstock",addstock))
app.add_handler(CommandHandler("addbal",addbal))
app.add_handler(CommandHandler("ban",ban))
app.add_handler(CommandHandler("unban",unban))
app.add_handler(CommandHandler("broadcast",broadcast))

app.add_handler(CallbackQueryHandler(btn))
app.add_handler(MessageHandler(filters.PHOTO, photo))
app.add_handler(CallbackQueryHandler(admin_btn, pattern="^(ap|rej)"))

print("ULTRA RUNNING")
app.run_polling()