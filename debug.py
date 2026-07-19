import sys
import os
from pathlib import Path

print("=== ДИАГНОСТИКА БОТА ===")
print(f"Текущая папка: {os.getcwd()}")
print(f"Python версия: {sys.version}")

# Проверяем путь к данным
DATA_FOLDER = r"C:\Users\raspb\OneDrive\Рабочий стол\IsThis25"
base = Path(DATA_FOLDER)
print(f"Путь к данным: {base}")
print(f"Существует? {base.exists()}")

if not base.exists():
    print("❌ ОШИБКА: Папка не найдена!")
    input("Нажмите Enter для выхода...")
    sys.exit(1)

# Проверяем содержимое
print("\nСодержимое папки:")
for item in base.iterdir():
    if item.is_dir():
        print(f"  📁 {item.name}")
        txt = list(item.glob("*.txt"))
        print(f"     .txt файлов: {len(txt)}")
        if txt:
            print(f"     Пример: {txt[0].name}")
            # Попробуем прочитать первую строку
            try:
                with open(txt[0], 'r', encoding='utf-8') as f:
                    first = f.readline().strip()
                    print(f"     Первая строка: {first[:80]}")
            except Exception as e:
                print(f"     Ошибка чтения: {e}")
    else:
        print(f"  📄 {item.name}")

# Проверяем наличие aiogram
try:
    import aiogram
    print(f"\n✅ aiogram установлен, версия: {aiogram.__version__}")
except ImportError:
    print("\n❌ aiogram НЕ УСТАНОВЛЕН! Установите: pip install aiogram")
    input("Нажмите Enter для выхода...")
    sys.exit(1)

print("\n✅ Диагностика завершена успешно.")
input("Нажмите Enter для выхода...")