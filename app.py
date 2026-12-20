from dotenv import load_dotenv
load_dotenv()
import os, json, requests
from flask import Flask, request

app = Flask(__name__)
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
BOT_TOKEN = os.getenv("BOT_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "codenine123")
OWNER_NUMBER = "27691077549"

with open("Clients/Codenine_Demo.json", "r", encoding="utf-8") as f:
    CLIENT = json.load(f)

MENU = CLIENT.get("menu_full_text", "")
PACKAGES = CLIENT.get("packages", {})
DEMO_ITEMS = CLIENT.get("demo_items", {})
AMIE_ITEMS = CLIENT.get("amie_items", {})
CARTS = {}
PENDING_ORDERS = {}

def send_welcome_buttons(to):
    welcome_text = CLIENT.get("welcome_message", "Welcome to CodeNiNE!")
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "messaging_product": "whatsapp", "to": to, "type": "interactive",
        "interactive": {
            "type": "list", "body": {"text": welcome_text},
            "action": {
                "button": "Choose Option",
                "sections": [{"title": "CodeNiNE Menu", "rows": [
                    {"id": "VIEW_MENU", "title": "View Menu", "description": "See our packages"},
                    {"id": "AMIE_RELIE", "title": "Amie.Relie", "description": "Classic Boutique Paradise"},
                    {"id": "DEMO_SHOP", "title": "Demo Shop", "description": "Try our demo shop"},
                    {"id": "ABOUT", "title": "About", "description": "About CodeNiNE"}
                ]}]
            }
        }
    }
    requests.post(url, headers=headers, json=payload)

def send_menu_list(to):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {"type": "list", "body": {"text": CLIENT.get("menu_text", "CodeNiNE Menu")}, "action": {"button": "View Menu", "sections": CLIENT.get("menu_sections", [])}}}
    requests.post(url, headers=headers, json=payload)

def send_demo_shop(to):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {"type": "list", "body": {"text": CLIENT.get("demo_shop_text", "Demo Shop")}, "action": {"button": "Shop Now", "sections": CLIENT.get("demo_shop_sections", [])}}}
    requests.post(url, headers=headers, json=payload)

def send_amie_shop(to):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {"type": "list", "body": {"text": CLIENT.get("amie_shop_text", "Welcome to Amie.Relie")}, "action": {"button": "Shop Amie.Relie", "sections": CLIENT.get("amie_shop_sections", [])}}}
    requests.post(url, headers=headers, json=payload)

def send_amie_sub(to, sub_id):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {"type": "list", "body": {"text": "Amie.Relie - Choose a category:"}, "action": {"button": "Choose Category", "sections": CLIENT.get("amie_sub_sections", {}).get(sub_id, [])}}}
    requests.post(url, headers=headers, json=payload)

def send_amie_category(to, cat_id):
    items = AMIE_ITEMS.get(cat_id, [])
    if not items:
        send_whatsapp_message(to, "Coming soon in this category! Reply AMIE to go back to Amie.Relie. Reply MENU for main menu")
        return
    for item in items:
        send_whatsapp_image(to, item["image"], item["caption"])
    send_whatsapp_message(to, "To add: Reply ADD + item name. Example: ADD BLACK DRESS. To see cart: Reply CART. To checkout: Reply CHECKOUT. Reply AMIE to go back.")

def get_bot_reply(msg):
    if not msg:
        return MENU
    m = msg.lower().strip()
    if m in ["hi", "hello", "hey", "menu", "/start", "start", "sawubona", "dumela"]:
        return MENU
    if m.startswith("order"):
        return f"Order Received: {m.upper()} - Thanks! Walter will contact you now. Or chat direct: +27 69 107 7549. Type MENU for more"
    if m.startswith("add ") or m in ["cart", "checkout", "pay1", "pay2", "pay3", "pay 1", "pay 2", "pay 3"]:
        return None
    replies = CLIENT.get("replies", {})
    if m in replies:
        return replies[m]
    return f"You said: {msg} - {MENU}"

def send_whatsapp_message(to, text):
    if not WHATSAPP_TOKEN or not PHONE_NUMBER_ID:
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
    print(f"WA IMAGE -> {r.status_code}")

def send_package_carousel(to, package_key):
    if package_key in PACKAGES:
        for item in PACKAGES[package_key]:
            send_whatsapp_image(to, item["image"], item["caption"])

def send_demo_category(to, cat_id):
    if cat_id in DEMO_ITEMS:
        for item in DEMO_ITEMS[cat_id]:
            send_whatsapp_image(to, item["image"], item["caption"])
        send_whatsapp_message(to, "To add: Reply ADD + item name. Example: ADD BEEF. To see cart: Reply CART. To checkout: Reply CHECKOUT. To go back: Reply DEMO")

def notify_owner(order_text):
    try:
        send_whatsapp_message(OWNER_NUMBER, order_text)
    except Exception as e:
        print(f"Notify owner error: {e}")

def send_telegram_message(chat_id, text):
    if not BOT_TOKEN:
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    r = requests.post(url, json={"chat_id": chat_id, "text": text})
    print(f"TG -> {r.status_code}")

@app.route("/")
def home():
    return "CodeNiNE Bot Live"

@app.route("/telegram", methods=["GET", "POST"])
def telegram_webhook():
    if request.method == "GET":
        return "Telegram ACTIVE", 200
    data = request.get_json()
    try:
        if data and "message" in data:
            chat_id = data["message"]["chat"]["id"]
            text = data["message"].get("text", "")
            reply = get_bot_reply(text)
            if reply:
                send_telegram_message(chat_id, reply)
    except Exception as e:
        print(f"TG Error: {e}")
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
    try:
        if data and "entry" in data:
            entry = data["entry"][0]["changes"][0]["value"]
            if "messages" in entry:
                msg_obj = entry["messages"][0]
                from_num = msg_obj["from"]
                if msg_obj.get("type") == "interactive":
                    interactive = msg_obj["interactive"]
                    btn_id = interactive["button_reply"]["id"] if "button_reply" in interactive else interactive["list_reply"]["id"]
                    if btn_id == "VIEW_MENU":
                        send_menu_list(from_num)
                    elif btn_id == "AMIE_RELIE":
                        send_amie_shop(from_num)
                    elif btn_id == "DEMO_SHOP":
                        send_demo_shop(from_num)
                    elif btn_id == "ABOUT":
                        send_whatsapp_message(from_num, CLIENT.get("about_text", "About CodeNiNE"))
                        send_welcome_buttons(from_num)
                    elif btn_id.startswith("MENU_"):
                        num = btn_id.replace("MENU_", "")
                        reply = get_bot_reply(num)
                        send_whatsapp_message(from_num, reply)
                        if num in ["1", "2", "3", "5"]:
                            send_package_carousel(from_num, num)
                    elif btn_id in ["AMIE_MENS", "AMIE_WOMENS", "AMIE_KIDS"]:
                        send_amie_sub(from_num, btn_id)
                    elif btn_id.startswith("AMIE_"):
                        send_amie_category(from_num, btn_id)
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
                if text and text.strip().lower() in ["amie", "amie.relie", "boutique"]:
                    send_amie_shop(from_num)
                    return "ok", 200
                low = text.strip().lower() if text else ""
                if low.startswith("order"):
                    reply = get_bot_reply(text)
                    send_whatsapp_message(from_num, reply)
                    notify_owner(f"NEW PACKAGE ORDER - From: +{from_num} - Order: {text.upper()}")
                    return "ok", 200
                if low.startswith("add "):
                    item = text.strip()[4:].upper()
                    CARTS.setdefault(from_num, []).append(item)
                    send_whatsapp_message(from_num, f"Added {item} to cart. Reply CART to view cart. Reply AMIE to add more from Amie.Relie. Reply DEMO to add more from Demo Shop")
                    return "ok", 200
                if low == "cart":
                    items = CARTS.get(from_num, [])
                    if not items:
                        send_whatsapp_message(from_num, "Your cart is empty. Reply AMIE to shop Amie.Relie. Reply DEMO to shop Demo Shop")
                    else:
                        send_whatsapp_message(from_num, "Your Cart: " + ", ".join(items) + " - Reply CHECKOUT to pay. Reply AMIE to add more")
                    return "ok", 200
                if low == "checkout":
                    items = CARTS.get(from_num, [])
                    if not items:
                        send_whatsapp_message(from_num, "Cart is empty. Reply AMIE to shop first.")
                        return "ok", 200
                    PENDING_ORDERS[from_num] = {"items": items, "payment": None}
                    CARTS[from_num] = []
                    send_whatsapp_message(from_num, f"Checkout - Items: {', '.join(items)} - Reply: PAY1 - Pay on Delivery, PAY2 - EFT / Bank Transfer, PAY3 - Card on Delivery")
                    return "ok", 200
                if low in ["pay1", "pay 1", "pay2", "pay 2", "pay3", "pay 3"] and from_num in PENDING_ORDERS:
                    pay_map = {"pay1": "Pay on Delivery", "pay 1": "Pay on Delivery", "pay2": "EFT / Bank Transfer", "pay 2": "EFT / Bank Transfer", "pay3": "Card on Delivery", "pay 3": "Card on Delivery"}
                    payment = pay_map[low]
                    PENDING_ORDERS[from_num]["payment"] = payment
                    send_whatsapp_message(from_num, f"Payment: {payment} - Now reply your Name + Address to confirm order.")
                    return "ok", 200
                if from_num in PENDING_ORDERS and PENDING_ORDERS[from_num].get("payment"):
                    order = PENDING_ORDERS.pop(from_num)
                    items = order["items"]
                    payment = order["payment"]
                    send_whatsapp_message(from_num, f"Order Confirmed! Thank you {text}! Your order: {', '.join(items)} Payment: {payment} Walter will contact you now. Reply AMIE to order again, or MENU for packages.")
                    notify_owner(f"NEW SHOP ORDER - From: +{from_num} - Name / Address: {text} - Items: {', '.join(items)} - Payment: {payment}")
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

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)