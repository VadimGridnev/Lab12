import json
import os

from logic import validate_records


def load_records(path):
    """Загружает и проверяет список записей из JSON-файла.

    Возвращает (records, None) при успехе.
    Возвращает (None, "причина") при ошибке чтения, кодировки или структуры.
    Если файла нет — возвращает ([], "файл не найден").
    """
    if not os.path.exists(path):
        return [], "файл не найден"

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except UnicodeDecodeError:
        return None, "файл не в кодировке UTF-8"
    except json.JSONDecodeError as exc:
        return None, f"повреждённый JSON: {exc}"
    except OSError as exc:
        return None, f"ошибка чтения файла: {exc}"

    ok, error = validate_records(data)
    if not ok:
        return None, error
    return data, None


def save_records(path, records):
    """Сохраняет список записей в JSON (UTF-8).

    Возвращает (True, None) при успехе, иначе (False, "причина").
    """
    ok, error = validate_records(records)
    if not ok:
        return False, f"некорректные данные: {error}"

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    except OSError as exc:
        return False, f"ошибка записи файла: {exc}"
    return True, None