import requests
from celery import shared_task
from google import genai
from .models import ScheduledMessage
import re

# Initialize Gemini client
client = genai.Client(api_key="AIzaSyDdxsgmp2InONx7orUeKmOid1lqP5vpUdE")

TELEGRAM_BOT_TOKEN = "8158591840:AAFKg1XkefrtcOziqm7K5nPa5b_LCyN3iY4"


@shared_task
def send_scheduled_message(message_id):
    """
    Sends one expressive, emoji-filled Telegram message for the given occasion.
    Uses Gemini AI to generate a single personalized message.
    """
    try:
        message_obj = ScheduledMessage.objects.get(id=message_id)
        recipient = message_obj.recipient_name
        occasion = (message_obj.occasion or "special day").lower()

        # 1️⃣ If a custom message is provided, use it
        if message_obj.custom_message:
            final_message = message_obj.custom_message.strip()

        else:
            # 2️⃣ Tone guidance by occasion
            tone_guide = {
                "birthday": "joyful, celebratory, and affectionate, use emojis like 🎂🎉🎈🥳💖",
                "anniversary": "romantic, emotional, and heartfelt, use emojis like 💞💍🌹💖✨",
                "friendship": "warm, cheerful, and full of appreciation, use emojis like 🤗💛😂🌟",
                "valentine": "deeply romantic and loving, use emojis like ❤️💌💐😘💖",
                "new year": "hopeful and exciting, use emojis like 🎆🎇🎊🌟✨",
                "festival": "vibrant and cultural, use emojis like 🪔🎉🌸💫🌈",
                "other": "positive, kind, and inspiring, use emojis like 🌟😊💫💛✨",
            }

            tone = tone_guide.get("other")
            for key, val in tone_guide.items():
                if key in occasion:
                    tone = val
                    break

            # 3️⃣ Strict prompt for Gemini
            prompt = (
                f"Write ONE single, long, beautiful, human-like message for {recipient} "
                f"on the occasion of their {occasion}. The message must be heartfelt, natural, "
                f"and expressive with emojis that match the tone ({tone}). "
                f"Use about 5–7 sentences with emotional flow. "
                f"DO NOT use numbered lists, bullet points, or give options. "
                f"Return only ONE complete message as plain text — nothing else, no explanations."
            )

            try:
                ai_response = client.models.generate_content(
                    model="models/gemini-2.5-flash",
                    contents=prompt,
                )

                final_message = ai_response.text.strip() if ai_response and hasattr(ai_response, "text") else None

                # 4️⃣ Clean up if Gemini still outputs multiple messages
                if not final_message:
                    raise ValueError("Empty AI response")

                # Remove "Option", "Here are", or multiple sections if present
                final_message = re.split(r'(?i)\boption\b|\bchoice\b|\bvariant\b|---', final_message)[0].strip()
                final_message = re.sub(r'^\s*[-•\d]+\.\s*', '', final_message)
                final_message = final_message.replace("**", "").strip()

            except Exception as ai_error:
                print(f"⚠️ Gemini generation failed: {ai_error}")
                final_message = get_fallback_message(occasion, recipient)

        # 5️⃣ Send Telegram message
        telegram_api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": message_obj.telegram_chat_id, "text": final_message}
        response = requests.post(telegram_api_url, data=payload)

        # 6️⃣ Update message status
        message_obj.status = (
            ScheduledMessage.StatusChoices.SENT
            if response.status_code == 200
            else ScheduledMessage.StatusChoices.FAILED
        )
        message_obj.save()

    except ScheduledMessage.DoesNotExist:
        print(f"⚠️ ScheduledMessage with ID {message_id} not found.")
    except Exception as e:
        print(f"⚠️ Error sending message {message_id}: {e}")


def get_fallback_message(occasion, recipient):
    """
    Fallback if AI fails — returns one rich, emoji-filled message.
    """
    occasion = occasion.lower()

    if "birthday" in occasion:
        return (
            f"🎉🎂 Happy Birthday, {recipient}! 🥳✨ "
            f"Wishing you a day filled with laughter, love, and unforgettable memories. "
            f"May your year ahead sparkle with success, joy, and the warmth of beautiful moments! 🎈💫💖"
        )
    elif "anniversary" in occasion:
        return (
            f"💞 Happy Anniversary, {recipient}! 🌹💍 "
            f"May your love story keep growing stronger and more beautiful with every passing year. "
            f"Here’s to a lifetime of laughter, togetherness, and cherished memories! ❤️✨"
        )
    elif "friendship" in occasion:
        return (
            f"🤗 Happy Friendship Day, {recipient}! 💛🌟 "
            f"Thank you for being such an amazing friend who brings light, laughter, and good vibes everywhere. "
            f"You're truly one of a kind — cheers to our bond! 🎉💫"
        )
    elif "valentine" in occasion:
        return (
            f"❤️ Happy Valentine’s Day, {recipient}! 💐💌 "
            f"May your day overflow with love, affection, and magical moments that make your heart smile. 💞😘✨"
        )
    elif "new year" in occasion:
        return (
            f"🎆✨ Happy New Year, {recipient}! 🎊 "
            f"May this year be filled with happiness, prosperity, and endless opportunities. 🌟💫 "
            f"Here’s to new beginnings and brighter days ahead! 🎉"
        )
    elif "festival" in occasion:
        return (
            f"🌈🪔 Wishing you a joyous festival, {recipient}! 🎉🌸 "
            f"May this celebration bring light, positivity, and love into your life. 💫✨🌟"
        )
    else:
        return (
            f"🌟 Sending warm wishes, {recipient}! 💫 "
            f"May your day be filled with smiles, inspiration, and everything that makes your heart happy. 😊✨💛"
        )
