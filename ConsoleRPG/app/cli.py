from .api_import import import_characters_from_api
from .storage import ensure_data_dir
from .characters import (
    get_all_characters,
    save_all_characters,
    generate_character_id,
)
from .game import (
    get_all_games,
    save_all_games,
    generate_game_id,
    run_battle,
)

from .inventory import (
    get_all_items,
    save_all_items,
    generate_item_id,
    get_items_for_character,
)


# ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ ПЕРСОНАЖЕЙ =====

def print_characters_list():
    characters = get_all_characters()
    if not characters:
        print("Персонажів поки немає.")
        return
    print("=== Список персонажів ===")
    for ch in characters:
        print(f"{ch['id']}: {ch['name']} ({ch['class_name']}), lvl {ch['level']}")


def choose_character():
    characters = get_all_characters()
    if not characters:
        print("Спочатку створіть хоча б одного персонажа.")
        return None
    print_characters_list()
    try:
        char_id = int(input("Оберіть id персонажа: ").strip())
    except ValueError:
        print("Невірний id.")
        return None

    for ch in characters:
        if ch["id"] == char_id:
            return ch
    print("Персонажа з таким id не знайдено.")
    return None


def create_character_dialog():
    print("=== Створення нового персонажа ===")
    name = input("Введіть ім’я: ").strip()
    class_name = input("Введіть клас: ").strip()
    try:
        level = int(input("Початковий рівень (наприклад 1): ").strip() or "1")
    except ValueError:
        level = 1
    try:
        health = int(input("Кількість здоров’я (наприклад 100): ").strip() or "100")
    except ValueError:
        health = 100
    description = input("Короткий опис: ").strip()
    sprite_path = input("Посилання на графіку (URL або шлях): ").strip()

    characters = get_all_characters()
    new_id = generate_character_id(characters)

    character = {
        "id": new_id,
        "name": name,
        "class_name": class_name,
        "level": level,
        "health": health,
        "description": description,
        "sprite_path": sprite_path,
    }

    characters.append(character)
    save_all_characters(characters)
    print(f"Персонажа створено з id = {new_id}")


def show_character_details():
    characters = get_all_characters()
    if not characters:
        print("Персонажів немає.")
        return
    try:
        char_id = int(input("Введіть id персонажа: ").strip())
    except ValueError:
        print("Невірний id.")
        return

    for ch in characters:
        if ch["id"] == char_id:
            print("=== Інформація про персонажа ===")
            print(f"ID: {ch['id']}")
            print(f"Ім’я: {ch['name']}")
            print(f"Клас: {ch['class_name']}")
            print(f"Рівень: {ch['level']}")
            print(f"Здоров’я: {ch['health']}")
            print(f"Опис: {ch['description']}")
            print(f"Графіка: {ch['sprite_path']}")
            return
    print("Персонажа з таким id не знайдено.")


def delete_character():
    characters = get_all_characters()
    if not characters:
        print("Персонажів немає.")
        return
    print_characters_list()
    try:
        char_id = int(input("Введіть id персонажа для видалення: ").strip())
    except ValueError:
        print("Невірний id.")
        return

    new_chars = [ch for ch in characters if ch["id"] != char_id]
    if len(new_chars) == len(characters):
        print("Персонажа з таким id не знайдено.")
        return
    save_all_characters(new_chars)
    print("Персонажа видалено.")


def characters_menu():
    while True:
        print("\n=== Каталог персонажів ===")
        print("1. Показати всіх персонажів")
        print("2. Переглянути персонажа")
        print("3. Створити нового персонажа")
        print("4. Видалити персонажа")
        print("5. Імпортувати персонажів з API")
        print("0. Назад")
        choice = input("Ваш вибір: ").strip()

        if choice == "1":
            print_characters_list()
        elif choice == "2":
            show_character_details()
        elif choice == "3":
            create_character_dialog()
        elif choice == "4":
            delete_character()
        elif choice == "5":
            import_characters_from_api()
        elif choice == "0":
            break
        else:
            print("Невірний вибір, спробуйте ще раз.")



# ===== МЕНЮ ГРИ =====

def start_game():
    """Запуск нової гри з обраним персонажем."""
    character = choose_character()
    if character is None:
        return

    # Запускаємо покроковий бій
    result = run_battle(character)

    games = get_all_games()
    new_id = generate_game_id(games)

    result_record = {
        "id": new_id,
        **result,  # розкриваємо словник result
    }

    games.append(result_record)
    save_all_games(games)

    print(f"\nРезультат гри збережено з id = {new_id}.")



def show_games_history():
    """Коротка історія всіх зіграних ігор."""
    games = get_all_games()
    if not games:
        print("Ігор ще не зіграно.")
        return
    print("\n=== Історія ігор ===")
    for g in games:
        print(
            f"{g['id']}: {g['character_name']}, "
            f"winner={g.get('winner', 'unknown')}, "
            f"score={g['score']}, steps={g['steps']}"
        )

def show_game_details():
    """Показати детальний лог кроків для обраної гри."""
    games = get_all_games()
    if not games:
        print("Ігор ще немає.")
        return

    try:
        game_id = int(input("Введіть id гри: ").strip())
    except ValueError:
        print("Невірний id.")
        return

    for g in games:
        if g["id"] == game_id:
            print(f"\n=== Деталі гри #{game_id} ===")
            print(f"Персонаж: {g['character_name']}")
            print(f"Переможець: {g.get('winner', 'unknown')}")
            print(f"Очки: {g['score']}")
            print(f"Кроки: {g['steps']}")
            print("\n--- Історія кроків ---")
            for line in g.get("log", []):
                print(line)
            return

    print("Гру з таким id не знайдено.")


def game_menu():
    while True:
        print("\n=== Текстова гра ===")
        print("1. Обрати персонажа і почати бій")
        print("2. Переглянути список ігор")
        print("3. Переглянути деталі гри (історію кроків)")
        print("0. Назад")
        choice = input("Ваш вибір: ").strip()

        if choice == "1":
            start_game()
        elif choice == "2":
            show_games_history()
        elif choice == "3":
            show_game_details()
        elif choice == "0":
            break
        else:
            print("Невірний вибір.")



# ===== МЕНЮ ІНВЕНТАРЯ =====

def show_inventory_for_character():
    character = choose_character()
    if character is None:
        return
    items = get_all_items()
    char_items = get_items_for_character(items, character["id"])
    print(f"\n=== Інвентар персонажа {character['name']} ===")
    if not char_items:
        print("Інвентар порожній.")
        return
    for it in char_items:
        print(
            f"{it['id']}: {it['name']} [{it['item_type']}, {it['rarity']}] - {it['description']}"
        )


def add_item_to_character():
    character = choose_character()
    if character is None:
        return
    print(f"\n=== Додавання предмета персонажу {character['name']} ===")
    name = input("Назва предмета: ").strip()
    item_type = input("Тип (зброя/броня/зілля/...): ").strip()
    rarity = input("Рідкість (звичайний/рідкісний/епічний/...): ").strip()
    description = input("Короткий опис: ").strip()

    items = get_all_items()
    new_id = generate_item_id(items)
    item = {
        "id": new_id,
        "character_id": character["id"],
        "name": name,
        "item_type": item_type,
        "rarity": rarity,
        "description": description,
    }
    items.append(item)
    save_all_items(items)
    print("Предмет додано до інвентаря.")


def delete_item_from_character():
    character = choose_character()
    if character is None:
        return
    items = get_all_items()
    char_items = get_items_for_character(items, character["id"])
    if not char_items:
        print("У цього персонажа немає предметів.")
        return
    print(f"\n=== Інвентар персонажа {character['name']} ===")
    for it in char_items:
        print(
            f"{it['id']}: {it['name']} [{it['item_type']}, {it['rarity']}]"
        )
    try:
        item_id = int(input("Введіть id предмета для видалення: ").strip())
    except ValueError:
        print("Невірний id.")
        return

    new_items = [it for it in items if it["id"] != item_id]
    if len(new_items) == len(items):
        print("Предмета з таким id не знайдено.")
        return
    save_all_items(new_items)
    print("Предмет видалено.")


def inventory_menu():
    while True:
        print("\n=== Інвентар ===")
        print("1. Показати інвентар персонажа")
        print("2. Додати предмет персонажу")
        print("3. Видалити предмет з інвентаря")
        print("0. Назад")
        choice = input("Ваш вибір: ").strip()

        if choice == "1":
            show_inventory_for_character()
        elif choice == "2":
            add_item_to_character()
        elif choice == "3":
            delete_item_from_character()
        elif choice == "0":
            break
        else:
            print("Невірний вибір.")


# ===== ГОЛОВНЕ МЕНЮ =====

def main_menu():
    ensure_data_dir()
    while True:
        print("\n=== ConsoleRPG ===")
        print("1. Каталог персонажів")
        print("2. Текстова гра")
        print("3. Інвентар")
        print("0. Вихід")
        choice = input("Ваш вибір: ").strip()

        if choice == "1":
            characters_menu()
        elif choice == "2":
            game_menu()
        elif choice == "3":
            inventory_menu()
        elif choice == "0":
            print("До побачення!")
            break
        else:
            print("Невірний вибір, спробуйте ще раз.")
