import os
import io
import random
import asyncio
import aiohttp

from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, BufferedInputFile
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# HARDCODED (testing ke liye) — production mein hata dein!
# ============================================================
BOT_TOKEN = "8720266307:AAE19tBWnvK-4BHhGglxhKw1s0yEeKI3b4A"
POLLINATIONS_API_KEY = "sk_0D92WTRjPnbcE5ocsZ1HQqAjatP2eHFM"
CHANNEL_NAME = "SHIZU CRYPTO FAM"

# ============================================================
# VALIDATION
# ============================================================
if not BOT_TOKEN:
    raise RuntimeError("❌ BOT_TOKEN missing!")
if not POLLINATIONS_API_KEY:
    raise RuntimeError("❌ POLLINATIONS_API_KEY missing!")

# ============================================================
# BOT SETUP
# ============================================================
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

MODEL = "black-forest-labs/flux.1-schnell"

GIRLS = [
    "beautiful adult Chinese woman with long black hair",
    "beautiful adult Korean woman with elegant hairstyle",
    "beautiful adult Japanese woman with silky brown hair",
    "beautiful adult woman with long wavy hair",
    "beautiful adult Chinese woman with a stylish red dress",
    "beautiful adult East Asian woman with elegant makeup",
    "beautiful adult woman with black hair and golden accessories",
]

STYLES = [
    "luxury cinematic photography",
    "premium editorial photography",
    "ultra detailed realistic portrait",
    "high-end commercial photography",
    "cinematic beauty photography",
]


# ============================================================
# IMAGE EDITOR - Channel name add karta hai
# ============================================================
def add_channel_name(image_bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize((1280, 720))

    draw = ImageDraw.Draw(image)

    # Bottom title background (dark red rounded box)
    draw.rounded_rectangle(
        (35, 590, 1245, 690),
        radius=22,
        fill=(110, 0, 0)
    )

    # Cross-platform font loading
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux
        "C:/Windows/Fonts/arialbd.ttf",                          # Windows
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",     # macOS
    ]

    font = None
    for path in font_paths:
        try:
            font = ImageFont.truetype(path, 48)
            break
        except OSError:
            continue

    if font is None:
        font = ImageFont.load_default()

    name = CHANNEL_NAME.upper()

    # Auto-shrink if name too long
    while draw.textbbox((0, 0), name, font=font)[2] > 1150:
        try:
            font = ImageFont.truetype(font.path, max(18, font.size - 2))
        except Exception:
            break

    bbox = draw.textbbox((0, 0), name, font=font)
    text_width = bbox[2] - bbox[0]

    x = (1280 - text_width) // 2
    y = 610

    # Shadow
    draw.text(
        (x + 3, y + 3),
        name,
        font=font,
        fill=(30, 0, 0)
    )

    # Main text (gold color with white stroke)
    draw.text(
        (x, y),
        name,
        font=font,
        fill=(255, 220, 120),
        stroke_width=1,
        stroke_fill=(255, 255, 255)
    )

    output = io.BytesIO()
    image.save(output, format="JPEG", quality=95)
    return output.getvalue()


# ============================================================
# IMAGE GENERATION - Pollinations API
# ============================================================
async def generate_thumbnail():
    girl = random.choice(GIRLS)
    style = random.choice(STYLES)
    seed = random.randint(1, 999999999)

    prompt = (
        f"Create a stunning 16:9 Red Packet Chinese New Year "
        f"promotional thumbnail. Feature {girl}, "
        f"wearing an elegant luxurious red and gold outfit. "
        f"She should be positioned on the right side, "
        f"beautiful natural face, attractive expression, "
        f"professional composition. "
        f"Bright red Chinese lanterns, golden coins, "
        f"glowing red envelopes, festive gold decorations, "
        f"luxury red and gold background. "
        f"{style}. Ultra detailed, premium quality. "
        f"Leave clean space on the bottom for a title. "
        f"No text, no letters, no watermark."
    )

    url = "https://gen.pollinations.ai/image/" + quote(prompt, safe="")

    headers = {
        "Authorization": f"Bearer {POLLINATIONS_API_KEY}"
    }

    params = {
        "model": MODEL,
        "width": 1280,
        "height": 720,
        "seed": seed,
    }

    timeout = aiohttp.ClientTimeout(total=180)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url, headers=headers, params=params) as response:
            if response.status != 200:
                error = await response.text()
                raise Exception(
                    f"Pollinations error {response.status}: {error[:500]}"
                )
            image_bytes = await response.read()

    return add_channel_name(image_bytes)


# ============================================================
# HANDLERS
# ============================================================
@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        f"🎴 {CHANNEL_NAME} — Red Packet Thumbnail Generator\n\n"
        "Use /cp to generate a new thumbnail."
    )


@dp.message(Command("cp"))
async def create_thumbnail(message: Message):
    status = await message.answer(
        "🎨 Generating your new Red Packet thumbnail..."
    )

    try:
        image_bytes = await generate_thumbnail()

        photo = BufferedInputFile(
            image_bytes,
            filename="red_packet_thumbnail.jpg"
        )

        await message.answer_photo(
            photo=photo,
            caption=f"🎴 RED PACKET THUMBNAIL\n✨ {CHANNEL_NAME}"
        )

        await status.delete()

    except Exception as error:
        await status.edit_text(
            f"❌ Thumbnail generation failed:\n{str(error)[:1000]}"
        )


# ============================================================
# MAIN
# ============================================================
async def main():
    print(f"🚀 Bot started for: {CHANNEL_NAME}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
