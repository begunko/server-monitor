import os
from pathlib import Path


def collect_code(output_file="all_code.txt"):
    """
    Собирает ВСЕ файлы из текущей папки и подпапок.
    Без фильтрации по расширениям.
    """

    current_dir = Path.cwd()

    # Папки, которые НЕ нужно сканировать
    exclude_dirs = {
        "venv",
        "env",
        "__pycache__",
        ".git",
        ".idea",
        "node_modules",
        "dist",
        "build",
        ".vscode",
        "egg-info",
    }

    # Файлы, которые НЕ нужно включать
    exclude_files = {
        output_file,
        "collect_code.py",
        "code_collector.py",
        ".DS_Store",
        "Thumbs.db",
    }

    print(f"🔍 Сканирую папку: {current_dir}")
    print("=" * 60)

    files_found = []

    # Сначала собираем все подходящие файлы
    for root, dirs, files in os.walk(current_dir):
        # Исключаем служебные папки
        dirs[:] = [d for d in dirs if d not in exclude_dirs]

        for file in files:
            if file in exclude_files:
                continue

            file_path = Path(root) / file
            relative_path = file_path.relative_to(current_dir)

            # Пропускаем бинарные файлы и сам скрипт
            if file_path.suffix.lower() in {
                ".pyc",
                ".pyo",
                ".so",
                ".dll",
                ".exe",
                ".bin",
            }:
                print(f"⏭ Пропущен бинарный: {relative_path}")
                continue

            files_found.append((relative_path, file_path))

    print(f"\n📁 Найдено файлов для обработки: {len(files_found)}")
    print("=" * 60)

    # Записываем всё в выходной файл
    processed = 0
    with open(output_file, "w", encoding="utf-8") as outfile:
        outfile.write("=" * 80 + "\n")
        outfile.write(f"СОБРАННЫЙ КОД ПРОЕКТА\n")
        outfile.write(f"Папка: {current_dir}\n")
        outfile.write("=" * 80 + "\n\n")

        for relative_path, file_path in sorted(files_found):
            try:
                # Пробуем читать как текст
                with open(file_path, "r", encoding="utf-8") as infile:
                    content = infile.read()

                if not content.strip():
                    print(f"⏭ Пустой файл: {relative_path}")
                    continue

                # Записываем информацию о файле
                outfile.write(f"\n{'=' * 80}\n")
                outfile.write(f"📄 ФАЙЛ: {relative_path}\n")
                outfile.write(f"📏 Размер: {len(content)} символов\n")
                outfile.write(f"{'=' * 80}\n\n")
                outfile.write(content)
                outfile.write(f"\n\n")

                processed += 1
                print(f"✅ [{processed}/{len(files_found)}] {relative_path}")

            except UnicodeDecodeError:
                print(f"⏭ Бинарный файл (пропущен): {relative_path}")
            except Exception as e:
                print(f"❌ Ошибка: {relative_path} - {e}")

    # Статистика
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file)
        print("\n" + "=" * 60)
        print(f"✅ ГОТОВО!")
        print(f"📊 Обработано файлов: {processed}")
        print(f"💾 Размер выходного файла: {file_size / 1024:.2f} КБ")
        print(f"📁 Выходной файл: {output_file}")
        print("=" * 60)
    else:
        print("\n❌ Выходной файл не создался!")


if __name__ == "__main__":
    # Собираем ВСЕ файлы
    collect_code("all_code.txt")
