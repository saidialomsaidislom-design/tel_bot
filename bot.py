import telebot
from telebot import types
import requests
from flask import Flask
from threading import Thread
import time
import os

# --- 8443553722:AAENI_V2N00lkFH6lKzBaymlZc287dN5b6I
KANAL_ID = "@wayofthegamer          
# ------------------------------------

bot = telebot.TeleBot(TOKEN)
app = Flask('')

@app.route('/')
def home():
    return "Bot ishlamoqda!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()

def check_sub(user_id):
    try:
        member = bot.get_chat_member(KANAL_ID, user_id)
        # Obuna bo'lganligini tekshirish
        return member.status in ['member', 'administrator', 'creator']
    except Exception:
        return False

@bot.message_handler(commands=['start'])
def start(message):
    if check_sub(message.from_user.id):
        bot.send_message(message.chat.id, f"Salom {message.from_user.first_name}! Telefon modelini yozing (masalan: iPhone 15 Pro):")
    else:
        markup = types.InlineKeyboardMarkup()
        # Kanal havolasini to'g'irlash
        kanal_link = KANAL_ID.replace('@', '')
        btn = types.InlineKeyboardButton("📢 Kanalga a'zo bo'lish", url=f"https://t.me/{kanal_link}")
        check_btn = types.InlineKeyboardButton("✅ Obunani tekshirish", callback_data="check")
        markup.add(btn)
        markup.add(check_btn)
        bot.send_message(message.chat.id, f"Botdan foydalanish uchun {KANAL_ID} kanalimizga obuna bo'ling!", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "check")
def check_callback(call):
    if check_sub(call.from_user.id):
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.send_message(call.message.chat.id, "Rahmat! Endi telefon modelini yozishingiz mumkin:")
    else:
        bot.answer_callback_query(call.id, "Siz hali a'zo bo'lmadingiz! ❌", show_alert=True)

@bot.message_handler(func=lambda message: True)
def get_info(message):
    # Har safar xabar yozganda obunani tekshirish
    if not check_sub(message.from_user.id):
        start(message)
        return

    query = message.text
    status_msg = bot.reply_to(message, "Qidirilmoqda... 🔎")
    
    try:
        # API orqali telefon qidirish
        r = requests.get(f"https://phone-specs-api.vercel.app/search?query={query}").json()
        
        if r['status'] and r['data']['phones']:
            slug = r['data']['phones'][0]['slug']
            details = requests.get(f"https://phone-specs-api.vercel.app/{slug}").json()['data']
            
            # Ma'lumotlarni chiroyli formatlash
            info = f"📱 **Model:** {details['phone_name']}\n"
            info += f"🏢 **Brend:** {details['brand']}\n"
            info += f"📏 **Ekran:** {details['main_specs']['display_size']}\n"
            info += f"🔋 **Batareya:** {details['main_specs']['battery_capacity']}\n"
            info += f"📸 **Kamera:** {details['main_specs']['camera']}\n"
            info += f"\n📢 Kanalimiz: {KANAL_ID}"
            
            bot.send_photo(message.chat.id, details['thumbnail'], caption=info, parse_mode="Markdown")
            bot.delete_message(message.chat.id, status_msg.message_id)
        else:
            bot.edit_message_text("Afsus, bunday model topilmadi. ❌ To'g'ri yozganingizni tekshiring.", message.chat.id, status_msg.message_id)
    except Exception:
        bot.edit_message_text("Xatolik yuz berdi. ⚠️ Keyinroq urinib ko'ring.", message.chat.id, status_msg.message_id)

if __name__ == "__main__":
    keep_alive() # Render o'chib qolmasligi uchun server
    while True:
        try:
            bot.polling(none_stop=True, interval=0, timeout=20)
        except Exception:
            time.sleep(5)
