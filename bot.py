import asyncio
import base64
import re
from io import BytesIO

from openai import OpenAI
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# --- ТВОИ ДАННЫЕ ---
import os
TG_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
API_KEY = os.environ["GIGA_TOKEN"]

PROMPT = (
    "На фото — задания по любому предмету. Определи предмет сам. Реши их. "
    "Оформи ответ строго по блокам:\n"
    "###1\n[Ответ на первый вопрос, не больше 120 символов]\n"
    "###2\n[Ответ на второй вопрос, не больше 120 символов]\n"
    "И так далее по количеству заданий. Никаких вступлений и слов вроде «вот ответ».\n"
    "Если задача с числом — только число и единицы. Если история — суть в 120 символах.\n"
    "Если на фото чертёж — сначала выпиши данные («Дано: …»), потом краткий ответ."
)

client = OpenAI(
    api_key=API_KEY,
    base_url="https://foundation-models.api.cloud.ru/v1",
)

MODEL = "GigaChat/GigaChat-4-708B-A41"  # ровно как в примере со скриншота

pending = {}  # буфер для альбомов


def ask_model(images: list[bytes]) -> str:
    # Собираем сообщение: текст + все фото в base64
    content = [{"type": "text", "text": PROMPT}]
    for img in images:
        b64 = base64.b64encode(img).decode("utf-8")
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
        })

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": content}],
        max_tokens=2500,
        temperature=0.5,
    )
    return response.choices[0].message.content


def split_blocks(text: str) -> list[str]:
    parts = re.split(r"###\d+", text)
    blocks = [p.strip() for p in parts if p.strip()]
    return blocks or [text.strip()]


async def process(update: Update, images: list[bytes]):
    await update.message.reply_text("Решаю, секунду…")
    try:
        answer = await asyncio.to_thread(ask_model, images)
    except Exception as e:
        await update.message.reply_text(f"Ошибка: {e}")
        return
    for block in split_blocks(answer):
        await update.message.reply_text(block)
        await asyncio.sleep(4)  # пауза, чтобы браслет не склеивал уведомления


async def handle_photo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]
    tg_file = await photo.get_file()
    buf = BytesIO()
    await tg_file.download_to_memory(buf)

    gid = update.message.media_group_id
    if gid:  # альбом из двух фото
        pending.setdefault(gid, []).append(buf.getvalue())
        if len(pending[gid]) == 1:
            ctx.application.create_task(wait_album(gid, update))
    else:
        await process(update, [buf.getvalue()])


async def wait_album(gid: str, update: Update):
    await asyncio.sleep(2)
    images = pending.pop(gid, [])
    if images:
        await process(update, images)


if __name__ == "__main__":
    app = Application.builder().token(TG_TOKEN).build()
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    print("Бот запущен и ждёт фото...")
    app.run_polling()
    import asyncio
    import base64
    import re
    from io import BytesIO

    from openai import OpenAI
    from telegram import Update
    from telegram.ext import Application, MessageHandler, filters, ContextTypes

    # --- ТВОИ ДАННЫЕ ---
    TG_TOKEN = "НОВЫЙ_ТОКЕН_ОТ_BOTFATHER"
    API_KEY = "КЛЮЧ_СО_СТРАНИЦЫ_CLOUD_RU"

    PROMPT = (
        "На фото — задания по любому предмету. Определи предмет сам. Реши их. "
        "Оформи ответ строго по блокам:\n"
        "###1\n[Ответ на первый вопрос, не больше 120 символов]\n"
        "###2\n[Ответ на второй вопрос, не больше 120 символов]\n"
        "И так далее по количеству заданий. Никаких вступлений и слов вроде «вот ответ».\n"
        "Если задача с числом — только число и единицы. Если история — суть в 120 символах.\n"
        "Если на фото чертёж — сначала выпиши данные («Дано: …»), потом краткий ответ."
    )

    client = OpenAI(
        api_key=API_KEY,
        base_url="https://foundation-models.api.cloud.ru/v1",
    )

    MODEL = "GigaChat/GigaChat-4-708B-A41"  # ровно как в примере со скриншота

    pending = {}  # буфер для альбомов


    def ask_model(images: list[bytes]) -> str:
        # Собираем сообщение: текст + все фото в base64
        content = [{"type": "text", "text": PROMPT}]
        for img in images:
            b64 = base64.b64encode(img).decode("utf-8")
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
            })

        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": content}],
            max_tokens=2500,
            temperature=0.5,
        )
        return response.choices[0].message.content


    def split_blocks(text: str) -> list[str]:
        parts = re.split(r"###\d+", text)
        blocks = [p.strip() for p in parts if p.strip()]
        return blocks or [text.strip()]


    async def process(update: Update, images: list[bytes]):
        await update.message.reply_text("Решаю, секунду…")
        try:
            answer = await asyncio.to_thread(ask_model, images)
        except Exception as e:
            await update.message.reply_text(f"Ошибка: {e}")
            return
        for block in split_blocks(answer):
            await update.message.reply_text(block)
            await asyncio.sleep(4)  # пауза, чтобы браслет не склеивал уведомления


    async def handle_photo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        photo = update.message.photo[-1]
        tg_file = await photo.get_file()
        buf = BytesIO()
        await tg_file.download_to_memory(buf)

        gid = update.message.media_group_id
        if gid:  # альбом из двух фото
            pending.setdefault(gid, []).append(buf.getvalue())
            if len(pending[gid]) == 1:
                ctx.application.create_task(wait_album(gid, update))
        else:
            await process(update, [buf.getvalue()])


    async def wait_album(gid: str, update: Update):
        await asyncio.sleep(2)
        images = pending.pop(gid, [])
        if images:
            await process(update, images)


    if __name__ == "__main__":
        app = Application.builder().token(TG_TOKEN).build()
        app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
        print("Бот запущен и ждёт фото...")
        app.run_polling()
