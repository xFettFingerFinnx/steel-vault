import json
import random
from datetime import date

from .config import RARITY_ORDER
from .database import SteelVaultDatabase
from .models import Crate, Vehicle
from .savegame import SaveGame, SaveManager


COUNTRY_REWARDS = {
    "Deutschland": ("+10% XP", "xp_boost"),
    "USA": ("+10% Credits", "credit_boost"),
    "Russland": ("+5% Rare Chance", "rare_boost"),
    "Israel": ("+5% Forschungspunkte", "intel_boost"),
    "Schweden": ("+10% Fahrzeugwert", "value_boost"),
    "Südkorea": ("+5% Legendary Chance", "legendary_boost"),
}

NATO_COUNTRIES = {"USA", "Deutschland", "Deutschland/Niederlande", "Vereinigtes Königreich", "Europa", "Schweden"}
SECRET_PROJECTS = {
    "YF-23 Black Widow II": {"vehicle": "YF-23 Black Widow II", "fragments": 5},
    "Object 195": {"vehicle": "Object 195", "fragments": 4},
    "XM1202 MCS": {"vehicle": "XM1202 MCS", "fragments": 4},
}
CLASS_REWARDS = {
    "Kampfpanzer": "+5% Fahrzeugwert",
    "Kampfjets": "+5% XP",
    "Bomber": "+100 Forschungspunkte",
    "Hubschrauber": "+5% Credits",
    "Kriegsschiffe": "+150 Credits",
    "U-Boote": "+150 Credits",
    "Flugabwehr": "+5% Rare Chance",
}
RARITY_SELL_VALUES = {
    "Common": 18,
    "Uncommon": 32,
    "Rare": 62,
    "Epic": 115,
    "Legendary": 210,
    "Mythic": 360,
    "Classified": 430,
    "Prototype": 520,
}
CLASS_SELL_BONUSES = {
    "Kampfpanzer": 8,
    "Schützenpanzer": 3,
    "Transportfahrzeuge": 0,
    "Artillerie": 5,
    "Flugabwehr": 8,
    "Kampfjets": 12,
    "Bomber": 18,
    "Hubschrauber": 10,
    "Kriegsschiffe": 22,
    "U-Boote": 26,
}
RARITY_COMBAT_BONUS = {
    "Common": 0,
    "Uncommon": 12,
    "Rare": 28,
    "Epic": 48,
    "Legendary": 76,
    "Mythic": 110,
    "Classified": 135,
    "Prototype": 155,
}
PROTOTYPE_CRATE_CREDIT_COST = 600
PROTOTYPE_CRATE_PF_COST = 3
WEAPON_CRATE_COST = 180
MODULES = [
    {"id": "armor_plating", "name": "Verbundpanzerung", "rarity": "Uncommon", "type": "Verteidigung", "bonus": 18},
    {"id": "targeting", "name": "Zielsystem", "rarity": "Rare", "type": "Angriff", "bonus": 28},
    {"id": "engine", "name": "Motorupgrade", "rarity": "Rare", "type": "Geschwindigkeit", "bonus": 24},
    {"id": "missile", "name": "Raketenmodul", "rarity": "Epic", "type": "Angriff", "bonus": 42},
    {"id": "repair", "name": "Reparaturmodul", "rarity": "Epic", "type": "Spezial", "bonus": 30},
    {"id": "special_part", "name": "Spezialteil", "rarity": "Legendary", "type": "Spezial", "bonus": 58},
]
MODULE_WEIGHTS = {"Uncommon": 42, "Rare": 30, "Epic": 18, "Legendary": 8, "Mythic": 2}
CAMPAIGN_BOSSES = {
    5: "Kommandopanzer Bastion",
    10: "Luftabwehrboss Iron Dome",
    15: "Flotteneinheit Leviathan",
    20: "Prototyp Black Spear",
    25: "Festungseinheit Red Citadel",
}
CAMPAIGN_ENEMY_NAMES = [
    "Grenzpatrouille",
    "Panzerzug",
    "Aufklaerungstrupp",
    "Verteidigungslinie",
    "Mobile Brigade",
    "Elite-Konvoi",
]
CAMPAIGN_ENEMY_TYPES = [
    "Kampfpanzer",
    "Schuetzenpanzer",
    "Artillerie",
    "Flugabwehr",
    "Kampfjets",
    "Kommandofahrzeug",
]
CLASS_TITLES = {
    "Kampfpanzer": "DEUTSCHER PANZERGENERAL",
    "Kampfjets": "LUFTHERRSCHAFT",
    "Bomber": "STRATEGISCHER KOMMANDANT",
    "Hubschrauber": "LUFTMOBILE EINSATZLEITUNG",
    "Kriegsschiffe": "FLOTTENKOMMANDANT",
    "U-Boote": "TIEFSEE-OPERATEUR",
    "Flugabwehr": "LUFTRAUMWAECHTER",
}

ACHIEVEMENTS = {
    "first_pull": ("Erster Zug", "Öffne deine erste Kiste", 100, 10),
    "collector_10": ("Sammler", "Sammle 10 Fahrzeuge", 300, 20),
    "tank_general": ("Panzergeneral", "Sammle 20 Panzer", 500, 40),
    "air_superiority": ("Luftüberlegenheit", "Sammle 10 Flugzeuge", 500, 40),
}


class SteelVaultGame:
    def __init__(self):
        self.db = SteelVaultDatabase()
        self.db.initialize()
        self.save_manager = SaveManager()
        self.save: SaveGame = self.save_manager.load()
        self.vehicles = {vehicle.id: vehicle for vehicle in self.db.get_vehicles()}
        self.crates = self.db.get_crates()
        self.last_achievement_unlocks: list[dict] = []
        self.last_critical: dict | None = None
        self.last_secret_fragment: dict | None = None
        self.last_secret_unlock: Vehicle | None = None
        self.daily_bonus_message = self.claim_daily_bonus()
        self.ensure_daily_missions()

    def xp_needed(self) -> int:
        return 120 + (self.save.level - 1) * 55

    def add_xp(self, amount: int) -> list[int]:
        leveled = []
        if "Deutschland" in self.save.claimed_country_rewards:
            amount = int(amount * 1.1)
        self.save.xp += amount
        while self.save.xp >= self.xp_needed():
            self.save.xp -= self.xp_needed()
            self.save.level += 1
            self.save.credits += self._credit_reward(150 + self.save.level * 20)
            self.save.premium += 5
            leveled.append(self.save.level)
        return leveled

    def _credit_reward(self, amount: int) -> int:
        if "USA" in self.save.claimed_country_rewards:
            return int(amount * 1.1)
        return amount

    def unlocked_crates(self) -> list[Crate]:
        return [crate for crate in self.crates if self.save.level >= crate.unlock_level]

    def is_crate_unlocked(self, crate: Crate) -> bool:
        return self.save.level >= crate.unlock_level

    def pull(self, crate: Crate) -> tuple[Vehicle | None, str]:
        self.last_achievement_unlocks = []
        self.last_critical = None
        self.last_secret_fragment = None
        self.last_secret_unlock = None
        if not self.is_crate_unlocked(crate):
            crate_name = crate.name.replace(" Crate", "-Kiste")
            return None, f"{crate_name} wird erst auf Level {crate.unlock_level} freigeschaltet."
        pf_cost = PROTOTYPE_CRATE_PF_COST if crate.name == "Prototype Crate" else 0
        if self.save.credits < crate.cost:
            return None, "Nicht genug Credits fuer diese Kiste."
        if pf_cost and self.save.prototype_fragments < pf_cost:
            return None, f"Nicht genug Prototype-Fragmente. Benötigt: {pf_cost} PF."

        pool = self._filtered_pool(crate)
        if not pool:
            return None, "Diese Kiste hat aktuell keinen gueltigen Fahrzeugpool."

        rarity = self._roll_rarity(crate, pool)
        rarity = self._apply_critical_find(rarity)
        candidates = [vehicle for vehicle in pool if vehicle.rarity == rarity] or pool
        vehicle = random.choice(candidates)

        self.save.credits -= crate.cost
        if pf_cost:
            self.save.prototype_fragments -= pf_cost
        self.save.pulls += 1
        self.save.stats["pulls"] = self.save.stats.get("pulls", 0) + 1
        key = str(vehicle.id)
        self.save.inventory[key] = self.save.inventory.get(key, 0) + 1
        self.save.last_results = [vehicle.id]
        self._maybe_find_secret_fragment(vehicle)
        self._maybe_drop_pf_from_crate(vehicle, crate)

        level_ups = self.add_xp(35 + max(0, RARITY_ORDER.index(vehicle.rarity)) * 16)
        self._track_pull_missions(vehicle)
        self._check_achievements()
        self.save_manager.save(self.save)

        suffix = ""
        if level_ups:
            suffix = f" Levelaufstieg: {', '.join(str(level) for level in level_ups)}."
        extra = ""
        if self.last_critical:
            extra += f" Kritischer Fund: {self.last_critical['label']}."
        if self.last_secret_unlock:
            extra += f" Geheimprojekt freigeschaltet: {self.last_secret_unlock.name}."
        return vehicle, f"{vehicle.name} gezogen.{suffix}{extra}"

    def _maybe_drop_pf_from_crate(self, vehicle: Vehicle, crate: Crate) -> None:
        chance = 0.0
        if crate.name == "Prototype Crate":
            chance = 0.35
        elif vehicle.rarity in {"Mythic", "Classified", "Prototype"}:
            chance = 0.10
        elif vehicle.rarity == "Legendary":
            chance = 0.04
        if chance and random.random() <= chance:
            self.save.prototype_fragments += 1
            self.save.campaign_earned_pf += 1
            self.last_critical = {"label": "+1 PF"} if not self.last_critical else self.last_critical

    def claim_daily_bonus(self) -> str:
        today = date.today().isoformat()
        if self.save.last_daily_bonus == today:
            return ""
        self.save.daily_streak = max(1, self.save.daily_streak + 1)
        credits = 150 + min(13, self.save.daily_streak - 1) * 25
        research_points = 25 + min(13, self.save.daily_streak - 1) * 5
        self.save.credits += self._credit_reward(credits)
        self.save.premium += research_points
        self.save.last_daily_bonus = today
        self.save_manager.save(self.save)
        return f"Tagesbericht Tag {self.save.daily_streak}: +{credits} Credits, +{research_points} Forschungspunkte."

    def _apply_critical_find(self, rarity: str) -> str:
        self.save.pity_counter += 1
        chance = 0.035 + min(0.08, self.save.pity_counter * 0.004)
        if random.random() > chance:
            return rarity
        effects = ["bonus_intel", "bonus_credits", "rarity_upgrade"]
        effect = random.choice(effects)
        self.save.pity_counter = 0
        if effect == "bonus_intel":
            self.save.premium += 35
            self.last_critical = {"label": "+35 Forschungspunkte"}
            return rarity
        if effect == "bonus_credits":
            self.save.credits += self._credit_reward(300)
            self.last_critical = {"label": "+300 Credits"}
            return rarity
        rank = RARITY_ORDER.index(rarity) if rarity in RARITY_ORDER else 0
        upgraded = RARITY_ORDER[min(len(RARITY_ORDER) - 1, rank + 1)]
        self.last_critical = {"label": f"{rarity} -> {upgraded}"}
        return upgraded

    def _maybe_find_secret_fragment(self, vehicle: Vehicle) -> None:
        if vehicle.rarity not in {"Epic", "Legendary", "Mythic", "Classified", "Prototype"}:
            return
        if random.random() > 0.18:
            return
        project_name = random.choice(list(SECRET_PROJECTS))
        current = self.save.secret_fragments.get(project_name, 0)
        needed = SECRET_PROJECTS[project_name]["fragments"]
        if current >= needed:
            return
        current += 1
        self.save.secret_fragments[project_name] = current
        self.last_secret_fragment = {"project": project_name, "current": current, "needed": needed}
        if current >= needed:
            secret_vehicle = next((v for v in self.vehicles.values() if v.name == SECRET_PROJECTS[project_name]["vehicle"]), None)
            if secret_vehicle:
                self.save.inventory[str(secret_vehicle.id)] = max(1, self.save.inventory.get(str(secret_vehicle.id), 0))
                self.last_secret_unlock = secret_vehicle

    def sell_duplicates(self) -> tuple[int, int, int]:
        earned = 0
        upgrade_points = 0
        sold_count = 0
        for vehicle_id, count in list(self.save.inventory.items()):
            if count > 1:
                vehicle = self.vehicles[int(vehicle_id)]
                sold = count - 1
                earned += sold * self._vehicle_sell_value_raw(vehicle)
                upgrade_points += sold
                sold_count += sold
                self.save.vehicle_upgrade_points[vehicle_id] = self.save.vehicle_upgrade_points.get(vehicle_id, 0) + sold
                self.save.inventory[vehicle_id] = 1

        if earned:
            self.save.credits += self._credit_reward(earned)
            self.save.stats["duplicates_sold"] = self.save.stats.get("duplicates_sold", 0) + sold_count
            self._advance_mission("sell_duplicates", sold_count)
            self._check_achievements()
            self.save_manager.save(self.save)
        return sold_count, self._credit_reward(earned) if earned else 0, upgrade_points

    def _vehicle_sell_value_raw(self, vehicle: Vehicle) -> int:
        value_bonus = 1.1 if "Schweden" in self.save.claimed_country_rewards else 1.0
        base = RARITY_SELL_VALUES.get(vehicle.rarity, 25)
        total = base + self._market_value_sell_bonus(vehicle.market_value) + CLASS_SELL_BONUSES.get(vehicle.vehicle_class, 0)
        return int(round(total * value_bonus / 5) * 5)

    def _market_value_sell_bonus(self, market_value: int) -> int:
        if market_value >= 2_000_000_000:
            return 85
        if market_value >= 1_000_000_000:
            return 70
        if market_value >= 500_000_000:
            return 55
        if market_value >= 150_000_000:
            return 40
        if market_value >= 50_000_000:
            return 28
        if market_value >= 15_000_000:
            return 18
        if market_value >= 5_000_000:
            return 10
        if market_value >= 1_000_000:
            return 4
        return 0

    def vehicle_sell_value(self, vehicle: Vehicle) -> int:
        return self._credit_reward(self._vehicle_sell_value_raw(vehicle))

    def inventory_sell_value(self) -> int:
        earned = 0
        for vehicle_id, count in self.save.inventory.items():
            vehicle = self.vehicles.get(int(vehicle_id))
            if vehicle:
                earned += count * self._vehicle_sell_value_raw(vehicle)
        return self._credit_reward(earned) if earned else 0

    def sell_vehicle(self, vehicle_id: int, amount: int | None = None) -> tuple[int, int, int]:
        key = str(vehicle_id)
        count = self.save.inventory.get(key, 0)
        vehicle = self.vehicles.get(vehicle_id)
        if not vehicle or count <= 0:
            return 0, 0, 0
        sold = count if amount is None else max(0, min(count, amount))
        if sold <= 0:
            return 0, 0, 0
        earned_raw = sold * self._vehicle_sell_value_raw(vehicle)
        remaining = count - sold
        if remaining:
            self.save.inventory[key] = remaining
        else:
            self.save.inventory.pop(key, None)
        self.save.vehicle_upgrade_points[key] = self.save.vehicle_upgrade_points.get(key, 0) + sold
        earned = self._credit_reward(earned_raw)
        self.save.credits += earned
        self.save.stats["vehicles_sold"] = self.save.stats.get("vehicles_sold", 0) + sold
        self.save.game_over = self.is_game_over()
        self.save_manager.save(self.save)
        return sold, earned, sold

    def sell_all_vehicles(self) -> tuple[int, int, int]:
        sold_count = 0
        earned_raw = 0
        upgrade_points = 0
        for vehicle_id, count in list(self.save.inventory.items()):
            vehicle = self.vehicles.get(int(vehicle_id))
            if not vehicle or count <= 0:
                continue
            sold_count += count
            upgrade_points += count
            earned_raw += count * self._vehicle_sell_value_raw(vehicle)
            self.save.vehicle_upgrade_points[vehicle_id] = self.save.vehicle_upgrade_points.get(vehicle_id, 0) + count
        if not sold_count:
            return 0, 0, 0
        self.save.inventory.clear()
        earned = self._credit_reward(earned_raw)
        self.save.credits += earned
        self.save.stats["vehicles_sold"] = self.save.stats.get("vehicles_sold", 0) + sold_count
        self.save.game_over = self.is_game_over()
        self.save_manager.save(self.save)
        return sold_count, earned, upgrade_points

    def campaign_deck(self) -> list[Vehicle]:
        owned = set(self.save.inventory)
        deck = []
        cleaned = []
        for vehicle_id in self.save.campaign_deck:
            key = str(vehicle_id)
            vehicle = self.vehicles.get(vehicle_id)
            if key in owned and vehicle and self.vehicle_condition(vehicle_id) >= 25:
                deck.append(vehicle)
                cleaned.append(vehicle_id)
        if cleaned != self.save.campaign_deck:
            self.save.campaign_deck = cleaned
            self.save_manager.save(self.save)
        return deck

    def toggle_campaign_deck_vehicle(self, vehicle_id: int) -> tuple[bool, str]:
        key = str(vehicle_id)
        vehicle = self.vehicles.get(vehicle_id)
        if not vehicle or key not in self.save.inventory:
            return False, "Dieses Fahrzeug ist nicht in deinem Archiv."
        if self.vehicle_condition(vehicle_id) < 25:
            return False, "Dieses Fahrzeug ist kampfunfähig und muss repariert werden."
        if vehicle_id in self.save.campaign_deck:
            self.save.campaign_deck.remove(vehicle_id)
            self.save_manager.save(self.save)
            return True, f"{vehicle.name} aus dem 3er-Deck entfernt."
        if len(self.save.campaign_deck) >= 3:
            return False, "Dein Kampfdeck ist voll. Entferne zuerst eine Karte."
        self.save.campaign_deck.append(vehicle_id)
        self.save_manager.save(self.save)
        return True, f"{vehicle.name} ins 3er-Deck aufgenommen."

    def clear_campaign_deck(self) -> None:
        self.save.campaign_deck = []
        self.save_manager.save(self.save)

    def vehicle_combat_power(self, vehicle: Vehicle) -> int:
        points = self.save.vehicle_upgrade_points.get(str(vehicle.id), 0)
        condition_factor = max(0.15, self.vehicle_condition(vehicle.id) / 100)
        stat_power = vehicle.firepower * 1.15 + vehicle.armor * 0.95 + vehicle.speed * 0.75
        return int((stat_power + RARITY_COMBAT_BONUS.get(vehicle.rarity, 0) + points * 6 + self.module_bonus_for_vehicle(vehicle.id)) * condition_factor)

    def vehicle_condition(self, vehicle_id: int) -> int:
        return max(0, min(100, int(self.save.vehicle_condition.get(str(vehicle_id), 100))))

    def vehicle_condition_label(self, vehicle_id: int) -> str:
        condition = self.vehicle_condition(vehicle_id)
        if condition >= 100:
            return "neuwertig"
        if condition >= 75:
            return "normal"
        if condition >= 50:
            return "leicht beschädigt"
        if condition >= 25:
            return "stark beschädigt"
        return "kampfunfähig"

    def module_by_id(self, module_id: str) -> dict | None:
        return next((module for module in MODULES if module["id"] == module_id), None)

    def equipped_module(self, vehicle_id: int) -> dict | None:
        module_id = self.save.equipped_modules.get(str(vehicle_id))
        return self.module_by_id(module_id) if module_id else None

    def module_bonus_for_vehicle(self, vehicle_id: int) -> int:
        module = self.equipped_module(vehicle_id)
        return int(module["bonus"]) if module else 0

    def campaign_deck_power(self) -> int:
        return sum(self.vehicle_combat_power(vehicle) for vehicle in self.campaign_deck())

    def _legacy_campaign_enemy_unused(self) -> dict:
        stage = max(1, self.save.campaign_stage)
        boss = stage % 5 == 0
        name = CAMPAIGN_BOSSES.get(stage, f"Bot-Einsatzgruppe {stage:02d}") if boss else f"Bot-Einsatzgruppe {stage:02d}"
        power = 330 + stage * 42
        if boss:
            power += 135 + stage * 8
        return {
            "stage": stage,
            "name": name,
            "boss": boss,
            "power": power,
            "credits": self._credit_reward(115 + stage * 30 + (220 if boss else 0)),
            "research": 4 + stage // 3 + (10 if boss else 0),
        }

    def _legacy_fight_campaign_unused(self) -> tuple[bool, str, dict]:
        deck = self.campaign_deck()
        if len(deck) != 3:
            return False, "Wähle genau 3 Fahrzeuge für dein Kampfdeck.", {}
        enemy = self.campaign_enemy()
        player_power = self.campaign_deck_power()
        player_roll = int(player_power * random.uniform(0.92, 1.10))
        enemy_roll = int(enemy["power"] * random.uniform(0.94, 1.08))
        won = player_roll >= enemy_roll
        result = {
            "won": won,
            "stage": enemy["stage"],
            "boss": enemy["boss"],
            "enemy": enemy["name"],
            "player_power": player_power,
            "enemy_power": enemy["power"],
            "player_roll": player_roll,
            "enemy_roll": enemy_roll,
            "credits": 0,
            "research": 0,
        }
        if won:
            credits = enemy["credits"]
            research = enemy["research"]
            self.save.credits += credits
            self.save.premium += research
            self.save.campaign_stage += 1
            self.save.campaign_wins += 1
            self.save.stats["campaign_wins"] = self.save.stats.get("campaign_wins", 0) + 1
            self.add_xp(28 + enemy["stage"] * 6 + (35 if enemy["boss"] else 0))
            result["credits"] = credits
            result["research"] = research
            message = f"Sieg gegen {enemy['name']}: +{credits} Credits, +{research} FP."
        else:
            self.add_xp(10)
            message = f"Niederlage gegen {enemy['name']}. Verstärke dein Deck und versuche es erneut."
        self.save.last_campaign_result = result
        self.save_manager.save(self.save)
        return won, message, result

    def campaign_enemy(self) -> dict:
        stage = max(1, self.save.campaign_stage)
        boss = stage % 5 == 0
        rng = random.Random(stage * 9173)
        name = CAMPAIGN_BOSSES.get(stage, f"Boss-Einheit {stage:02d}") if boss else CAMPAIGN_ENEMY_NAMES[(stage - 1) % len(CAMPAIGN_ENEMY_NAMES)]
        power = 330 + stage * 42
        if boss:
            power += 135 + stage * 8
        team = []
        for index in range(3):
            unit_power = max(90, int(power * (0.28 + index * 0.035 + rng.uniform(-0.02, 0.03))))
            unit_type = CAMPAIGN_ENEMY_TYPES[(stage + index) % len(CAMPAIGN_ENEMY_TYPES)]
            unit_name = f"{unit_type} {index + 1}" if not boss else f"{name.split()[-1]}-{index + 1}"
            team.append({
                "name": unit_name,
                "type": unit_type,
                "level": stage + index,
                "power": unit_power,
                "hp": 120 + stage * 12 + (80 if boss else 0) + index * 18,
                "color": "red" if boss else "gold",
                "boss": boss and index == 1,
            })
        return {
            "stage": stage,
            "name": name,
            "boss": boss,
            "power": power,
            "credits": self._credit_reward(115 + stage * 30 + (220 if boss else 0)),
            "research": 10 + stage // 2 + (28 if boss else 0) + (12 if stage % 3 == 0 else 0),
            "prototype_fragments": (1 + stage // 10) if boss else (1 if stage % 10 == 0 else 0),
            "spare_parts": 1 + stage // 4 + (3 if boss else 0),
            "xp": 28 + stage * 6 + (35 if boss else 0),
            "team": team,
            "special": "BOSS-PROTOKOLL" if boss else "",
        }

    def simulate_campaign_battle(self) -> tuple[bool, str, dict]:
        deck = self.campaign_deck()
        if len(deck) != 3:
            return False, "Wähle genau 3 Fahrzeuge für dein Kampfdeck.", {}
        enemy = self.campaign_enemy()
        player_power = self.campaign_deck_power()
        player_roll = int(player_power * random.uniform(0.92, 1.10))
        enemy_roll = int(enemy["power"] * random.uniform(0.94, 1.08))
        won = player_roll >= enemy_roll
        result = {
            "won": won,
            "stage": enemy["stage"],
            "boss": enemy["boss"],
            "enemy": enemy["name"],
            "player_power": player_power,
            "enemy_power": enemy["power"],
            "player_roll": player_roll,
            "enemy_roll": enemy_roll,
            "credits": enemy["credits"] if won else 0,
            "research": enemy["research"] if won else max(2, enemy["stage"] // 3),
            "prototype_fragments": enemy["prototype_fragments"] if won else 0,
            "spare_parts": enemy["spare_parts"] if won else 1,
            "xp": enemy["xp"] if won else 10,
            "enemy_team": enemy["team"],
            "applied": False,
        }
        if won:
            pf_text = f", +{result['prototype_fragments']} PF" if result["prototype_fragments"] else ""
            message = f"Sieg gegen {enemy['name']}: +{result['credits']} Credits, +{result['research']} FP{pf_text}."
        else:
            message = f"Niederlage gegen {enemy['name']}: +{result['research']} Trost-FP."
        return won, message, result

    def apply_campaign_result(self, result: dict) -> None:
        if not result or result.get("applied"):
            return
        if result.get("won"):
            self.save.credits += result.get("credits", 0)
            self.save.premium += result.get("research", 0)
            self.save.prototype_fragments += result.get("prototype_fragments", 0)
            self.save.spare_parts += result.get("spare_parts", 0)
            self.save.campaign_earned_credits += result.get("credits", 0)
            self.save.campaign_earned_fp += result.get("research", 0)
            self.save.campaign_earned_pf += result.get("prototype_fragments", 0)
            self.save.campaign_stage = max(self.save.campaign_stage, result.get("stage", self.save.campaign_stage) + 1)
            self.save.campaign_wins += 1
            self.save.stats["campaign_wins"] = self.save.stats.get("campaign_wins", 0) + 1
        else:
            self.save.premium += result.get("research", 0)
            self.save.spare_parts += result.get("spare_parts", 0)
            self.save.campaign_earned_fp += result.get("research", 0)
        self._apply_battle_wear(result)
        self.add_xp(result.get("xp", 10))
        self.save.game_over = self.is_game_over()
        result["applied"] = True
        self.save.last_campaign_result = result
        self.save_manager.save(self.save)

    def fight_campaign(self) -> tuple[bool, str, dict]:
        won, message, result = self.simulate_campaign_battle()
        self.apply_campaign_result(result)
        return won, message, result

    def _apply_battle_wear(self, result: dict) -> None:
        deck_ids = [str(vehicle.id) for vehicle in self.campaign_deck()]
        if not deck_ids:
            deck_ids = [str(vehicle_id) for vehicle_id in self.save.campaign_deck]
        if not deck_ids:
            return
        won = result.get("won", False)
        boss = result.get("boss", False)
        wear = 5 if won else 12
        if boss:
            wear += 10 if won else 16
        for vehicle_id in deck_ids:
            current = self.vehicle_condition(int(vehicle_id))
            self.save.vehicle_condition[vehicle_id] = max(0, current - wear - random.randint(0, 4))

    def is_game_over(self) -> bool:
        owned_ids = [int(vehicle_id) for vehicle_id in self.save.inventory if self.vehicles.get(int(vehicle_id))]
        combat_ready = [vehicle_id for vehicle_id in owned_ids if self.vehicle_condition(vehicle_id) >= 25]
        return len(combat_ready) < 3 and not self.can_collect_credits() and not self.can_restore_combat_vehicle()

    def can_collect_credits(self) -> bool:
        today = date.today().isoformat()
        combat_ready_count = sum(
            1 for vehicle_id in self.save.inventory
            if self.vehicles.get(int(vehicle_id)) and self.vehicle_condition(int(vehicle_id)) >= 25
        )
        return (
            combat_ready_count >= 3
            or self.inventory_sell_value() > 0
            or any(self.is_crate_unlocked(crate) and self.save.credits >= crate.cost for crate in self.crates if crate.name != "Prototype Crate")
            or self.save.premium >= 25
            or self.save.last_supply_drop != today
        )

    def can_restore_combat_vehicle(self) -> bool:
        for vehicle_id in self.save.inventory:
            vehicle = self.vehicles.get(int(vehicle_id))
            if not vehicle or self.vehicle_condition(vehicle.id) >= 25:
                continue
            parts, credits = self.repair_cost(vehicle.id)
            craftable_parts = self.save.spare_parts + self.save.premium // 10
            if craftable_parts >= parts and self.save.credits >= credits:
                return True
        return False

    def game_over_summary(self) -> dict:
        items = self.collection_items()
        strongest = max((vehicle for vehicle, _ in items), key=self.vehicle_combat_power, default=None)
        return {
            "stage": self.save.campaign_stage,
            "bosses": self.save.campaign_wins // 5,
            "credits": self.save.campaign_earned_credits,
            "fp": self.save.campaign_earned_fp,
            "pf": self.save.campaign_earned_pf,
            "strongest": strongest.name if strongest else "-",
            "owned": len(items),
        }

    def reset_campaign_run(self) -> None:
        self.save.game_over = False
        self.save.campaign_stage = 1
        self.save.campaign_wins = 0
        self.save.campaign_deck = []
        self.save.vehicle_condition = {vehicle_id: max(35, condition) for vehicle_id, condition in self.save.vehicle_condition.items()}
        self.save.campaign_earned_credits = 0
        self.save.campaign_earned_fp = 0
        self.save.campaign_earned_pf = 0
        self.save_manager.save(self.save)

    def repair_cost(self, vehicle_id: int) -> tuple[int, int]:
        missing = 100 - self.vehicle_condition(vehicle_id)
        if missing <= 0:
            return 0, 0
        return max(1, (missing + 14) // 15), max(40, missing * 7)

    def repair_vehicle(self, vehicle_id: int) -> tuple[bool, str]:
        key = str(vehicle_id)
        vehicle = self.vehicles.get(vehicle_id)
        if not vehicle or key not in self.save.inventory:
            return False, "Fahrzeug nicht im Archiv."
        parts, credits = self.repair_cost(vehicle_id)
        if parts <= 0:
            return False, "Fahrzeug ist bereits vollständig repariert."
        if self.save.spare_parts < parts:
            return False, "Nicht genügend Ersatzteile."
        if self.save.credits < credits:
            return False, "Nicht genügend Credits."
        self.save.spare_parts -= parts
        self.save.credits -= credits
        self.save.vehicle_condition[key] = 100
        self.save.game_over = self.is_game_over()
        self.save_manager.save(self.save)
        return True, f"{vehicle.name} repariert: -{parts} Ersatzteile, -{credits} Credits."

    def craft_spare_parts(self, fp_cost: int, parts: int) -> tuple[bool, str]:
        if self.save.premium < fp_cost:
            return False, "Nicht genügend Forschungspunkte."
        self.save.premium -= fp_cost
        self.save.spare_parts += parts
        self.save_manager.save(self.save)
        return True, f"Labor hergestellt: +{parts} Ersatzteile."

    def open_weapon_crate(self) -> tuple[bool, str, dict | None]:
        if self.save.credits < WEAPON_CRATE_COST:
            return False, "Nicht genügend Credits für die Waffenkiste.", None
        self.save.credits -= WEAPON_CRATE_COST
        rarity = random.choices(list(MODULE_WEIGHTS), weights=list(MODULE_WEIGHTS.values()), k=1)[0]
        candidates = [module for module in MODULES if module["rarity"] == rarity] or MODULES
        module = random.choice(candidates)
        self.save.modules[module["id"]] = self.save.modules.get(module["id"], 0) + 1
        self.save_manager.save(self.save)
        return True, f"Waffenkiste geöffnet: {module['name']} ({module['rarity']}).", module

    def equip_module(self, vehicle_id: int, module_id: str | None = None) -> tuple[bool, str]:
        key = str(vehicle_id)
        vehicle = self.vehicles.get(vehicle_id)
        if not vehicle or key not in self.save.inventory:
            return False, "Fahrzeug nicht im Archiv."
        current = self.save.equipped_modules.get(key)
        if current:
            self.save.modules[current] = self.save.modules.get(current, 0) + 1
            self.save.equipped_modules.pop(key, None)
            if module_id is None:
                self.save_manager.save(self.save)
                return True, "Modul entfernt."
        if module_id is None:
            module_id = next((mid for mid, count in self.save.modules.items() if count > 0), None)
        module = self.module_by_id(module_id) if module_id else None
        if not module:
            self.save_manager.save(self.save)
            return False, "Kein Modul verfügbar."
        if self.save.modules.get(module["id"], 0) <= 0:
            self.save_manager.save(self.save)
            return False, "Dieses Modul ist nicht im Lager."
        self.save.modules[module["id"]] -= 1
        self.save.equipped_modules[key] = module["id"]
        self.save_manager.save(self.save)
        return True, f"{module['name']} an {vehicle.name} ausgerüstet."

    def claim_credit_pack(self, credits: int, premium_cost: int) -> tuple[bool, str]:
        if self.save.premium < premium_cost:
            return False, "Nicht genug Forschungspunkte für dieses Paket."
        self.save.premium -= premium_cost
        self.save.credits += credits
        self.save.game_over = self.is_game_over()
        self.save_manager.save(self.save)
        return True, f"+{credits} Credits gekauft."

    def claim_supply_drop(self) -> tuple[bool, str]:
        today = date.today().isoformat()
        if self.save.last_supply_drop == today:
            return False, "Tägliche Versorgung wurde heute bereits abgeholt."
        bonus = 220 + self.save.level * 35
        self.save.credits += bonus
        research_points = 6 if "Israel" in self.save.claimed_country_rewards else 5
        self.save.premium += research_points
        self.save.last_supply_drop = today
        self.save.game_over = self.is_game_over()
        self.save_manager.save(self.save)
        return True, f"Versorgung erhalten: +{bonus} Credits, +{research_points} Forschungspunkte."

    def country_collections(self) -> list[dict]:
        result = []
        owned_ids = {int(vehicle_id) for vehicle_id in self.save.inventory}
        countries = sorted({vehicle.country for vehicle in self.vehicles.values()})
        for country in countries:
            total = [vehicle for vehicle in self.vehicles.values() if vehicle.country == country]
            owned = [vehicle for vehicle in total if vehicle.id in owned_ids]
            reward, _ = COUNTRY_REWARDS.get(country, ("+150 Credits", "credits"))
            complete = len(owned) == len(total)
            claimed = country in self.save.claimed_country_rewards
            result.append({
                "country": country,
                "owned": len(owned),
                "total": len(total),
                "complete": complete,
                "claimed": claimed,
                "reward": reward,
            })
        return result

    def class_collections(self) -> list[dict]:
        owned_ids = {int(vehicle_id) for vehicle_id in self.save.inventory}
        classes = sorted({vehicle.vehicle_class for vehicle in self.vehicles.values()})
        result = []
        for vehicle_class in classes:
            total = [vehicle for vehicle in self.vehicles.values() if vehicle.vehicle_class == vehicle_class]
            owned = [vehicle for vehicle in total if vehicle.id in owned_ids]
            result.append({
                "class": vehicle_class,
                "owned": len(owned),
                "total": len(total),
                "complete": len(owned) == len(total),
                "claimed": vehicle_class in self.save.claimed_class_rewards,
                "reward": CLASS_REWARDS.get(vehicle_class, "+100 Credits"),
            })
        return result

    def player_statistics(self) -> dict:
        items = self.collection_items()
        vehicles = [vehicle for vehicle, _ in items]
        total_value = sum(vehicle.market_value * count for vehicle, count in items)
        countries = {}
        classes = {}
        rarity_counts = {rarity: 0 for rarity in RARITY_ORDER}
        for vehicle, count in items:
            countries[vehicle.country] = countries.get(vehicle.country, 0) + count
            classes[vehicle.vehicle_class] = classes.get(vehicle.vehicle_class, 0) + count
            rarity_counts[vehicle.rarity] = rarity_counts.get(vehicle.rarity, 0) + count
        rarest = max(vehicles, key=lambda v: RARITY_ORDER.index(v.rarity), default=None)
        owned, total = self.collection_count()
        country_complete = sum(1 for c in self.country_collections() if c["complete"])
        return {
            "pulls": self.save.pulls,
            "owned": owned,
            "total": total,
            "active_title": self.save.active_title or "-",
            "daily_streak": self.save.daily_streak,
            "secret_projects": sum(1 for value in self.save.secret_fragments.values() if value > 0),
            "total_value": total_value,
            "rarest": rarest.name if rarest else "-",
            "top_country": max(countries, key=countries.get, default="-"),
            "top_class": max(classes, key=classes.get, default="-"),
            "legendary": rarity_counts.get("Legendary", 0),
            "mythic": rarity_counts.get("Mythic", 0),
            "prototype": rarity_counts.get("Prototype", 0),
            "missions_done": sum(1 for m in self.save.missions if m.get("claimed")),
            "vehicle_progress": owned / max(1, total),
            "country_progress": country_complete / max(1, len(self.country_collections())),
        }

    def claim_country_reward(self, country: str) -> tuple[bool, str]:
        entry = next((item for item in self.country_collections() if item["country"] == country), None)
        if not entry or not entry["complete"]:
            return False, "Sammlung noch nicht komplett."
        if entry["claimed"]:
            return False, "Belohnung bereits aktiv."
        self.save.claimed_country_rewards.append(country)
        if country not in COUNTRY_REWARDS:
            self.save.credits += self._credit_reward(150)
        self.save_manager.save(self.save)
        return True, f"{country}-Sammlung abgeschlossen: {entry['reward']}."

    def claim_class_reward(self, vehicle_class: str) -> tuple[bool, str]:
        entry = next((item for item in self.class_collections() if item["class"] == vehicle_class), None)
        if not entry or not entry["complete"]:
            return False, "Klassensammlung noch nicht komplett."
        if entry["claimed"]:
            return False, "Belohnung bereits aktiv."
        self.save.claimed_class_rewards.append(vehicle_class)
        if vehicle_class == "Bomber":
            self.save.premium += 100
        elif vehicle_class in {"Kriegsschiffe", "U-Boote"}:
            self.save.credits += self._credit_reward(150)
        else:
            self.save.credits += self._credit_reward(100)
        title = CLASS_TITLES.get(vehicle_class)
        if title and title not in self.save.collector_titles:
            self.save.collector_titles.append(title)
            if not self.save.active_title:
                self.save.active_title = title
        self.save_manager.save(self.save)
        return True, f"{vehicle_class}-Sammlung abgeschlossen: {entry['reward']}."

    def ensure_daily_missions(self) -> None:
        today = date.today().isoformat()
        if self.save.mission_date == today and self.save.missions:
            return
        self.save.mission_date = today
        self.save.missions = [
            {"id": "open_crates", "title": "Öffne 5 Kisten", "goal": 5, "progress": 0, "credits": 250, "intel": 0, "claimed": False},
            {"id": "pull_rare", "title": "Ziehe 1 Rare+ Fahrzeug", "goal": 1, "progress": 0, "credits": 150, "intel": 0, "claimed": False},
            {"id": "collect_nato", "title": "Sammle 3 NATO-Fahrzeuge", "goal": 3, "progress": 0, "credits": 300, "intel": 0, "claimed": False},
        ]
        self.save_manager.save(self.save)

    def claim_mission(self, mission_id: str) -> tuple[bool, str]:
        self.ensure_daily_missions()
        for mission in self.save.missions:
            if mission["id"] != mission_id:
                continue
            if mission.get("claimed"):
                return False, "Mission bereits abgeholt."
            if mission.get("progress", 0) < mission.get("goal", 1):
                return False, "Mission noch nicht abgeschlossen."
            credits = mission.get("credits", 0)
            intel = mission.get("intel", 0)
            self.save.credits += self._credit_reward(credits)
            self.save.premium += intel
            mission["claimed"] = True
            self.save_manager.save(self.save)
            return True, f"Mission abgeholt: +{credits} Credits, +{intel} Forschungspunkte."
        return False, "Mission nicht gefunden."

    def achievement_items(self) -> list[dict]:
        owned = len(self.save.inventory)
        tank_count = sum(1 for v, _ in self.collection_items() if v.vehicle_class == "Kampfpanzer")
        air_count = sum(1 for v, _ in self.collection_items() if v.vehicle_class in {"Kampfjets", "Bomber", "Hubschrauber"})
        progress = {
            "first_pull": min(1, self.save.pulls),
            "collector_10": min(10, owned),
            "tank_general": min(20, tank_count),
            "air_superiority": min(10, air_count),
        }
        goals = {"first_pull": 1, "collector_10": 10, "tank_general": 20, "air_superiority": 10}
        return [
            {
                "id": key,
                "title": title,
                "desc": desc,
                "progress": progress[key],
                "goal": goals[key],
                "claimed": key in self.save.achievements,
                "credits": credits,
                "intel": intel,
            }
            for key, (title, desc, credits, intel) in ACHIEVEMENTS.items()
        ]

    def _advance_mission(self, mission_id: str, amount: int = 1) -> None:
        self.ensure_daily_missions()
        for mission in self.save.missions:
            if mission["id"] == mission_id and not mission.get("claimed"):
                mission["progress"] = min(mission["goal"], mission.get("progress", 0) + amount)

    def _track_pull_missions(self, vehicle: Vehicle) -> None:
        self._advance_mission("open_crates", 1)
        if RARITY_ORDER.index(vehicle.rarity) >= RARITY_ORDER.index("Rare"):
            self._advance_mission("pull_rare", 1)
        if vehicle.country in NATO_COUNTRIES:
            self._advance_mission("collect_nato", 1)

    def _check_achievements(self) -> None:
        for item in self.achievement_items():
            if item["claimed"] or item["progress"] < item["goal"]:
                continue
            self.save.achievements.append(item["id"])
            self.save.credits += self._credit_reward(item["credits"])
            self.save.premium += item["intel"]
            self.last_achievement_unlocks.append(item)

    def complete_tutorial(self) -> None:
        self.save.tutorial_done = True
        self.save.tutorial_active = False
        self.save.tutorial_step = 0
        self.save_manager.save(self.save)

    def start_tutorial(self) -> None:
        self.save.tutorial_done = False
        self.save.tutorial_active = True
        self.save.tutorial_step = 0
        self.save_manager.save(self.save)

    def set_tutorial_step(self, step: int) -> None:
        if self.save.tutorial_active and not self.save.tutorial_done:
            self.save.tutorial_step = max(self.save.tutorial_step, step)
            self.save_manager.save(self.save)

    def tutorial_running(self) -> bool:
        return self.save.tutorial_active and not self.save.tutorial_done

    def collection_items(self) -> list[tuple[Vehicle, int]]:
        items = []
        for vehicle_id, count in self.save.inventory.items():
            vehicle = self.vehicles.get(int(vehicle_id))
            if vehicle:
                items.append((vehicle, count))
        return sorted(items, key=lambda item: (RARITY_ORDER.index(item[0].rarity), item[0].market_value), reverse=True)

    def collection_count(self) -> tuple[int, int]:
        return len(self.save.inventory), len(self.vehicles)

    def _filtered_pool(self, crate: Crate) -> list[Vehicle]:
        filters = json.loads(crate.filters)
        pool = list(self.vehicles.values())

        if countries := filters.get("countries"):
            pool = [vehicle for vehicle in pool if vehicle.country in countries]
        if classes := filters.get("classes"):
            pool = [vehicle for vehicle in pool if vehicle.vehicle_class in classes]
        if rarities := filters.get("rarities"):
            pool = [vehicle for vehicle in pool if vehicle.rarity in rarities]
        if year_min := filters.get("year_min"):
            pool = [vehicle for vehicle in pool if vehicle.year >= year_min]
        if year_max := filters.get("year_max"):
            pool = [vehicle for vehicle in pool if vehicle.year <= year_max]

        return pool

    def _roll_rarity(self, crate: Crate, pool: list[Vehicle]) -> str:
        available = {vehicle.rarity for vehicle in pool}
        weighted = [(rarity, weight) for rarity, weight in crate.weights.items() if rarity in available and weight > 0]
        total = sum(weight for _, weight in weighted)
        roll = random.uniform(0, total)
        for rarity, weight in weighted:
            roll -= weight
            if roll <= 0:
                return rarity
        return weighted[-1][0]
