"""Консольный интерфейс системы учета снаряжения."""

from services import (
    create_loan,
    cancel_loan,
    find_equipment,
    sort_equipment,
    filter_by_weight,
    add_equipment,
    add_tourist,
)
from rules import check_weight_limit
from storage import load_all, save_objects


def show_items(items: list) -> None:
    """Показать снаряжение и сохранить сценарии проверок ПР1."""
    for item in items:
        print(
            item.id,
            item.name,
            item.inventory_code,
            item.price_label(),
            item.status_label(),
        )


def main() -> None:
    """Обработать меню и ошибки ввода без потери исходных JSON-файлов."""
    try:
        items, people, loans = load_all()
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Ошибка хранилища: {error}. Исходные файлы не изменены.")
        return
    while True:
        print(
            "1 Снаряжение 2 Туристы 3 Выдачи 4 Поиск 5 Выдать "
            "6 Отменить 7 Добавить снаряжение 8 Добавить туриста "
            "9 Отбор по массе 10 Завершить 0 Выход"
        )
        try:
            command = input("> ").strip()
            if command == "0":
                break
            if command == "1":
                show_items(sort_equipment(items))
            elif command == "2":
                for person in people:
                    print(person)
            elif command == "3":
                for loan in loans:
                    print(loan)
            elif command == "4":
                show_items(find_equipment(items, input("Поиск: ")))
            elif command == "5":
                loan = create_loan(
                    items,
                    people,
                    loans,
                    int(input("ID снаряжения: ")),
                    int(input("ID туриста: ")),
                    input("Дата ГГГГ-ММ-ДД: "),
                )
                save_objects("loans", loans)
                print(loan)
            elif command == "6":
                cancel_loan(loans, int(input("ID выдачи: ")))
                save_objects("loans", loans)
            elif command == "7":
                item = add_equipment(
                    items,
                    input("Название: "),
                    input("Инвентарный номер: "),
                    int(input("Масса, г: ")),
                    int(input("Цена за день, руб.: ")),
                )
                save_objects("equipment", items)
                print(item)
            elif command == "8":
                person = add_tourist(people, input("ФИО: "), input("Email: "))
                save_objects("tourists", people)
                print(person)
            elif command == "9":
                grams = int(input("Предельная масса, г: "))
                if not check_weight_limit(1, grams):
                    raise ValueError("Предел должен быть положительным")
                show_items(filter_by_weight(items, grams))
            elif command == "10":
                loan_id = int(input("ID выдачи: "))
                loan = next((x for x in loans if x.id == loan_id), None)
                if loan is None:
                    raise ValueError("Выдача не найдена")
                loan.complete()
                save_objects("loans", loans)
            else:
                print("Выберите пункт меню")
        except (ValueError, OSError) as error:
            print(f"Ошибка: {error}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nРабота завершена")
