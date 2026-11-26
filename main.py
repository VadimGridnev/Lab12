from logic import (
    add_record,
    delete_record,
    find_records,
    set_completed,
    statistics,
)
from storage import load_records, save_records

DATA_FILE = "data.json"


def input_int(prompt):
    """Повторяет ввод, пока не получено целое число >= 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Ошибка: введите целое число.")
            continue
        if value < 0:
            print("Ошибка: число не может быть отрицательным.")
            continue
        return value


def input_nonempty(prompt):
    """Повторяет ввод, пока не получена непустая строка."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Ошибка: строка не должна быть пустой.")


def show_records(records):
    if not records:
        print("Нет записей")
        return
    for r in sorted(records, key=lambda x: x["id"]):
        status = "выполнено" if r["completed"] else "не выполнено"
        print(
            f"ID {r['id']}: {r['title']} | категория: {r['category']} | "
            f"{r['amount']} ч. | {status}"
        )


def show_found(records):
    if not records:
        print("Ничего не найдено")
        return
    for r in records:
        status = "выполнено" if r["completed"] else "не выполнено"
        print(
            f"ID {r['id']}: {r['title']} | категория: {r['category']} | "
            f"{r['amount']} ч. | {status}"
        )


def show_statistics(records):
    stats = statistics(records)
    print(f"Всего записей: {stats['total']}")
    print(f"Выполнено: {stats['completed']}")
    print(f"Не выполнено: {stats['not_completed']}")
    print(f"Сумма часов: {stats['total_amount']}")
    if stats["by_category"]:
        print("По категориям:")
        for category, total in stats["by_category"].items():
            print(f"  {category}: {total}")


def handle_save(records):
    ok, error = save_records(DATA_FILE, records)
    if ok:
        print("Данные сохранены.")
        return True
    print(f"Не удалось сохранить: {error}")
    return False


def menu():
    records, error = load_records(DATA_FILE)
    if records is None:
        print(f"Не удалось загрузить данные: {error}")
        print("Запуск прекращён, файл не изменён.")
        return
    if error == "файл не найден":
        print("Файл data.json не найден, начат с пустого списка.")

    while True:
        print("\nМеню:")
        print("1. Показать записи")
        print("2. Добавить запись")
        print("3. Найти записи")
        print("4. Изменить статус")
        print("5. Удалить запись")
        print("6. Показать статистику")
        print("7. Сохранить данные")
        print("0. Выйти")

        choice = input("Выберите команду: ").strip()

        if choice == "1":
            show_records(records)
        elif choice == "2":
            title = input_nonempty("Название: ")
            category = input_nonempty("Категория: ")
            amount = input_int("Количество часов: ")
            record = add_record(records, title, category, amount)
            print(f"Добавлена запись с ID {record['id']}.")
        elif choice == "3":
            query = input("Поиск по названию: ").strip()
            try:
                found = find_records(records, query)
            except ValueError as exc:
                print(f"Ошибка: {exc}")
            else:
                show_found(found)
        elif choice == "4":
            record_id = input_int("ID записи: ")
            answer = input("Отметить как выполнено? (да/нет): ").strip().lower()
            if answer not in ("да", "нет"):
                print("Ожидался ответ 'да' или 'нет'.")
                continue
            completed = answer == "да"
            if set_completed(records, record_id, completed):
                print("Статус изменён.")
            else:
                print("Запись с таким ID не найдена.")
        elif choice == "5":
            record_id = input_int("ID записи для удаления: ")
            answer = input("Подтвердите удаление (да/нет): ").strip().lower()
            if answer != "да":
                print("Удаление отменено.")
                continue
            if delete_record(records, record_id):
                print("Запись удалена.")
            else:
                print("Запись с таким ID не найдена.")
        elif choice == "6":
            show_statistics(records)
        elif choice == "7":
            handle_save(records)
        elif choice == "0":
            while True:
                answer = input("Сохранить данные перед выходом? (да/нет): ").strip().lower()
                if answer == "да":
                    if handle_save(records):
                        return
                    break
                elif answer == "нет":
                    return
                else:
                    print("Ожидался ответ 'да' или 'нет'.")
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    menu()