REQUIRED_KEYS = ("id", "title", "category", "amount", "completed")


def validate_records(records):
    """Проверяет весь список записей.

    Возвращает (True, None) если всё корректно, иначе (False, "причина").
    Проверяются: корень — список, каждая запись — словарь с пятью ключами,
    строгие типы полей и уникальность id.
    """
    if not isinstance(records, list):
        return False, "Корень JSON должен быть списком"

    seen_ids = set()
    for index, record in enumerate(records):
        where = f"Запись #{index + 1}"
        if not isinstance(record, dict):
            return False, f"{where}: должна быть словарь"

        for key in REQUIRED_KEYS:
            if key not in record:
                return False, f"{where}: отсутствует ключ '{key}'"

        record_id = record["id"]
        if isinstance(record_id, bool) or not isinstance(record_id, int):
            return False, f"{where}: 'id' должен быть целым числом"
        if record_id <= 0:
            return False, f"{where}: 'id' должен быть положительным"
        if record_id in seen_ids:
            return False, f"{where}: повторяющийся id {record_id}"
        seen_ids.add(record_id)

        for key in ("title", "category"):
            value = record[key]
            if not isinstance(value, str) or not value.strip():
                return False, f"{where}: '{key}' должен быть непустой строкой"

        amount = record["amount"]
        if isinstance(amount, bool) or not isinstance(amount, int):
            return False, f"{where}: 'amount' должен быть целым числом"
        if amount < 0:
            return False, f"{where}: 'amount' не может быть отрицательным"

        if not isinstance(record["completed"], bool):
            return False, f"{where}: 'completed' должен быть bool"

    return True, None


def next_id(records):
    """Возвращает max существующих id + 1, или 1 для пустого списка."""
    if not records:
        return 1
    return max(r["id"] for r in records) + 1


def add_record(records, title, category, amount):
    """Добавляет новую запись со статусом False. Изменяет records.

    title и category очищаются от краевых пробелов.
    Предполагается, что данные уже проверены в интерфейсе.
    Возвращает созданную запись.
    """
    record = {
        "id": next_id(records),
        "title": title.strip(),
        "category": category.strip(),
        "amount": amount,
        "completed": False,
    }
    records.append(record)
    return record


def find_records(records, query):
    """Ищет записи по подстроке названия без учёта регистра.

    Пустой запрос отклоняется (ValueError). Исходный список не меняется.
    Возвращает новый список найденных записей.
    """
    query = query.strip()
    if not query:
        raise ValueError("Поисковый запрос не должен быть пустым")
    q = query.lower()
    return [r for r in records if q in r["title"].lower()]


def set_completed(records, record_id, completed):
    """Устанавливает статус записи с данным id. Изменяет records.

    Возвращает True при успехе, False если запись не найдена.
    """
    for record in records:
        if record["id"] == record_id:
            record["completed"] = bool(completed)
            return True
    return False


def delete_record(records, record_id):
    """Удаляет запись по id. Изменяет records.

    Возвращает True при успехе, False если запись не найдена.
    Оставшиеся id не перенумеровываются.
    """
    for index, record in enumerate(records):
        if record["id"] == record_id:
            del records[index]
            return True
    return False


def statistics(records):
    """Считает статистику. Исходный список не меняется.

    Возвращает словарь:
      total, completed, not_completed, total_amount,
      by_category — {категория: сумма amount} по алфавиту.
    """
    total = len(records)
    completed = sum(1 for r in records if r["completed"])
    total_amount = sum(r["amount"] for r in records)

    by_category = {}
    for r in records:
        category = r["category"].strip()
        by_category[category] = by_category.get(category, 0) + r["amount"]

    by_category = dict(sorted(by_category.items()))
    return {
        "total": total,
        "completed": completed,
        "not_completed": total - completed,
        "total_amount": total_amount,
        "by_category": by_category,
    }