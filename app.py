from flask import Flask, request
import requests, csv, os

app = Flask(__name__)

# یہ دونوں چیزیں Meta Developer سے ملیں گی
TOKEN = "APKA_WHATSAPP_TOKEN"
PHONE_ID = "APKI_PHONE_NUMBER_ID"
VERIFY_TOKEN = "thal123"

users = {}  # کسٹمر کی حالت یاد رکھنے کے لیے

def send(to, text):
    requests.post(
        f"https://graph.facebook.com/v20.0/{PHONE_ID}/messages",
        headers={"Authorization": f"Bearer {TOKEN}"},
        json={"messaging_product": "whatsapp", "to": to,
              "type": "text", "text": {"body": text}}
    )

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        if request.args.get("hub.verify_token") == VERIFY_TOKEN:
            return request.args.get("hub.challenge")
        return "Error", 403

    data = request.get_json()
    try:
        msg = data["entry"][0]["changes"][0]["value"]["messages"][0]
        phone = msg["from"]
        text = msg["text"]["body"].strip()
    except:
        return "ok"

    state = users.get(phone, {"step": "menu"})

    if state["step"] == "menu":
        if text == "1":
            send(phone, "تھل ملٹی گرین آٹا:\n5 کلو، 10 کلو اور 20 کلو دستیاب ہے۔\nبکنگ کے لیے 2 لکھیں۔")
        elif text == "2":
            users[phone] = {"step": "name"}
            send(phone, "براہ کرم اپنا نام لکھیں:")
        elif text == "3":
            send(phone, "ڈیلیوری کیش آن ڈیلیوری پر دستیاب ہے۔\nبکنگ کے لیے 2 لکھیں۔")
        else:
            send(phone, "السلام علیکم! تھل ملٹی گرین آٹا میں خوش آمدید۔\n1. قیمت\n2. آرڈر بک کریں\n3. ڈیلیوری کی معلومات")

    elif state["step"] == "name":
        state.update(step="city", name=text)
        send(phone, "آپ کا شہر کون سا ہے؟")

    elif state["step"] == "city":
        state.update(step="address", city=text)
        send(phone, "اپنا مکمل پتہ لکھیں:")

    elif state["step"] == "address":
        state.update(step="qty", address=text)
        send(phone, "کتنے کلو آٹا چاہیے؟ 5 / 10 / 20")

    elif state["step"] == "qty":
        state["qty"] = text
        with open("bookings.csv", "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([phone, state["name"], state["city"], state["address"], text])
        send(phone, f"شکریہ {state['name']}! آپ کا {text} کلو آٹے کا آرڈر بک ہو گیا ہے۔\nہم جلد کال کر کے تصدیق کریں گے۔")
        users[phone] = {"step": "menu"}

    return "ok"

if __name__ == "__main__":
    app.run(port=5000)
