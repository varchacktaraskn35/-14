import requests
from typing import List, Dict

from .characters import (
    get_all_characters,
    save_all_characters,
    generate_character_id,
)


API_URL = "https://genshin.jmp.blue/characters"


def _fetch_raw_characters() -> List:
    """
    Тягнемо сирі дані з API.
    Формат API може змінюватися, тому тут максимально обережно працюємо
    з типами, щоб не падати.
    """
    try:
        resp = requests.get(API_URL, timeout=10)
        resp.raise_for_status()
    except Exception as e:
        print(f"Не вдалося отримати дані з API: {e}")
        return []

    try:
        data = resp.json()
    except ValueError:
        print("API повернуло невалідний JSON.")
        return []

    # Можливі варіанти: список, словник з полем "characters", щось інакше
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        # якщо API повертає щось типу {"characters": [...]}
        if "characters" in data and isinstance(data["characters"], list):
            return data["characters"]
        # якщо там один об'єкт
        return [data]

    print("Несподіваний формат відповіді від API.")
    return []


def _map_api_item_to_character(item: Dict, new_id: int) -> Dict:
    """
    Маппінг одного об'єкта з API у внутрішню модель Character.
    Ми не прив'язані жорстко до конкретних полів: беремо те, що є.
    """
    # Якщо раптом API повернуло не dict, просто спробуємо витягти str
    if not isinstance(item, dict):
        name = str(item)
        return {
            "id": new_id,
            "name": name,
            "class_name": "Unknown",
            "level": 1,
            "health": 100,
            "description": "",
            "sprite_path": "",
        }

    name = item.get("name") or str(item.get("id") or "Unknown")
    # Пробуємо взяти щось, що схоже на «клас/елемент/тип»
    class_name = (
        item.get("vision")
        or item.get("weapon")
        or item.get("rarity")
        or "Unknown"
    )
    description = (
        item.get("description")
        or item.get("title")
        or ""
    )
    sprite_path = (
        item.get("icon")
        or item.get("image")
        or item.get("portrait")
        or ""
    )

    return {
        "id": new_id,
        "name": name,
        "class_name": class_name,
        "level": 1,
        "health": 100,
        "description": description,
        "sprite_path": sprite_path,
    }


def import_characters_from_api(limit: int | None = 20) -> None:
    """
    Головна функція імпорту.
    1. Тягне дані з API
    2. Перетворює у наш формат Character
    3. Додає до локального каталогу персонажів та зберігає
    """
    print("Імпорт персонажів з API...")
    raw_items = _fetch_raw_characters()
    if not raw_items:
        print("Немає даних для імпорту.")
        return

    if limit is not None:
        raw_items = raw_items[:limit]

    characters = get_all_characters()
    added = 0

    for raw in raw_items:
        new_id = generate_character_id(characters)
        ch = _map_api_item_to_character(raw, new_id)
        # Проста перевірка на дублікати за ім'ям
        if any(c["name"] == ch["name"] for c in characters):
            continue
        characters.append(ch)
        added += 1

    save_all_characters(characters)
    print(f"Імпорт завершено. Додано персонажів: {added}.")
