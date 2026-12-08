from dotenv import load_dotenv
load_dotenv()
import os
import requests
from flask import Flask, request
app = Flask(__name__)

# ================= CONFIG =================
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
BOT_TOKEN = os.getenv("BOT_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "codenine123")

# ===== 3 BUTTONS - VIEW MENU / DEMO SHOP / ABOUT =====

def send_welcome_buttons(to):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": "👋 Welcome to CodeNiNE!\nBuilt to Complete / Style\n\nWhat do you need?"},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "VIEW_MENU", "title": "View Menu"}},
                    {"type": "reply", "reply": {"id": "DEMO_SHOP", "title": "Demo Shop"}},
                    {"type": "reply", "reply": {"id": "ABOUT", "title": "About"}}
                ]
            }
        }
    }
    requests.post(url, headers=headers, json=payload)

def send_demo_shop(to):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {"text": "🛒 Welcome to Demo Shop - Wally Orders!\nTry it like a real customer.\n\nPick a category:"},
            "action": {
                "button": "Shop Now",
                "sections": [{
                    "title": "Demo Shop",
                    "rows": [
                        {"id": "DEMO_BURGERS", "title": "Burgers", "description": "Beef, Chicken, Cheese"},
                        {"id": "DEMO_PIZZAS", "title": "Pizzas", "description": "Margherita, Chicken Mayo"},
                        {"id": "DEMO_DRINKS", "title": "Drinks", "description": "Coke, Juice, Water"},
                        {"id": "DEMO_DESSERTS", "title": "Desserts", "description": "Ice Cream, Malva"}
                    ]
                }]
            }
        }
    }
    requests.post(url, headers=headers, json=payload)
# ================= MENU =================
# NEW MENU - Added Wally Orders as 5
MENU = """👋 Welcome to CodeNiNE! Built to Complete / Style
1️⃣ Website Packages
2️⃣ Bot Packages
3️⃣ E-Commerce Packages
4️⃣ Custom Trading Bots
5️⃣ Wally Orders WhatsApp Shop
6️⃣ Talk to Founder Walter
7️⃣ Full CodeNiNE Catalog
Reply with number (1-7) or type MENU"""

# ================= PACKAGES WITH PICTURES =================
# Replace these links with your real pictures uploaded to your website / Imgur / Cloudinary
# Each package = 3 cards that look like horizontal scroll in chat
PACKAGES = {
    "1": [
        {"image": "https://codenine.dev/images/website-basic.jpg", "caption": "🌐 *Basic Website - R1,500*\n1-page website + WhatsApp button + Gallery\n\nTap to order: Reply ORDER 1A"},
        {"image": "https://codenine.dev/images/website-standard.jpg", "caption": "🌐 *Standard Website - R2,500* ⭐ MOST POPULAR\nE-commerce + Cart + Pay + 5 pages\n\nTap to order: Reply ORDER 1B"},
        {"image": "https://codenine.dev/images/website-fleet.jpg", "caption": "🌐 *Fleet Website - R6,500*\nFull company site + Fleet management\n\nTap to order: Reply ORDER 1C"},
    ],
    "2": [
        {"image": "https://codenine.dev/images/bot-starter.jpg", "caption": "🤖 *Auto Reply Bot - R1,500*\nAnswers customers 24/7 on WhatsApp\n\nReply ORDER 2A"},
        {"image": "https://codenine.dev/images/bot-ai.jpg", "caption": "🤖 *AI Business Bot - R2,800* ⭐ MOST POPULAR\nSmart AI, menu, catalogue, orders\n\nReply ORDER 2B"},
        {"image": "https://codenine.dev/images/bot-pro.jpg", "caption": "🤖 *Pro Bot - R5,000*\nTrading Bot / Advanced automation\n\nReply ORDER 2C"},
    ],
    "3": [
        {"image": "https://codenine.dev/images/shop-basic.jpg", "caption": "🛒 *Basic Shop - R2,500*\nProducts + Cart + WhatsApp Order\n\nReply ORDER 3A"},
        {"image": "https://codenine.dev/images/shop-pro.jpg", "caption": "🛒 *Pro Shop - R4,500*\nPayment Gateway + Inventory\n\nReply ORDER 3B"},
        {"image": "https://codenine.dev/images/shop-fleet.jpg", "caption": "🛒 *Fleet Shop - R6,500*\nFull management system\n\nReply ORDER 3C"},
    ],
    "5": [
        {"image": "https://codenine-website-o06t.onrender.com/images/individual.jpeg", "caption": "🟢 *Wally Orders - Individual Shop - R999*\nYour own WhatsApp Shop, catalogue, orders\n\nReply ORDER 5A"},
        {"image": "https://codenine-website-o06t.onrender.com/images/mall.listing.jpeg", "caption": "🟢 *Wally Orders - Mall Listing - R499*\nYour shop inside Wally Orders Mall\n\nReply ORDER 5B"},
        {"image": "https://codenine-website-o06t.onrender.com/images/combo.jpeg", "caption": "🟢 *Wally Orders - Combo - R1,299* ⭐ BEST VALUE\nIndividual + Mall, both\n\nReply ORDER 5C"},
    ],
}

def get_bot_reply(msg):
    if not msg:
        return MENU
    m = msg.lower().strip()
    if m in ["hi", "hello", "hey", "menu", "/start", "start", "sawubona", "dumela"]:
        return MENU
    # ORDER handling - when customer taps Order
    if m.startswith("order"):
        return f"✅ *Order Received: {m.upper()}*\n\nThanks! Walter will contact you now to confirm and start your project.\n\nOr chat direct: +27 69 107 7549\n\nType MENU for more"
    if m == "1":
        return "🌐 *WEBSITE CATALOG: Scroll to see packages 👇*\n\nSTARTER R1,500 - Gallery + Whatsapp button\nSTANDARD R2,500 - MOST POPULAR - E-commerce + Cart + Pay\nFLEET R6,500 - Full company site + Fleet management\n\nADD: Logo R750, Domain R500/yr, Hosting R300/yr\n\nType MENU"
    if m == "2":
        return "🤖 *BOT CATALOG: Scroll to see packages 👇*\n\nSTARTER R1,500 - Auto Reply Bot\nSTANDARD R2,800 - MOST POPULAR - AI Business Bot\nPRO R5,000 - Trading Bot\n\nWorks on Whatsapp, Telegram, Instagram, Website\n\nType MENU"
    if m == "3":
        return "🛒 *E-COMMERCE CATALOG: Scroll 👇*\n\nBasic Shop R2,500 - Products + Cart + Whatsapp Order\nPro Shop R4,500 - Payment Gateway + Inventory\nFLEET R6,500 - Full management\n\nType MENU"
    if m == "4":
        return "⚙️ *CUSTOM TRADING BOTS:*\n\nMetaTrader 4/5 Bots - R5,000+\nCrypto Bots - R5,000+\nForex Automation\n\nTalk to Walter for custom quote\n\nType MENU"
    if m == "5":
        return "🟢 *WALLY ORDERS - WHATSAPP SHOP: Scroll 👇*\n\nIndividual Shop R999 - Your own WhatsApp Shop\nMall Listing R499 - Inside Wally Orders Mall\nCombo R1,299 - BEST VALUE - Both\n\nWe build your shop in 1 day. You get orders on WhatsApp.\n\nType MENU"
    if m == "6":
        return "📞 *TALK TO FOUNDER:*\n\nWalter Madhlangobe\nWhatsApp: +27 69 107 7549\nTelegram: @CodeNINE_dev\nEmail: walter@codenine.dev\n\nType MENU"
    if m == "7":
        return "📂 *FULL CODENINE CATALOG:*\n\nWe build:\n• Websites\n• Whatsapp/Telegram Bots\n• E-Commerce\n• Trading Bots\n• Wally Orders WhatsApp Shops\n• Company Logos\n\nVisit: codenine.dev\n\nType MENU"
    return f"You said: {msg}\n\n{MENU}"

# ================= SEND FUNCTIONS =================
def send_whatsapp_message(to, text):
    if not WHATSAPP_TOKEN or not PHONE_NUMBER_ID:
        print("No WA TOKEN")
        return
    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": text}}
    r = requests.post(url, headers=headers, json=payload)
    print(f"WA -> {r.status_code}")

def send_whatsapp_image(to, image_url, caption):
    # NEW: Sends picture + caption - this is the website-feel carousel
    if not WHATSAPP_TOKEN or not PHONE_NUMBER_ID:
        return
    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "image",
        "image": {"link": image_url, "caption": caption}
    }
    r = requests.post(url, headers=headers, json=payload)
    print(f"WA IMAGE -> {r.status_code} {r.text[:200]}")

def send_package_carousel(to, package_key):
    # Sends 3 images one after another = looks like horizontal scroll
    if package_key in PACKAGES:
        for item in PACKAGES[package_key]:
            send_whatsapp_image(to, item["image"], item["caption"])

def send_telegram_message(chat_id, text):
    if not BOT_TOKEN:
        print("No BOT_TOKEN")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    r = requests.post(url, json=payload)
    print(f"TG -> {r.status_code} {r.text[:100]}")

# ================= ROUTES =================
@app.route("/")
def home():
    return "CodeNiNE Bot Live - Telegram + Whatsapp - ACTIVE"

@app.route("/website")
def website():
    for path in ["templates/index.html", "index.html"]:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read(), 200, {"Content-Type": "text/html"}
    return "index.html NOT FOUND", 404

@app.route("/logo.png")
def logo():
    for path in ["templates/logo.png", "logo.png", "static/logo.png"]:
        if os.path.exists(path):
            from flask import send_file
            return send_file(path, mimetype="image/png")
    return "logo not found", 404
@app.route("/images/<filename>")
def serve_image(filename):
    for path in [f"static/images/{filename}", f"templates/images/{filename}", f"images/{filename}"]:
        if os.path.exists(path):
            from flask import send_file
            return send_file(path)
    return "image not found", 404
@app.route("/privacy-policy")
def privacy_policy():
    return """ <html><head><title>Privacy Policy - CodeNiNE</title></head> <body style="font-family:Arial; padding:40px; max-width:800px; margin:auto;"> <h1>Privacy Policy - CodeNiNE</h1> <p><b>Effective Date:</b> November 1, 2026</p> <p>CodeNiNE ("we", "us") respects your privacy. This policy explains how we handle data for our WhatsApp and Telegram bots.</p> <h2>1. Information We Collect</h2> <p>We only collect your phone number, name, and messages you send to our bot to provide services.</p> <h2>2. How We Use It</h2> <p>To reply to your inquiries, provide catalog information, and connect you to our founder Walter.</p> <h2>3. No Sharing</h2> <p>We do not sell or share your data with third parties. Data stays on our secure servers (Render).</p> <h2>4. Contact</h2> <p>Email: walter@codenine.dev | WhatsApp: +27 81 211 6710</p> <p>©️ 2026 CodeNiNE - Built to Complete</p> </body></html> """, 200

@app.route("/telegram", methods=["GET", "POST"])
def telegram_webhook():
    if request.method == "GET":
        return "Telegram webhook is ACTIVE! Go send /start in Telegram", 200
    data = request.get_json()
    print(f"Telegram incoming: {data}")
    try:
        if data and "message" in data:
            chat_id = data["message"]["chat"]["id"]
            text = data["message"].get("text", "")
            reply = get_bot_reply(text)
            send_telegram_message(chat_id, reply)
    except Exception as e:
        print(f"Telegram Error: {e}")
    return "ok", 200

@app.route("/webhook", methods=["GET", "POST"])
def whatsapp_webhook():
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Verification failed", 403
    data = request.get_json()
    print(f"WhatsApp incoming: {data}")
    try:
        if data and "entry" in data:
            entry = data["entry"][0]["changes"][0]["value"]
            if "messages" in entry:
                msg_obj = entry["messages"][0]
                from_num = msg_obj["from"]
                # === BUTTON CLICKS - PASTE HERE ===
                if msg_obj.get("type") == "interactive":
                    interactive = msg_obj["interactive"]
                    if "button_reply" in interactive:
                        btn_id = interactive["button_reply"]["id"]
                    else:
                        btn_id = interactive["list_reply"]["id"]

                    if btn_id == "VIEW_MENU":
                        send_menu_list(from_num)
                    elif btn_id == "DEMO_SHOP":
                        send_demo_shop(from_num)
                    elif btn_id == "ABOUT":
                        send_whatsapp_message(from_num,
                                              "✨ About CodeNiNE\nWe build websites, bots, e-commerce & trading bots.\nBuilt to Complete / Style.\n\nTap View Menu to see packages.")
                        send_welcome_buttons(from_num)
                    elif btn_id.startswith("MENU_"):
                        num = btn_id.replace("MENU_", "")
                        send_whatsapp_message(from_num, MENU.get(num, "Package not found"))
                        if num in ["1", "2", "3", "5"]:
                            send_package_carousel(from_num, num)
                    elif btn_id.startswith("DEMO_"):
                        send_whatsapp_message(from_num, f"You clicked {btn_id} - Demo menu coming next!")
                    return "ok", 200
                text = msg_obj.get("text", {}).get("body", "")
                # === HI -> SHOW 3 BUTTONS ===
                if text and text.strip().lower() in ["hi", "hello", "hey", "menu"]:
                    send_welcome_buttons(from_num)
                    return "ok", 200
                reply = get_bot_reply(text)
                send_whatsapp_message(from_num, reply)
                # NEW: If user taps 1,2,3,5 - send pictures after text
                clean = text.lower().strip()
                if clean in ["1", "2", "3", "5"]:
                    send_package_carousel(from_num, clean)
    except Exception as e:
        print(f"WA Error: {e}")
    return "ok", 200

# ================= RUN =================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)