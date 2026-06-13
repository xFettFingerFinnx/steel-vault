import os
import sys
from pathlib import Path


APP_NAME = "Steel Vault"
if env_base_dir := os.environ.get("STEEL_VAULT_BASE_DIR"):
    BASE_DIR = Path(env_base_dir).resolve()
elif getattr(sys, "frozen", False):
    exe_dir = Path(sys.executable).resolve().parent
    project_dir = exe_dir.parent.parent
    if (project_dir / "assets").exists() and (project_dir / "data").exists() and (project_dir / "steel_vault").exists():
        BASE_DIR = project_dir
    else:
        BASE_DIR = exe_dir
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SAVE_DIR = BASE_DIR / "saves"
ASSET_DIR = BASE_DIR / "assets"
PIXEL_DIR = ASSET_DIR / "pixelart"
SOUND_DIR = ASSET_DIR / "sounds"
DB_PATH = DATA_DIR / "vehicles.sqlite3"
SAVE_PATH = SAVE_DIR / "savegame.json"
SPRITE_DIR = PIXEL_DIR / "vehicles"
FLAG_DIR = PIXEL_DIR / "flags"
CHEST_DIR = PIXEL_DIR / "chests"

STARTING_CREDITS = 750
STARTING_PREMIUM = 50
STARTING_LEVEL = 1
STARTING_XP = 0

RARITY_ORDER = [
    "Common",
    "Uncommon",
    "Rare",
    "Epic",
    "Legendary",
    "Mythic",
    "Classified",
    "Prototype",
]

RARITY_COLORS = {
    "Common": "#9aa4ad",
    "Uncommon": "#57c785",
    "Rare": "#45a3ff",
    "Epic": "#a16bff",
    "Legendary": "#f5b642",
    "Mythic": "#ff5f6d",
    "Classified": "#24f0d1",
    "Prototype": "#ffffff",
}

CLASS_ICONS = {
    "Kampfpanzer": "MBT",
    "Schützenpanzer": "IFV",
    "Transportfahrzeuge": "APC",
    "Artillerie": "ART",
    "Flugabwehr": "AA",
    "Kampfjets": "JET",
    "Bomber": "BMB",
    "Hubschrauber": "HEL",
    "Kriegsschiffe": "SHIP",
    "U-Boote": "SUB",
}
