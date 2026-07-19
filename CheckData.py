import os
from pathlib import Path

DATA_FOLDER = r"C:\Users\raspb\OneDrive\Рабочий стол\IsThis25"
REGION_FOLDER = "Регион"

base = Path(DATA_FOLDER)
print(f"Проверяем путь: {base}")
print(f"Существует? {base.exists()}")

if base.exists():
    for folder in base.iterdir():
        if folder.is_dir():
            print(f"  Папка: {folder.name}")
            txt_files = list(folder.glob("*.txt"))
            print(f"    .txt файлов: {len(txt_files)}")
            if txt_files:
                print(f"    Пример файла: {txt_files[0].name}")
                # Попробуем прочитать первые строки
                try:
                    with open(txt_files[0], 'r', encoding='utf-8') as f:
                        lines = f.readlines()[:3]
                        print(f"    Первые строки: {lines}")
                except Exception as e:
                    print(f"    Ошибка чтения: {e}")
else:
    print("❌ Папка не найдена! Проверьте путь.")
