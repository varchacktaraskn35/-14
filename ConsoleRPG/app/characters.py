from typing import List, Dict
from .storage import load_json, save_json

CHARACTERS_FILE = "characters.json"


def get_all_characters() -> List[Dict]:
    return load_json(CHARACTERS_FILE, [])


def save_all_characters(characters: List[Dict]) -> None:
    save_json(CHARACTERS_FILE, characters)


def generate_character_id(characters: List[Dict]) -> int:
    if not characters:
        return 1
    return max(ch["id"] for ch in characters) + 1
