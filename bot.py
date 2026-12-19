import asyncio
import base64
import os
import re
from io import BytesIO

from openai import OpenAI
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# --- ТВОИ ДАННЫЕ (берутся из переменных окружения) ---
TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ["TG_TOKEN"]
API_KEY = os.environ.get("GIGA_KEY") or os.environ["GIGA_TOKEN"]

PROMPT = (
    "На фото — задания. Молча определи предмет и реши их.\n"
    "Пиши ТОЛЬКО суть, без названий предметов, без «дано», без вступлений.\n"
    "ФОРМАТ ОТВЕТА:\n"
    "- Каждый ответ начинай с номера вопроса, точки и пробела: «1. », «2. », «3. » и т. д.\n"
    "  Нумерация сквозная по всем вопросам на фото, начиная с 1.\n"
    "- Тест с вариантами: номер вопроса, точка, пробел, буква варианта со скобкой "
    "(как она написана в задании), затем текст варианта.\n"
    "  Пример: 1. б) Геродота\n"
    "- Обычное задание: номер вопроса, точка, пробел, краткий ответ.\n"
    "  Пример: 2. x = 12 см\n"
    "- Каждый пункт — 1–2 короткие строки, максимум 120 символов.\n"
    "- Больше информации — делай больше пунктов, а не один длинный.\n"
    "- После каждого пункта ставь на отдельной строке разделитель --- (кроме последнего).\n"
    "- Никаких вводных слов («итак», «таким образом», «рассмотрим»), только факты.\n"
)

client = OpenAI(
    api_key=API_KEY,
    base_url="https://foundation-models.api.cloud.ru/v1",
)

MODEL = "GigaChat/GigaChat-4-708B-A41"

pending = {}  # буфер для альбомов


def ask_model(images: list[bytes]) -> str:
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
        temperature=0.5,
    )
    return response.choices[0].message.content


def split_blocks(text: str) -> list[str]:
    # Сначала режем по разделителю ---
    parts = [p.strip() for p in re.split(r"\n\s*-{3,}\s*\n", text.strip()) if p.strip()]
    if len(parts) > 1:
        return parts
    # Если разделителя нет — режем по началу нового пункта «N.» или «N)»
    parts = [p.strip() for p in re.split(r"\n(?=\d+[.)])", text.strip()) if p.strip()]
    return parts or [text.strip()]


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
    if gid:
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
