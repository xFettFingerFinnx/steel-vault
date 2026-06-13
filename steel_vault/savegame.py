import json
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .config import SAVE_DIR, SAVE_PATH, STARTING_CREDITS, STARTING_LEVEL, STARTING_PREMIUM, STARTING_XP


@dataclass
class SaveGame:
    credits: int = STARTING_CREDITS
    premium: int = STARTING_PREMIUM
    prototype_fragments: int = 0
    spare_parts: int = 0
    level: int = STARTING_LEVEL
    xp: int = STARTING_XP
    pulls: int = 0
    inventory: dict[str, int] = field(default_factory=dict)
    last_results: list[int] = field(default_factory=list)
    tutorial_done: bool = False
    tutorial_active: bool = False
    tutorial_step: int = 0
    language: str = "de"
    sfx_enabled: bool = True
    music_enabled: bool = True
    music_volume: int = 70
    fullscreen: bool = True
    fullscreen_configured: bool = False
    claimed_country_rewards: list[str] = field(default_factory=list)
    vehicle_upgrade_points: dict[str, int] = field(default_factory=dict)
    vehicle_condition: dict[str, int] = field(default_factory=dict)
    modules: dict[str, int] = field(default_factory=dict)
    equipped_modules: dict[str, str] = field(default_factory=dict)
    mission_date: str = ""
    missions: list[dict] = field(default_factory=list)
    achievements: list[str] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)
    secret_fragments: dict[str, int] = field(default_factory=dict)
    claimed_class_rewards: list[str] = field(default_factory=list)
    collector_titles: list[str] = field(default_factory=list)
    active_title: str = ""
    last_daily_bonus: str = ""
    last_supply_drop: str = ""
    daily_streak: int = 0
    pity_counter: int = 0
    campaign_stage: int = 1
    campaign_wins: int = 0
    campaign_deck: list[int] = field(default_factory=list)
    last_campaign_result: dict = field(default_factory=dict)
    game_over: bool = False
    campaign_earned_credits: int = 0
    campaign_earned_fp: int = 0
    campaign_earned_pf: int = 0


class SaveManager:
    def __init__(self, save_path: Path = SAVE_PATH):
        self.legacy_save_path = save_path
        self.active_slot_path = SAVE_DIR / "active_slot.txt"
        self.slot_id = 1
        self.save_path = self.slot_path(self.slot_id)

    def slot_path(self, slot_id: int) -> Path:
        return SAVE_DIR / f"slot_{slot_id}.json"

    def list_slots(self) -> list[int]:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        slots = []
        for path in SAVE_DIR.glob("slot_*.json"):
            try:
                slots.append(int(path.stem.split("_", 1)[1]))
            except (IndexError, ValueError):
                continue
        return sorted(slots)

    def slot_summary(self, slot_id: int) -> dict:
        path = self.slot_path(slot_id)
        if not path.exists():
            return {"slot": slot_id, "empty": True}
        try:
            with path.open("r", encoding="utf-8-sig") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError):
            return {"slot": slot_id, "broken": True}
        return {
            "slot": slot_id,
            "level": data.get("level", STARTING_LEVEL),
            "credits": data.get("credits", STARTING_CREDITS),
            "pulls": data.get("pulls", 0),
            "owned": len(data.get("inventory", {})),
        }

    def _next_slot_id(self) -> int:
        used = set(self.list_slots())
        slot_id = 1
        while slot_id in used:
            slot_id += 1
        return slot_id

    def _active_slot_id(self) -> int | None:
        try:
            return int(self.active_slot_path.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            return None

    def _write_active_slot(self, slot_id: int) -> None:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        self.active_slot_path.write_text(str(slot_id), encoding="utf-8")

    def _ensure_initial_slot(self) -> None:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        if self.list_slots():
            return
        first_slot = self.slot_path(1)
        if self.legacy_save_path.exists():
            shutil.copyfile(self.legacy_save_path, first_slot)
        else:
            self.save_path = first_slot
            save = SaveGame()
            self.save(save)

    def load(self, slot_id: int | None = None) -> SaveGame:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        self._ensure_initial_slot()
        slots = self.list_slots()
        selected = slot_id or self._active_slot_id() or (slots[0] if slots else 1)
        self.slot_id = selected
        self.save_path = self.slot_path(selected)
        self._write_active_slot(selected)
        if not self.save_path.exists():
            save = SaveGame()
            self.save(save)
            return save

        with self.save_path.open("r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
        defaults = SaveGame()
        for key, value in asdict(defaults).items():
            data.setdefault(key, value)
        data = {key: data[key] for key in asdict(defaults)}
        return SaveGame(**data)

    def create_slot(self) -> tuple[int, SaveGame]:
        slot_id = self._next_slot_id()
        self.slot_id = slot_id
        self.save_path = self.slot_path(slot_id)
        self._write_active_slot(slot_id)
        save = SaveGame()
        self.save(save)
        return slot_id, save

    def delete_slot(self, slot_id: int) -> SaveGame:
        path = self.slot_path(slot_id)
        if path.exists():
            path.unlink()
        slots = self.list_slots()
        if not slots:
            _, save = self.create_slot()
            return save
        return self.load(slots[0])

    def save(self, save: SaveGame) -> None:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        with self.save_path.open("w", encoding="utf-8") as handle:
            json.dump(asdict(save), handle, indent=2)
