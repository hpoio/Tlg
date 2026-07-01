"""
Telegram Userbot - يقرأ قنواتك ويرسل الرسائل لـ n8n
يعمل على Railway / Render مجاناً
"""

import asyncio
import os
import aiohttp
from telethon import TelegramClient, events
from telethon.sessions import StringSession
# ============================================
# إعدادات - ضعها في Railway Environment Variables
# ============================================
API_ID = int(os.environ.get("API_ID", "34100874"))
API_HASH = os.environ.get("API_HASH", "d25d1fb2c21ca57a6a62a33248d2f5f9")
PHONE = os.environ.get("PHONE", "+213657744371")  # رقم هاتفك
N8N_WEBHOOK_URL = os.environ.get("N8N_WEBHOOK_URL", "")  # webhook URL من n8n
SESSION_STRING = os.environ.get("SESSION_STRING", "")  # سيتم توليده أول مرة

# ============================================
# كلمات البحث عن الصفقات
# ============================================
DEAL_KEYWORDS = [
    "buy", "sell", "long", "short",
    "شراء", "بيع", "صفقة", "توصية",
    "دخول", "هدف", "وقف", "entry",
    "target", "stop", "signal", "pump",
    "BTC", "ETH", "XAU", "USDT",
    "forex", "gold", "crypto"
]


def contains_deal(text: str) -> bool:
    """تحقق إذا الرسالة تحتوي كلمة صفقة"""
    if not text:
        return False
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in DEAL_KEYWORDS)


async def send_to_n8n(data: dict):
    """أرسل الرسالة لـ n8n webhook"""
    if not N8N_WEBHOOK_URL:
        print("⚠️ N8N_WEBHOOK_URL غير محدد")
        return
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(N8N_WEBHOOK_URL, json=data) as resp:
                if resp.status == 200:
                    print(f"✅ أُرسل لـ n8n: {data.get('channel', '')}")
                else:
                    print(f"❌ خطأ n8n: {resp.status}")
    except Exception as e:
        print(f"❌ خطأ الاتصال: {e}")


async def main():
    print("🚀 بدء تشغيل Telegram Userbot...")

    # استخدم Session String إذا موجود (للـ Railway)
    if SESSION_STRING:
        client = TelegramClient(
            StringSession(SESSION_STRING), API_ID, API_HASH
        )
    else:
        client = TelegramClient("userbot_session", API_ID, API_HASH)

    await client.start(phone=PHONE)
    print("✅ متصل بتلغرام بنجاح!")

    # اطبع قائمة القنوات المشترك فيها
    print("\n📋 قنواتك:")
    async for dialog in client.iter_dialogs():
        if dialog.is_channel:
            print(f"  - {dialog.name} (ID: {dialog.id})")

    @client.on(events.NewMessage(incoming=True))
    async def handler(event):
        """استقبال كل رسالة جديدة"""
        try:
            # جلب معلومات المصدر
            chat = await event.get_chat()
            chat_name = getattr(chat, 'title', getattr(chat, 'username', 'Unknown'))
            message_text = event.message.text or ""

            # فلتر - فقط القنوات والمجموعات
            if not event.is_channel and not event.is_group:
                return

            # فلتر - فقط الرسائل التي تحتوي كلمات صفقات
            if not contains_deal(message_text):
                return

            print(f"\n📨 صفقة محتملة من: {chat_name}")
            print(f"   {message_text[:100]}...")

            # أرسل لـ n8n
            await send_to_n8n({
                "channel": chat_name,
                "channel_id": str(event.chat_id),
                "message": message_text,
                "message_id": event.message.id,
                "date": str(event.message.date),
                "sender_id": str(event.sender_id) if event.sender_id else None
            })

        except Exception as e:
            print(f"❌ خطأ في المعالجة: {e}")

    print("\n👂 يستمع للرسائل الجديدة...")
    print("اضغط Ctrl+C للإيقاف\n")
    await client.run_until_disconnected()


# تشغيل أول مرة لتوليد Session String
async def generate_session():
    """شغّل هذا مرة واحدة لتوليد SESSION_STRING"""
    from telethon.sessions import StringSession
    client = TelegramClient(StringSession(), API_ID, API_HASH)
    await client.start(phone=PHONE)
    session_string = client.session.save()
    print("\n" + "="*60)
    print("SESSION_STRING الخاص بك:")
    print(session_string)
    print("="*60)
    print("انسخ هذا وضعه في Railway كـ Environment Variable")
    await client.disconnect()


if __name__ == "__main__":
    # غيّر إلى generate_session() أول مرة
    asyncio.run(main())
