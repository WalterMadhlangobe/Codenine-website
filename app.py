from dotenv import load_dotenv
load_dotenv()
import os
import json
import requests
from flask import Flask, request
app = Flask(__name__)

# ================= CONFIG =================
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
BOT_TOKEN = os.getenv("BOT_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "codenine123")
OWNER_NUMBER = "27691077549"  # <-- Walter, you get all orders here. Change if needed.
# ================= LOAD CLIENTS - HQ LOADER =================
# This loads all JSON files from Clients/ folder
# app.py will READ from them, not change them
def load_clients():
    clients = {}
    folder = "Clients"
    if not os.path.exists(folder):
        print("No Clients folder found!")
        return clients
    for filename in os.listdir(folder):
        if filename.endswith(".json"):
            path = os.path.join(folder, filename)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Use business_name as key, e.g. "codenine demo"
                    key = data.get("business_name", filename).lower()
                    clients[key] = data
                    print(f"Loaded client: {key} from {filename}")
            except Exception as e:
                print(f"Error loading {filename}: {e}")
    return clients

CLIENTS = load_clients()
# For now, CodeNiNE Demo is the default shop
CODENINE_DATA = CLIENTS.get("codenine demo", {})
TAILOR_DATA = CLIENTS.get("tailor manyama", {})
print(f"HQ loaded {len(CLIENTS)} shops: {list(CLIENTS.keys())}")

# ================= PICTURES =================
DEMO_ITEMS = {
    "DEMO_BURGERS": [
        {"image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800", "caption": "🍔 *Beef Burger - R85*\nJuicy beef, cheese, chips\n\nReply: ADD BEEF"},
        {"image": "https://images.unsplash.com/photo-1606755962773-d324e0a13086?w=800", "caption": "🍔 *Chicken Burger - R75*\nGrilled chicken, mayo\n\nReply: ADD CHICKEN"},
        {"image": "https://images.unsplash.com/photo-1550547660-d9450f859349?w=800", "caption": "🍔 *Cheese Burger - R95*\nDouble cheese, sauce\n\nReply: ADD CHEESE"},
    ],
    "DEMO_PIZZAS": [
        {"image": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=800", "caption": "🍕 *Margherita - R110*\nCheese, tomato\n\nReply: ADD MARGHERITA"},
        {"image": "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=800", "caption": "🍕 *Chicken Mayo - R130*\nChicken, mayo, cheese\n\nReply: ADD CHICKEN MAYO"},
    ],
    "DEMO_DRINKS": [
        {"image": "https://images.unsplash.com/photo-1554866585-cd94860890b7?w=800", "caption": "🥤 *Coke - R25*\nCold 330ml\n\nReply: ADD COKE"},
        {"image": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=800", "caption": "🥤 *Juice - R30*\nOrange / Apple\n\nReply: ADD JUICE"},
    ],
    "DEMO_DESSERTS": [
        {"image": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=800", "caption": "🍰 *Ice Cream - R40*\nVanilla / Chocolate\n\nReply: ADD ICE CREAM"},
        {"image": "https://images.unsplash.com/photo-1606312619070-d48b4c652a52?w=800", "caption": "🍰 *Malva Pudding - R50*\nWith custard\n\nReply: ADD MALVA"},
    ],
}
CARTS = {}
PENDING_ORDERS = {}  # from_num -> {"items": [], "payment": "?"}
OWNER_NUMBER_CONST = OWNER_NUMBER

# ===== 3 BUTTONS =====
def send_welcome_buttons(to, client_data=None):
    # If no client given, use CodeNiNE Demo
    if client_data is None:
        client_data = CODENINE_DATA
    welcome_text = client_data.get("welcome_message", "👋 Welcome to CodeNiNE!\nBuilt to Complete / Style\n\nWhat do you need?")
    buttons = client_data.get("buttons", [
        {"id": "VIEW_MENU", "title": "View Menu"},
        {"id": "DEMO_SHOP", "title": "Demo Shop"},
        {"id": "ABOUT", "title": "About"}
    ])
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {"type": "button", "body": {"text": welcome_text}, "action": {"buttons": [{"type": "reply", "reply": {"id": b["id"], "title": b["title"]}} for b in buttons]}}}
    requests.post(url, headers=headers, json=payload)

def send_menu_list(to, client_data=None):
    if client_data is None:
        client_data = CODENINE_DATA
    menu_text = client_data.get("menu_text", "📋 CodeNiNE Menu - Tap to view:")
    sections = client_data.get("menu_sections", [{"title": "Our Packages", "rows": [{"id": "MENU_1", "title": "1 Website Packages"}, {"id": "MENU_2", "title": "2 Bot Packages"}, {"id": "MENU_3", "title": "3 E-Commerce Packages"}, {"id": "MENU_4", "title": "4 Custom Trading Bots"}, {"id": "MENU_5", "title": "5 Wally Orders Shop"}, {"id": "MENU_6", "title": "6 Talk to Founder Walter"}, {"id": "MENU_7", "title": "7 Full Catalog"}]}])
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {"type": "list", "body": {"text": menu_text}, "action": {"button": "View Menu", "sections": sections}}}
    requests.post(url, headers=headers, json=payload)

def send_demo_shop(to, client_data=None):
    if client_data is None:
        client_data = CODENINE_DATA
    demo_text = client_data.get("demo_shop_text", "🛒 Welcome to Demo Shop - Wally Orders!\nTry it like a real customer.\n\nPick a category:")
    sections = client_data.get("demo_shop_sections", [{"title": "Demo Shop", "rows": [{"id": "DEMO_BURGERS", "title": "Burgers", "description": "Beef, Chicken, Cheese"}, {"id": "DEMO_PIZZAS", "title": "Pizzas", "description": "Margherita, Chicken Mayo"}, {"id": "DEMO_DRINKS", "title": "Drinks", "description": "Coke, Juice, Water"}, {"id": "DEMO_DESSERTS", "title": "Desserts", "description": "Ice Cream, Malva"}]}])
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {"type": "list", "body": {"text": demo_text}, "action": {"button": "Shop Now", "sections": sections}}}
    requests.post(url, headers=headers, json=payload)

MENU = """👋 Welcome to CodeNiNE! Built to Complete / Style
1️⃣ Website Packages
2️⃣ Bot Packages
3️⃣ E-Commerce Packages
4️⃣ Custom Trading Bots
5️⃣ Wally Orders WhatsApp Shop
6️⃣ Talk to Founder Walter
7️⃣ Full CodeNiNE Catalog
Reply with number (1-7) or type MENU"""

PACKAGES = {
    "1": [
        {"image": "https://images.unsplash.com/photo-1547658719-da2b51169166?w=800", "caption": "🌐 *Basic Website - R1,500*\n1-page website + WhatsApp button + Gallery\n\nTap to order: Reply ORDER 1A"},
        {"image": "https://images.unsplash.com/photo-1467232004584-a241de8bcf5d?w=800", "caption": "🌐 *Standard Website - R2,500* ⭐ MOST POPULAR\nE-commerce + Cart + Pay + 5 pages\n\nTap to order: Reply ORDER 1B"},
        {"image": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?w=800", "caption": "🌐 *Fleet Website - R6,500*\nFull company site + Fleet management\n\nTap to order: Reply ORDER 1C"},
    ],
    "2": [
        {"image": "https://images.unsplash.com/photo-1531746790731-6c087fecd65a?w=800", "caption": "🤖 *Auto Reply Bot - R1,500*\nAnswers customers 24/7 on WhatsApp\n\nReply ORDER 2A"},
        {"image": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800", "caption": "🤖 *AI Business Bot - R2,800* ⭐ MOST POPULAR\nSmart AI, menu, catalogue, orders\n\nReply ORDER 2B"},
        {"image": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800", "caption": "🤖 *Pro Bot - R5,000*\nTrading Bot / Advanced automation\n\nReply ORDER 2C"},
    ],
    "3": [
        {"image": "https://images.unsplash.com/photo-1472851294608-062f824d29cc?w=800", "caption": "🛒 *Basic Shop - R2,500*\nProducts + Cart + WhatsApp Order\n\nReply ORDER 3A"},
        {"image": "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800", "caption": "🛒 *Pro Shop - R4,500*\nPayment Gateway + Inventory\n\nReply ORDER 3B"},
        {"image": "https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=800", "caption": "🛒 *Fleet Shop - R6,500*\nFull management system\n\nReply ORDER 3C"},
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
    if m.startswith("order"):
        return f"✅ *Order Received: {m.upper()}*\n\nThanks! Walter will contact you now to confirm and start your project.\n\nOr chat direct: +27 69 107 7549\n\nType MENU for more"
    if m.startswith("add "):
        return None
    if m == "cart":
        return None
    if m == "checkout":
        return None
    if m in ["pay1", "pay2", "pay3", "pay 1", "pay 2", "pay 3"]:
        return None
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
    if not WHATSAPP_TOKEN or not PHONE_NUMBER_ID:
        return
    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "image", "image": {"link": image_url, "caption": caption}}
    r = requests.post(url, headers=headers, json=payload)
    print(f"WA IMAGE -> {r.status_code} {r.text[:200]}")

def send_package_carousel(to, package_key):
    if package_key in PACKAGES:
        for item in PACKAGES[package_key]:
            send_whatsapp_image(to, item["image"], item["caption"])

def send_demo_category(to, cat_id):
    if cat_id in DEMO_ITEMS:
        for item in DEMO_ITEMS[cat_id]:
            send_whatsapp_image(to, item["image"], item["caption"])
        send_whatsapp_message(to, "🛒 To add: Reply ADD + item name\nExample: ADD BEEF\n\nTo see cart: Reply CART\nTo checkout: Reply CHECKOUT\nTo go back: Reply DEMO")

def notify_owner(order_text):
    # Sends order to YOU - Walter - so you see every client request + payment
    try:
        if OWNER_NUMBER and OWNER_NUMBER != "":
            send_whatsapp_message(OWNER_NUMBER, order_text)
    except Exception as e:
        print(f"Notify owner error: {e}")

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
            if reply:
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
                        send_whatsapp_message(from_num, "✨ About CodeNiNE\nWe build websites, bots, e-commerce & trading bots.\nBuilt to Complete / Style.\n\nTap View Menu to see packages.")
                        send_welcome_buttons(from_num)
                    elif btn_id.startswith("MENU_"):
                        num = btn_id.replace("MENU_", "")
                        reply = get_bot_reply(num)
                        send_whatsapp_message(from_num, reply)
                        if num in ["1", "2", "3", "5"]:
                            send_package_carousel(from_num, num)
                    elif btn_id.startswith("DEMO_"):
                        send_demo_category(from_num, btn_id)
                    return "ok", 200
                text = msg_obj.get("text", {}).get("body", "")
                if text and text.strip().lower() in ["hi", "hello", "hey", "menu"]:
                    send_welcome_buttons(from_num)
                    return "ok", 200
                if text and text.strip().lower() == "demo":
                    send_demo_shop(from_num)
                    return "ok", 200
                low = text.strip().lower() if text else ""
                # === PACKAGE ORDER - notify YOU ===
                if low.startswith("order"):
                    reply = get_bot_reply(text)
                    send_whatsapp_message(from_num, reply)
                    notify_owner(f"🔔 *NEW PACKAGE ORDER*\n\nFrom: +{from_num}\nOrder: {text.upper()}\n\nCall them to confirm payment + start project.")
                    return "ok", 200
                if low.startswith("add "):
                    item = text.strip()[4:].upper()
                    CARTS.setdefault(from_num, []).append(item)
                    send_whatsapp_message(from_num, f"✅ Added {item} to cart 🛒\n\nReply CART to view cart\nReply DEMO to add more")
                    return "ok", 200
                if low == "cart":
                    items = CARTS.get(from_num, [])
                    if not items:
                        send_whatsapp_message(from_num, "🛒 Your cart is empty.\nReply DEMO to shop.")
                    else:
                        send_whatsapp_message(from_num, "🛒 *Your Cart:*\n" + "\n".join([f"• {i}" for i in items]) + "\n\nReply CHECKOUT to pay\nReply DEMO to add more")
                    return "ok", 200
                if low == "checkout":
                    items = CARTS.get(from_num, [])
                    if not items:
                        send_whatsapp_message(from_num, "🛒 Cart is empty. Reply DEMO to shop first.")
                        return "ok", 200
                    PENDING_ORDERS[from_num] = {"items": items, "payment": None}
                    CARTS[from_num] = []
                    send_whatsapp_message(from_num, f"💳 *Checkout*\n\nItems: {', '.join(items)}\n\nHow do you want to pay?\nReply:\nPAY1 - Pay on Delivery\nPAY2 - EFT / Bank Transfer\nPAY3 - Card on Delivery")
                    return "ok", 200
                # === PAYMENT CHOICE ===
                if low in ["pay1", "pay 1", "pay2", "pay 2", "pay3", "pay 3"] and from_num in PENDING_ORDERS:
                    pay_map = {"pay1": "Pay on Delivery", "pay 1": "Pay on Delivery", "pay2": "EFT / Bank Transfer", "pay 2": "EFT / Bank Transfer", "pay3": "Card on Delivery", "pay 3": "Card on Delivery"}
                    payment = pay_map[low]
                    PENDING_ORDERS[from_num]["payment"] = payment
                    if payment == "EFT / Bank Transfer":
                        send_whatsapp_message(from_num, f"🏦 *EFT Payment*\n\nPayment: {payment}\n\nBank: [PUT YOUR BANK HERE]\nAccount: [PUT YOUR ACCOUNT HERE]\nRef: {from_num[-4:]}\n\nNow reply your Name + Address to confirm order.")
                    else:
                        send_whatsapp_message(from_num, f"✅ Payment: {payment}\n\nNow reply your Name + Address to confirm order.")
                    return "ok", 200
                # === NAME + ADDRESS AFTER CHECKOUT + PAYMENT ===
                if from_num in PENDING_ORDERS and PENDING_ORDERS[from_num].get("payment"):
                    order = PENDING_ORDERS.pop(from_num)
                    items = order["items"]
                    payment = order["payment"]
                    send_whatsapp_message(from_num, f"✅ *Order Confirmed!*\n\nThank you {text}!\n\nYour order: {', '.join(items)}\nPayment: {payment}\n\nWalter will contact you now to confirm delivery / payment.\n\nReply DEMO to order again, or MENU for packages.")
                    notify_owner(f"🔔 *NEW DEMO SHOP ORDER*\n\nFrom: +{from_num}\nName / Address: {text}\nItems: {', '.join(items)}\nPayment: {payment}\n\nCall customer to confirm + take payment.")
                    return "ok", 200
                reply = get_bot_reply(text)
                if reply:
                    send_whatsapp_message(from_num, reply)
                clean = text.lower().strip() if text else ""
                if clean in ["1", "2", "3", "5"]:
                    send_package_carousel(from_num, clean)
    except Exception as e:
        print(f"WA Error: {e}")
    return "ok", 200

# ================= RUN =================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)