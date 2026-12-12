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
OWNER_NUMBER = "27691077549"

# ================= LOAD CLIENTS - HQ LOADER =================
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
                    key = data.get("business_name", filename).lower()
                    clients[key] = data
                    print(f"Loaded client: {key} from {filename}")
            except Exception as e:
                print(f"Error loading {filename}: {e}")
    return clients

CLIENTS = load_clients()
CODENINE_DATA = CLIENTS.get("codenine demo", {})
TAILOR_DATA = CLIENTS.get("tailor manyama", {})

# ================= STAGE 4 - CHOOSE SHOP =================
USER_CLIENTS = {}

def get_client_data(from_num, text=""):
    t = (text or "").lower()
    if any(word in t for word in ["tailor", "manyama", "thelma", "dress", "suit", "sewing"]):
        USER_CLIENTS[from_num] = "tailor manyama"
        return TAILOR_DATA
    if any(word in t for word in ["codenine", "code nine", "website", "bot shop", "wally"]):
        USER_CLIENTS[from_num] = "codenine demo"
        return CODENINE_DATA
    if from_num in USER_CLIENTS:
        if USER_CLIENTS[from_num] == "tailor manyama":
            return TAILOR_DATA
        else:
            return CODENINE_DATA
    return CODENINE_DATA

def get_client_name(client_data):
    if client_data == TAILOR_DATA:
        return "tailor manyama"
    return "codenine demo"

print(f"HQ loaded {len(CLIENTS)} shops: {list(CLIENTS.keys())}")

# ================= PICTURES =================
DEMO_ITEMS = CODENINE_DATA.get("demo_items", {})
CARTS = {}
PENDING_ORDERS = {}
OWNER_NUMBER_CONST = OWNER_NUMBER

# ===== 3 BUTTONS =====
def send_welcome_buttons(to, client_data=None):
    if client_data is None:
        client_data = CODENINE_DATA
    welcome_text = client_data.get("welcome_message", "👋 Welcome to CodeNiNE!\nBuilt to Complete / Style\n\nWhat do you need?")
    buttons = client_data.get("buttons", [{"id": "VIEW_MENU", "title": "View Menu"}, {"id": "DEMO_SHOP", "title": "Demo Shop"}, {"id": "ABOUT", "title": "About"}])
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

MENU = CODENINE_DATA.get("menu_full_text", "👋 Welcome to CodeNiNE! Built to Complete / Style\n1 Website Packages\n2 Bot Packages\n3 E-Commerce Packages\n4 Custom Trading Bots\n5 Wally Orders WhatsApp Shop\n6 Talk to Founder Walter\n7 Full CodeNiNE Catalog\nReply with number (1-7) or type MENU")
PACKAGES = CODENINE_DATA.get("packages", {})

def get_bot_reply(msg, from_num=""):
    client_data = get_client_data(from_num, msg)
    MENU_LOCAL = client_data.get("menu_full_text", MENU)
    if not msg:
        return MENU_LOCAL
    m = msg.lower().strip()
    if m in ["hi", "hello", "hey", "menu", "/start", "start", "sawubona", "dumela"]:
        return MENU_LOCAL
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
    replies = client_data.get("replies", {})
    if m in replies:
        return replies[m]
    return f"You said: {msg}\n\n{MENU_LOCAL}"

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

def send_package_carousel(to, package_key, client_data=None):
    if client_data is None:
        client_data = CODENINE_DATA
    pkgs = client_data.get("packages", PACKAGES)
    if package_key in pkgs:
        for item in pkgs[package_key]:
            send_whatsapp_image(to, item["image"], item["caption"])

def send_demo_category(to, cat_id, client_data=None):
    if client_data is None:
        client_data = CODENINE_DATA
    demo = client_data.get("demo_items", DEMO_ITEMS)
    if cat_id in demo:
        for item in demo[cat_id]:
            send_whatsapp_image(to, item["image"], item["caption"])
    send_whatsapp_message(to, "🛒 To add: Reply ADD + item name\nExample: ADD BEEF\n\nTo see cart: Reply CART\nTo checkout: Reply CHECKOUT\nTo go back: Reply DEMO")

def notify_owner(order_text):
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
    return """<html><head><title>Privacy Policy - CodeNiNE</title></head><body style="font-family:Arial; padding:40px; max-width:800px; margin:auto;"><h1>Privacy Policy - CodeNiNE</h1><p><b>Effective Date:</b> November 1, 2026</p><p>CodeNiNE ("we", "us") respects your privacy. This policy explains how we handle data for our WhatsApp and Telegram bots.</p><h2>1. Information We Collect</h2><p>We only collect your phone number, name, and messages you send to our bot to provide services.</p><h2>2. How We Use It</h2><p>To reply to your inquiries, provide catalog information, and connect you to our founder Walter.</p><h2>3. No Sharing</h2><p>We do not sell or share your data with third parties. Data stays on our secure servers (Render).</p><h2>4. Contact</h2><p>Email: walter@codenine.dev | WhatsApp: +27 81 211 6710</p><p>© 2026 CodeNiNE - Built to Complete</p></body></html>""", 200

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
            reply = get_bot_reply(text, str(chat_id))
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
                    client_data = get_client_data(from_num, btn_id)
                    if btn_id == "VIEW_MENU":
                        send_menu_list(from_num, client_data)
                    elif btn_id == "DEMO_SHOP":
                        send_demo_shop(from_num, client_data)
                    elif btn_id == "ABOUT":
                        about = client_data.get("about_text", "✨ About CodeNiNE\nWe build websites, bots, e-commerce & trading bots.\nBuilt to Complete / Style.\n\nTap View Menu to see packages.")
                        send_whatsapp_message(from_num, about)
                        send_welcome_buttons(from_num, client_data)
                    elif btn_id.startswith("MENU_"):
                        num = btn_id.replace("MENU_", "")
                        reply = get_bot_reply(num, from_num)
                        send_whatsapp_message(from_num, reply)
                        if num in ["1", "2", "3", "5"]:
                            send_package_carousel(from_num, num, client_data)
                    elif btn_id.startswith("DEMO_"):
                        send_demo_category(from_num, btn_id, client_data)
                    return "ok", 200
                text = msg_obj.get("text", {}).get("body", "")
                if text and text.strip().lower() in ["hi", "hello", "hey", "menu"]:
                    client_data = get_client_data(from_num, text)
                    send_welcome_buttons(from_num, client_data)
                    return "ok", 200
                if text and text.strip().lower() == "demo":
                    client_data = get_client_data(from_num, text)
                    send_demo_shop(from_num, client_data)
                    return "ok", 200
                low = text.strip().lower() if text else ""
                if low.startswith("order"):
                    reply = get_bot_reply(text, from_num)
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
                if low in ["pay1", "pay 1", "pay2", "pay 2", "pay3", "pay 3"] and from_num in PENDING_ORDERS:
                    pay_map = {"pay1": "Pay on Delivery", "pay 1": "Pay on Delivery", "pay2": "EFT / Bank Transfer", "pay 2": "EFT / Bank Transfer", "pay3": "Card on Delivery", "pay 3": "Card on Delivery"}
                    payment = pay_map[low]
                    PENDING_ORDERS[from_num]["payment"] = payment
                    if payment == "EFT / Bank Transfer":
                        send_whatsapp_message(from_num, f"🏦 *EFT Payment*\n\nPayment: {payment}\n\nBank: [PUT YOUR BANK HERE]\nAccount: [PUT YOUR ACCOUNT HERE]\nRef: {from_num[-4:]}\n\nNow reply your Name + Address to confirm order.")
                    else:
                        send_whatsapp_message(from_num, f"✅ Payment: {payment}\n\nNow reply your Name + Address to confirm order.")
                    return "ok", 200
                if from_num in PENDING_ORDERS and PENDING_ORDERS[from_num].get("payment"):
                    order = PENDING_ORDERS.pop(from_num)
                    items = order["items"]
                    payment = order["payment"]
                    send_whatsapp_message(from_num, f"✅ *Order Confirmed!*\n\nThank you {text}!\n\nYour order: {', '.join(items)}\nPayment: {payment}\n\nWalter will contact you now to confirm delivery / payment.\n\nReply DEMO to order again, or MENU for packages.")
                    notify_owner(f"🔔 *NEW DEMO SHOP ORDER*\n\nFrom: +{from_num}\nName / Address: {text}\nItems: {', '.join(items)}\nPayment: {payment}\n\nCall customer to confirm + take payment.")
                    return "ok", 200
                reply = get_bot_reply(text, from_num)
                if reply:
                    send_whatsapp_message(from_num, reply)
                clean = text.lower().strip() if text else ""
                if clean in ["1", "2", "3", "5"]:
                    client_data = get_client_data(from_num, text)
                    send_package_carousel(from_num, clean, client_data)
    except Exception as e:
        print(f"WA Error: {e}")
    return "ok", 200

# ================= RUN =================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)