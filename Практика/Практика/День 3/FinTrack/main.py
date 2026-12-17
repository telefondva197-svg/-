# main.py
from storage import MemoryStorage
from modules.validator import validate_transaction
from modules.analytics import calculate_totals, expenses_by_category
from modules.exporter import export_to_csv, export_to_json


def run():
    db = MemoryStorage()
    while True:
        print("\n=== FinTrack ===")
        print("1. Добавить операцию | 2. Список | 3. Аналитика | 4. Экспорт | 0. Выход")
        cmd = input("Выбор: ").strip()

        if cmd == "1":
            title = input("Название: ")
            amount_raw = input("Сумма: ")
            try:
                amount = float(amount_raw.replace(",", "."))
            except ValueError:
                print("Ошибка: сумма должна быть числом.")
                continue
            category = input("Категория: ")
            tx_type = input("Тип (income/expense): ").strip().lower()

            ok, msg = validate_transaction(title, amount, category, tx_type)
            if not ok:
                print(msg)
                continue
            db.add(title, amount, category, tx_type)
            print("Сохранено.")

        elif cmd == "2":
            items = db.get_all()
            if not items:
                print("Список пуст.")
            for t in items:
                print(f"[{t.id}] {t.tx_type.upper()}: {t.title} - {t.amount:.2f} ({t.category})")

        elif cmd == "3":
            items = db.get_all()
            totals = calculate_totals(items)
            print(f"\nДоход:  {totals['income']:.2f}")
            print(f"Расход: {totals['expense']:.2f}")
            print(f"Баланс: {totals['balance']:.2f}")
            by_cat = expenses_by_category(items)
            if by_cat:
                print("Расходы по категориям:")
                for cat, val in sorted(by_cat.items(), key=lambda x: -x[1]):
                    print(f"  {cat}: {val:.2f}")
            else:
                print("Расходов по категориям нет.")

        elif cmd == "4":
            items = db.get_all()
            if not items:
                print("Нет данных для экспорта.")
                continue
            fmt = input("Формат (csv/json): ").strip().lower()
            filepath = input("Имя файла: ").strip()
            if fmt == "csv":
                if not filepath.endswith(".csv"):
                    filepath += ".csv"
                export_to_csv(items, filepath)
                print(f"Экспортировано в {filepath}")
            elif fmt == "json":
                if not filepath.endswith(".json"):
                    filepath += ".json"
                export_to_json(items, filepath)
                print(f"Экспортировано в {filepath}")
            else:
                print("Ошибка: неизвестный формат. Введите csv или json.")

        elif cmd == "0":
            print("Выход.")
            break
        else:
            print("Ошибка: неизвестная команда.")


if __name__ == "__main__":
    run()