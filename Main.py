import sys
import os
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# -------------------- НАСТРОЙКИ --------------------
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не задан в переменных окружения!")

# Путь к данным: сначала берём из переменной окружения, иначе - папка скрипта
DATA_FOLDER = Path(os.getenv("DATA_FOLDER", "."))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# -------------------- ЗАГРУЗКА ДАННЫХ --------------------
def load_data():
    data = {}
    base = DATA_FOLDER
    if not base.exists():
        logger.error(f"Папка {DATA_FOLDER} не найдена! Убедитесь, что данные загружены на хостинг.")
        return data

    # Ищем все подпапки в DATA_FOLDER (они считаются категориями)
    for folder in base.iterdir():
        if not folder.is_dir():
            continue
        folder_name = folder.name
        logger.info(f"Чтение папки: {folder_name}")

        for file_path in folder.glob("*.txt"):
            if not file_path.is_file():
                continue

            # Определяем категорию для региона (по первой цифре имени файла)
            category = None
            if folder_name == "Регион":  # жёстко задано имя папки региона
                first_char = file_path.stem[0] if file_path.stem else ''
                if first_char in ('1', '2', '3'):
                    category = int(first_char)

            # Формируем отображаемое имя
            stem = file_path.stem
            if folder_name == "Регион" and category is not None:
                # "1 - ЧП Приморье - 1930302153" -> "ЧП Приморье"
                parts = stem.split(" - ")
                if len(parts) >= 3:
                    display_name = " - ".join(parts[1:-1])
                else:
                    display_name = stem
            else:
                # "Имя - 123456" -> "Имя"
                if " - " in stem:
                    display_name = stem.rsplit(" - ", 1)[0]
                else:
                    display_name = stem

            # Читаем файл (с учётом BOM)
            try:
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    lines = f.readlines()
            except Exception as e:
                logger.error(f"Ошибка чтения {file_path}: {e}")
                continue

            for line in lines:
                line = line.strip()
                if not line:
                    continue
                if '|' not in line:
                    continue  # пропускаем строки без разделителя
                parts = line.split('|')
                if len(parts) < 2:
                    continue
                id_str = parts[0].strip()
                count_str = parts[1].strip()
                if not id_str.isdigit() or not count_str.isdigit():
                    continue

                user_id = int(id_str)
                count = int(count_str)
                entry = {
                    'folder': folder_name,
                    'count': count,
                    'category': category,
                    'display_name': display_name,
                }
                data.setdefault(user_id, []).append(entry)

    logger.info(f"Загружено уникальных ID: {len(data)}")
    return data

USER_DATA = load_data()
if not USER_DATA:
    logger.warning("Нет данных! Проверьте структуру папок и файлов.")

# -------------------- ЛОГИКА --------------------
def get_region_result(user_id):
    entries = USER_DATA.get(user_id, [])
    region = [e for e in entries if e['folder'] == "Регион" and e['category'] is not None]
    if not region:
        return "Вряд-ли, во всяком случае в городских группах его нет", []

    total = len(region)
    categories = {e['category'] for e in region}

    if total > 3:
        phrase = "Я думаю он может быть связан с регионом"
    elif 3 in categories:
        phrase = "Я думаю он может быть связан с регионом"
    elif 1 in categories and (2 in categories or 3 in categories):
        phrase = "Я думаю он может быть связан с регионом"
    elif 1 in categories or 2 in categories:
        phrase = "Возможно он как-то связан с регионом"
    else:
        phrase = "Вряд-ли, во всяком случае в городских группах его нет"

    lines = [f"{e['display_name']} - {e['count']}" for e in region]
    return phrase, lines

def get_other_folders(user_id):
    entries = USER_DATA.get(user_id, [])
    others = [e for e in entries if e['folder'] != "Регион"]
    if not others:
        return []

    grouped = {}
    for e in others:
        grouped.setdefault(e['folder'], []).append(e)

    result = []
    for folder, items in grouped.items():
        result.append(f"{folder}-----")
        for e in items:
            result.append(f"{e['display_name']} - {e['count']}")
    return result

def save_missing(user_id, link=None):
    # Сохраняем в файл в текущей папке (на хостинге будет создан в корне проекта)
    with open("missing_links.txt", "a", encoding='utf-8') as f:
        ts = datetime.now().isoformat()
        if link:
            f.write(f"{ts} | ID: {user_id} | Ссылка: {link}\n")
        else:
            f.write(f"{ts} | ID: {user_id} | Ссылка: (ожидается)\n")

# -------------------- БОТ --------------------
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(msg: types.Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Начать")]],
        resize_keyboard=True
    )
    await msg.answer(
        "👋 Привет! Отправь мне числовой ID.",
        reply_markup=kb
    )

@dp.message(lambda m: m.text and m.text.isdigit())
async def handle_id(msg: types.Message):
    user_id = int(msg.text)
    logger.info(f"Запрос ID: {user_id}")

    if user_id not in USER_DATA:
        await msg.answer("Тут недосмотрел, отправьте ссылку на сообщество")
        save_missing(user_id)
        return

    # Ответная часть
    response = []
    phrase, region_lines = get_region_result(user_id)
    response.append(phrase)
    if region_lines:
        response.extend(region_lines)

    other = get_other_folders(user_id)
    if other:
        response.append("")  # разделитель
        response.extend(other)

    await msg.answer("\n".join(response))

@dp.message(lambda m: m.text and m.text.startswith("http"))
async def handle_link(msg: types.Message):
    save_missing("unknown", msg.text)
    await msg.answer("Ссылка сохранена, спасибо!")

@dp.message()
async def handle_other(msg: types.Message):
    await msg.answer("Пожалуйста, отправьте числовой ID или ссылку.")

# -------------------- ЗАПУСК --------------------
async def main():
    logger.info("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Остановлен пользователем")
    except Exception as e:
        logger.error(f"Ошибка: {e}", exc_info=True)
