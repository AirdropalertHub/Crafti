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

# ============================================================
# DIRECT TOKEN - No env needed
# ============================================================
BOT_TOKEN = "8720266307:AAE19tBWnvK-4BHhGglxhKw1s0yEeKI3b4A"
POLLINATIONS_API_KEY = "sk_0D92WTRjPnbcE5ocsZ1HQqAjatP2eHFM"
CHANNEL_NAME = "SHIZU CRYPTO FAM"

if not BOT_TOKEN or len(BOT_TOKEN) < 20:
    raise RuntimeError("❌ BOT_TOKEN is empty or invalid!")
if not POLLINATIONS_API_KEY or len(POLLINATIONS_API_KEY) < 10:
    raise RuntimeError("❌ POLLINATIONS_API_KEY is empty or invalid!")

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


def add_channel_name(image_bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize((1280, 720))
    draw = ImageDraw.Draw(image)

    # YouTube style Dark Red Box (Thoda bada kiya hai)
    draw.rounded_rectangle((35, 570, 1245, 690), radius=25, fill=(90, 0, 0))

    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]

    # Start with BIG font size (80 instead of 48)
    font_size = 80 
    font = None
    for path in font_paths:
        try:
            font = ImageFont.truetype(path, font_size)
            break
        except OSError:
            continue

    if font is None:
        font = ImageFont.load_default()

    name = CHANNEL_NAME.upper()

    # Auto-shrink if name is too long for the box
    try:
        while draw.textbbox((0, 0), name, font=font)[2] > 1150:
            font_size -= 2
            font = ImageFont.truetype(font.path, font_size)
    except Exception:
        pass

    bbox = draw.textbbox((0, 0), name, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Center text
    x = (1280 - text_width) // 2
    y = 570 + (120 - text_height) // 2 - 10  # Auto center vertically

    # 1. Black Shadow (For 3D effect)
    draw.text((x + 4, y + 4), name, font=font, fill=(0, 0, 0))
    draw.text((x + 6, y + 6), name, font=font, fill=(0, 0, 0))

    # 2. Main Golden Text
    draw.text(
        (x, y),
        name,
        font=font,
        fill=(255, 215, 0),      # Golden Yellow
        stroke_width=3,          # Thick border
        stroke_fill=(0, 0, 0)    # Black border
    )

    output = io.BytesIO()
    image.save(output, format="JPEG", quality=95)
    return output.getvalue()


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
    headers = {"Authorization": f"Bearer {POLLINATIONS_API_KEY}"}
    params = {"model": MODEL, "width": 1280, "height": 720, "seed": seed}

    timeout = aiohttp.ClientTimeout(total=180)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url, headers=headers, params=params) as response:
            if response.status != 200:
                error = await response.text()
                raise Exception(f"Pollinations error {response.status}: {error[:500]}")
            image_bytes = await response.read()

    return add_channel_name(image_bytes)


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        f"🎴 {CHANNEL_NAME} — Red Packet Thumbnail Generator\n\n"
        "Use /cp to generate a new thumbnail."
    )


@dp.message(Command("cp"))
async def create_thumbnail(message: Message):
    status = await message.answer("🎨 Generating your new Red Packet thumbnail...")
    try:
        image_bytes = await generate_thumbnail()
        photo = BufferedInputFile(image_bytes, filename="red_packet_thumbnail.jpg")
        await message.answer_photo(
            photo=photo,
            caption=f"🎴 RED PACKET THUMBNAIL\n✨ {CHANNEL_NAME}"
        )
        await status.delete()
    except Exception as error:
        await status.edit_text(f"❌ Thumbnail generation failed:\n{str(error)[:1000]}")


async def main():
    print(f"🚀 Bot started for: {CHANNEL_NAME}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
