from typing import List, Dict
from .storage import load_json, save_json

GAMES_FILE = "games.json"


# ===== ЗБЕРІГАННЯ ІГОР =====

def get_all_games() -> List[Dict]:
    """Завантажити всі збережені ігри з файлу."""
    return load_json(GAMES_FILE, [])


def save_all_games(games: List[Dict]) -> None:
    """Зберегти всі ігри в файл."""
    save_json(GAMES_FILE, games)


def generate_game_id(games: List[Dict]) -> int:
    """Згенерувати новий id гри."""
    if not games:
        return 1
    return max(g["id"] for g in games) + 1


# ===== БОЙОВА МЕХАНІКА =====

def _create_player_stats(character: Dict) -> Dict:
    """
    На основі персонажа формуємо бойові характеристики гравця.
    Тут можна ускладнювати формули за бажанням.
    """
    level = int(character.get("level", 1))
    base_health = int(character.get("health", 100))

    return {
        "name": character["name"],
        "max_hp": base_health,
        "hp": base_health,
        "attack": 10 + level * 2,
        "defense": 5 + level,
    }


def _create_enemy_for_character(character: Dict) -> Dict:
    """
    Створюємо простого ворога, який масштабуються від рівня персонажа.
    У реальному проєкті тут може бути вибір типу ворога.
    """
    level = int(character.get("level", 1))
    base_health = int(character.get("health", 100))

    return {
        "name": "Ворог",
        "max_hp": int(base_health * 0.9),
        "hp": int(base_health * 0.9),
        "attack": 8 + level * 2,
        "defense": 3 + level,
    }


def _calc_damage(attacker: Dict, defender: Dict, is_defending: bool = False) -> int:
    """
    Обчислення урону за простою формулою:
    raw = attack - 0.5 * defense
    якщо захист активний — урон ділять навпіл.
    """
    raw = attacker["attack"] - 0.5 * defender["defense"]
    dmg = int(raw)
    if dmg < 1:
        dmg = 1

    if is_defending:
        dmg = max(1, dmg // 2)

    return dmg


def run_battle(character: Dict) -> Dict:
    """
    Основний покроковий цикл бою.
    Повертає результат гри як словник:
    {
        "character_id": ...,
        "character_name": ...,
        "score": ...,
        "steps": ...,
        "is_finished": True,
        "winner": "player" / "enemy" / "abort",
        "log": [...],
        "player_final_hp": ...,
        "enemy_final_hp": ...
    }
    """
    player = _create_player_stats(character)
    enemy = _create_enemy_for_character(character)

    steps = 0
    score = 0
    logs: List[str] = []
    player_potions = 2
    player_defending = False

    logs.append(
        f"Бій розпочато: {player['name']} (HP {player['hp']}/{player['max_hp']}) "
        f"проти {enemy['name']} (HP {enemy['hp']}/{enemy['max_hp']})."
    )

    while True:
        print("\n=== Стан бою ===")
        print(f"{player['name']}: {player['hp']}/{player['max_hp']} HP")
        print(f"{enemy['name']}: {enemy['hp']}/{enemy['max_hp']} HP")
        print(f"Зілля лікування: {player_potions}")
        print("\nВаш хід:")
        print("1. Атакувати")
        print("2. Захиститись (зменшити вхідний урон)")
        print("3. Використати зілля (+30 HP)")
        print("0. Завершити бій (здатися)")
        choice = input("Ваш вибір: ").strip()

        # ----- хід гравця -----
        if choice == "1":
            dmg = _calc_damage(player, enemy, is_defending=False)
            enemy["hp"] = max(0, enemy["hp"] - dmg)
            steps += 1
            logs.append(
                f"Крок {steps}: {player['name']} атакує {enemy['name']} на {dmg} урону. "
                f"HP ворога: {enemy['hp']}/{enemy['max_hp']}."
            )
            print(f"Ви атакуєте ворога на {dmg} урону!")
            player_defending = False

        elif choice == "2":
            steps += 1
            player_defending = True
            logs.append(
                f"Крок {steps}: {player['name']} переходить у захист. "
                f"Наступна атака по ньому буде послаблена."
            )
            print("Ви займаєте оборонну позицію. Наступна атака по вам буде слабшою.")

        elif choice == "3":
            steps += 1
            if player_potions > 0:
                heal = 30
                old_hp = player["hp"]
                player["hp"] = min(player["max_hp"], player["hp"] + heal)
                player_potions -= 1
                logs.append(
                    f"Крок {steps}: {player['name']} використовує зілля (+{heal} HP). "
                    f"HP: {old_hp} → {player['hp']}/{player['max_hp']}. "
                    f"Залишилось зіль: {player_potions}."
                )
                print(f"Ви відновили {player['hp'] - old_hp} HP.")
            else:
                logs.append(
                    f"Крок {steps}: {player['name']} намагається використати зілля, "
                    "але зіль більше немає."
                )
                print("Зіль більше немає!")
            player_defending = False

        elif choice == "0":
            steps += 1
            logs.append(
                f"Крок {steps}: {player['name']} здається. Бій завершено достроково."
            )
            print("Ви здалися. Бій завершено.")
            winner = "abort"
            break

        else:
            print("Невірний вибір, спробуйте ще раз.")
            continue

        # Перевірка: ворог помер?
        if enemy["hp"] <= 0:
            logs.append(
                f"{enemy['name']} переможено! {player['name']} виграє бій."
            )
            print(f"Ворог переможений! {player['name']} виграє бій.")
            winner = "player"
            # Проста система очок: чим більше HP залишилося, тим краще
            score = player["hp"] + steps * 5
            break

        # ----- хід ворога -----
        # Проста логіка: ворог завжди атакує
        enemy_dmg = _calc_damage(enemy, player, is_defending=player_defending)
        old_hp = player["hp"]
        player["hp"] = max(0, player["hp"] - enemy_dmg)
        steps += 1
        logs.append(
            f"Крок {steps}: {enemy['name']} атакує {player['name']} на {enemy_dmg} урону. "
            f"HP гравця: {old_hp} → {player['hp']}/{player['max_hp']}."
        )
        print(f"Ворог атакує вас на {enemy_dmg} урону.")
        player_defending = False

        # Перевірка: гравець помер?
        if player["hp"] <= 0:
            logs.append(
                f"{player['name']} впав у бою. Переміг {enemy['name']}."
            )
            print(f"{player['name']} загинув у бою. Ви програли.")
            winner = "enemy"
            score = steps  # умовно: чим довше тримався, тим більше очок
            break

    # Формуємо результат гри
    result = {
        "character_id": character["id"],
        "character_name": character["name"],
        "score": score,
        "steps": steps,
        "is_finished": True,
        "winner": winner,
        "log": logs,
        "player_final_hp": player["hp"],
        "enemy_final_hp": enemy["hp"],
    }

    # Показати історію кроків гравцю в кінці бою
    print("\n=== Історія бою ===")
    for line in logs:
        print(line)

    print(f"\nПідсумок: переможець = {winner}, очки = {score}, кроків = {steps}.")
    return result
