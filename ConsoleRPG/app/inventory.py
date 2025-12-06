from typing import List, Dict
from .storage import load_json, save_json

INVENTORY_FILE = "inventory.json"


def get_all_items() -> List[Dict]:
    return load_json(INVENTORY_FILE, [])


def save_all_items(items: List[Dict]) -> None:
    save_json(INVENTORY_FILE, items)


def generate_item_id(items: List[Dict]) -> int:
    if not items:
        return 1
    return max(it["id"] for it in items) + 1


def get_items_for_character(all_items: List[Dict], character_id: int) -> List[Dict]:
    return [it for it in all_items if it["character_id"] == character_id]
