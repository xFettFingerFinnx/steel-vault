from __future__ import annotations

import ctypes
import math
import random


def _enable_dpi_awareness() -> None:
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
        return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


_enable_dpi_awareness()

import tkinter as tk
import tkinter.font as tkfont
import traceback

from .assets import ensure_assets, flag_sprite_path, vehicle_sprite_path
from .config import APP_NAME, ASSET_DIR, BASE_DIR, CHEST_DIR, RARITY_COLORS, RARITY_ORDER
from .game import SteelVaultGame
from .models import Crate, Vehicle
from .sound import SoundBoard


BG = "#070a0d"
PANEL = "#111922"
PANEL_2 = "#17232d"
INK = "#e8f0f6"
MUTED = "#8f9ca6"
GOLD = "#f1b73f"
GREEN = "#73d38b"
RED = "#ff4d56"
CYAN = "#48dbe8"


TEXT = {
    "de": {
        "subtitle": "MILITÄR-RNG-SAMMLUNGSARCHIV",
        "start": "STARTEN",
        "continue": "WEITER",
        "settings": "EINSTELLUNGEN",
        "exit": "VERLASSEN",
        "menu": "MENÜ",
        "crates": "KISTEN",
        "garage": "MILITÄRARCHIV",
        "campaign": "KAMPAGNE",
        "shop": "LADEN",
        "help": "HILFE",
        "menu_hint": "Betritt den Vault. Militärarchiv, Missionen, Sammlungen und Hilfe findest du oben in der Leiste.",
        "first_hint": "Beim ersten Start beginnt das geführte Tutorial.",
        "progress_hint": "Tutorial-Fortschritt gespeichert: Schritt {step}/{total}.",
        "settings_title": "EINSTELLUNGEN",
        "audio": "AUDIO",
        "graphics": "GRAFIK",
        "sfx_desc": "Militärische UI-Klicks, Kistenhydraulik und Belohnungssounds.",
        "music_desc": "Hintergrundmusik: Steel Dawn Overdrive.",
        "volume": "MUSIKLAUTSTÄRKE",
        "display_desc": "Zwischen Fenster und Vollbild wechseln.",
        "language_desc": "Sprache der Benutzeroberfläche.",
        "fullscreen": "VOLLBILD",
        "language": "SPRACHE",
        "back_menu": "ZURÜCK ZUM MENÜ",
        "esc_hint": "ESC beendet den Vollbildmodus.",
        "open_crate": "KISTE ÖFFNEN",
        "sell_dupes": "DUPLIKATE VERKAUFEN",
        "sell_vehicle": "FAHRZEUG VERKAUFEN",
        "sell_all": "ALLE VERKAUFEN",
        "sell_value": "Verkaufswert",
        "real_price": "Echter Preis",
        "real_value": "Realwert",
        "search": "SUCHE",
        "empty_garage": "Noch keine Fahrzeuge im Besitz.",
        "field_manual": "FELDHANDBUCH",
        "tutorial_panel": "TAKTISCHES TUTORIAL",
        "finish": "ABSCHLIESSEN",
        "footer": "Animierte HD-Pixeloptik | SQLite-Fahrzeugdatenbank | JSON-Spielstand",
        "crate_inventory": "KISTENLAGER",
        "crate_chamber": "KISTENKAMMER",
        "locked_level": "GESPERRT L{level}",
        "level": "Level",
        "vault_roll": "KISTENROLLEN",
        "shop_title": "TAKTISCHER LADEN",
        "claim": "ABHOLEN",
        "buy_intel": "KAUFEN {cost} FP",
        "free": "GRATIS",
        "sale": "KAUF",
        "shop_note": "Forschungspunkte werden im Spiel über Versorgung, Missionen und Level-Belohnungen verdient.",
        "daily_supply": "TÄGLICHE VERSORGUNG",
        "daily_supply_desc": "Kostenlose taktische Unterstützung",
        "field_pack": "FELD-CREDITPAKET",
        "field_pack_desc": "Schnelle Finanzierung für Kisten",
        "armored_pack": "GEPANZERTES CREDITPAKET",
        "armored_pack_desc": "Bester Wert für längere Sitzungen",
        "prototype_budget": "PROTOTYP-BUDGET",
        "prototype_budget_desc": "Forschungsbudget mit hohem Risiko",
        "value": "Wert",
        "music": "MUSIK",
        "on": "AN",
        "off": "AUS",
        "fullscreen_state": "VOLLBILD: {state}",
        "music_state": "MUSIK: {state}",
        "sfx_state": "SFX: {state}",
        "lang_en": "ENGLISCH",
        "tutorial_gate": "Drücke im Menü START, um zuerst das Tutorial zu beginnen.",
        "tutorial_started": "Tutorial gestartet. Öffne deine erste Kiste.",
        "tutorial_resumed": "Tutorial-Fortschritt fortgesetzt.",
        "sfx_enabled": "Soundeffekte aktiviert.",
        "sfx_disabled": "Soundeffekte deaktiviert.",
        "music_enabled": "Musik aktiviert.",
        "music_disabled": "Musik deaktiviert.",
        "music_volume_msg": "Musiklautstärke: {volume}%",
        "fullscreen_enabled": "Vollbild aktiviert.",
        "fullscreen_disabled": "Vollbild deaktiviert.",
        "fullscreen_session_disabled": "Vollbild für diese Sitzung deaktiviert.",
        "tutorial_complete": "Tutorial abgeschlossen. Kisten freigeschaltet.",
        "sold_dupes": "{sold} Duplikate für {earned} Credits verkauft.",
        "no_dupes": "Keine Duplikate zum Verkaufen.",
        "system_online": "SYSTEM BEREIT",
        "loading": "LADE ARSENAL",
        "loading_detail": "Fahrzeuge, Flaggen und Systeme werden vorbereitet...",
        "splashes": [
            "45 Fahrzeuge im Archiv!",
            "Prototype bleibt geheim!",
            "Forschung treibt Prototypen!",
            "Komplette Länder geben Boni!",
            "Kisten lügen nicht!",
            "Fuhrpark wächst mit jedem Zug!",
        ],
        "save_created": "Spielstand erstellt.",
        "rare_reward": "SELTENER FUND",
        "saves": "SPIELSTÄNDE",
        "collections": "SAMMLUNGEN",
        "missions": "MISSIONEN",
        "achievements": "ERFOLGE",
        "statistics": "STATISTIKEN",
        "saves_title": "SPIELSTÄNDE",
        "slot": "SLOT {slot}",
        "slot_stats": "Level {level} | {credits} Credits | Fuhrpark {owned} | Züge {pulls}",
        "load_slot": "LADEN",
        "new_slot": "NEUER SLOT",
        "delete_slot": "LÖSCHEN",
        "active_slot": "AKTIV",
        "slot_loaded": "Slot {slot} geladen.",
        "slot_created": "Slot {slot} angelegt.",
        "slot_deleted": "Slot {slot} gelöscht.",
        "collections_title": "LÄNDER-SAMMLUNGEN",
        "missions_title": "TÄGLICHE MISSIONEN",
        "achievements_title": "ERFOLGE",
        "claim_reward": "BELOHNUNG",
        "claimed": "AKTIV",
        "mission_claimed": "ABGEHOLT",
        "upgrade_points": "Upgradepunkte: {points}",
        "statistics_title": "SPIELERSTATISTIKEN",
        "campaign_title": "KAMPAGNE",
        "campaign_deck": "3ER-KAMPFDECK",
        "campaign_enemy": "NÄCHSTER GEGNER",
        "campaign_power": "Kampfkraft",
        "campaign_fight": "ANGREIFEN",
        "campaign_clear": "DECK LEEREN",
        "campaign_need_cards": "Wähle genau 3 Fahrzeuge aus deinem Archiv.",
        "campaign_empty": "Du brauchst mindestens 3 Fahrzeuge im Archiv.",
        "hidden_vehicle": "NICHT ENTDECKT",
        "intel_report": "FORSCHUNGSBERICHT",
        "tutorial_steps": [
            ("Kisten & Ressourcen", "Kisten kosten Credits. Prototype-Kisten brauchen zusätzlich seltene PF, die vor allem aus Bosskämpfen und Meilensteinen kommen."),
            ("Forschungspunkte", "FP sind eine Kernressource: Kämpfe, Bosse, Missionen und Niederlagen geben FP für Labor, Teile und Fortschritt."),
            ("Militärarchiv", "Gezogene Fahrzeuge landen im Archiv. Dort siehst du Zustand, Module, Wert, Klasse, Flagge und Kampfwerte."),
            ("Kampfdeck", "Wähle drei kampffähige Fahrzeuge. Kämpfe geben Credits, FP, PF-Chancen und Fortschritt, nutzen Fahrzeuge aber ab."),
            ("Zustand & Reparatur", "Beschädigte Fahrzeuge kämpfen schwächer. Reparaturen verbrauchen Ersatzteile und Credits, stark beschädigte Fahrzeuge kosten mehr."),
            ("Labor & Waffenkisten", "Im Laden stellt das Labor Ersatzteile aus FP her. Waffenkisten enthalten Module statt Fahrzeuge."),
            ("Module", "Jedes Fahrzeug kann ein Modul tragen. Angriff, Verteidigung, Geschwindigkeit und Spezialboni zählen im Kampf."),
            ("Sammlungen & Missionen", "Missionen geben tägliche Ziele. Sammlungen und Meilensteine liefern Boni und halten den Fortschritt spürbar."),
            ("Game Over & Endgame", "Wenn keine kampffähigen Fahrzeuge und keine sinnvolle Credit-Quelle bleiben, scheitert die Kampagne. Das Endgame dreht sich um Prototype-Kisten."),
        ],
        "coach_steps": [
            ("1/8 ÖFFNE DEINE ERSTE KISTE", "Klicke unten auf KISTE ÖFFNEN. Das ist dein erster Fahrzeug-Zug."),
            ("2/8 BESUCHE DAS ARCHIV", "Klicke oben auf ARCHIV, um dein gezogenes Fahrzeug anzusehen."),
            ("3/8 PRÜFE EINE KARTE", "Klicke im Archiv auf eine Fahrzeugkarte. Achte auf Zustand, Werte und mögliche Module."),
            ("4/8 ÖFFNE DEN KAMPF", "Klicke oben auf KAMPF. Dort stellst du dein 3er-Deck zusammen."),
            ("5/8 ÖFFNE MISSIONEN", "Klicke oben auf MISSION. Dort findest du tägliche Ziele und Belohnungen."),
            ("6/8 NUTZE DEN LADEN", "Öffne LADEN. Dort findest du Versorgung, Labor, Ersatzteile und Waffenkisten."),
            ("7/8 SAMMLUNGEN ANSEHEN", "Öffne SAMMLUNG, um Länderfortschritt und permanente Boni zu prüfen."),
            ("8/8 ABSCHLIESSEN", "Tutorial abgeschlossen. Drücke ABSCHLIESSEN, dann landest du wieder im Menü."),
        ],
    },
    "en": {
        "subtitle": "MILITARY RNG COLLECTION ARCHIVE",
        "start": "START",
        "continue": "CONTINUE",
        "settings": "SETTINGS",
        "exit": "EXIT",
        "menu": "MENU",
        "crates": "CRATES",
        "garage": "GARAGE",
        "campaign": "CAMPAIGN",
        "shop": "SHOP",
        "help": "HELP",
        "menu_hint": "Enter the vault. Archive, Missions, Collections and Help are available in the top bar.",
        "first_hint": "First launch starts the guided tutorial.",
        "progress_hint": "Tutorial progress saved: step {step}/{total}.",
        "settings_title": "SETTINGS",
        "audio": "AUDIO",
        "graphics": "GRAPHICS",
        "sfx_desc": "Military UI clicks, crate hydraulics and reward sounds.",
        "music_desc": "Background music: Steel Dawn Overdrive.",
        "volume": "MUSIC VOLUME",
        "display_desc": "Switch between windowed and fullscreen mode.",
        "language_desc": "User interface language.",
        "fullscreen": "FULLSCREEN",
        "language": "LANGUAGE",
        "back_menu": "BACK TO MENU",
        "esc_hint": "ESC also leaves fullscreen.",
        "open_crate": "OPEN CRATE",
        "sell_dupes": "SELL DUPLICATES",
        "sell_vehicle": "SELL VEHICLE",
        "sell_all": "SELL ALL",
        "sell_value": "Sell value",
        "real_price": "Real price",
        "real_value": "Real value",
        "search": "SEARCH",
        "empty_garage": "No vehicles owned yet.",
        "field_manual": "FIELD MANUAL",
        "tutorial_panel": "TACTICAL TUTORIAL",
        "finish": "FINISH",
        "footer": "Animated HD-pixel presentation | SQLite vehicle database | JSON save system",
        "crate_inventory": "CRATE INVENTORY",
        "crate_chamber": "CRATE CHAMBER",
        "locked_level": "LOCKED L{level}",
        "level": "Level",
        "vault_roll": "VAULT ROLL",
        "shop_title": "TACTICAL SHOP",
        "claim": "CLAIM",
        "buy_intel": "BUY {cost} RP",
        "free": "FREE",
        "sale": "SALE",
        "shop_note": "Research points are earned in-game through supply drops, missions and level rewards.",
        "daily_supply": "DAILY SUPPLY DROP",
        "daily_supply_desc": "Free tactical grant",
        "field_pack": "FIELD CREDIT PACK",
        "field_pack_desc": "Fast crate funding",
        "armored_pack": "ARMORED CREDIT PACK",
        "armored_pack_desc": "Best value for long sessions",
        "prototype_budget": "PROTOTYPE BUDGET",
        "prototype_budget_desc": "High-risk research budget",
        "value": "Value",
        "music": "MUSIC",
        "on": "ON",
        "off": "OFF",
        "fullscreen_state": "FULLSCREEN: {state}",
        "music_state": "MUSIC: {state}",
        "sfx_state": "SFX: {state}",
        "lang_en": "ENGLISH",
        "tutorial_gate": "Press START in the menu to begin the tutorial first.",
        "tutorial_started": "Tutorial started. Open your first crate.",
        "tutorial_resumed": "Tutorial progress resumed.",
        "sfx_enabled": "Sound effects enabled.",
        "sfx_disabled": "Sound effects disabled.",
        "music_enabled": "Music enabled.",
        "music_disabled": "Music disabled.",
        "music_volume_msg": "Music volume: {volume}%",
        "fullscreen_enabled": "Fullscreen enabled.",
        "fullscreen_disabled": "Fullscreen disabled.",
        "fullscreen_session_disabled": "Fullscreen disabled for this session.",
        "tutorial_complete": "Tutorial complete. Crates unlocked.",
        "sold_dupes": "Sold {sold} duplicates for {earned} Credits.",
        "no_dupes": "No duplicates to sell.",
        "system_online": "SYSTEM ONLINE",
        "loading": "LOADING ARSENAL",
        "loading_detail": "Preparing vehicles, flags and systems...",
        "splashes": [
            "45 vehicles archived!",
            "Prototype stays classified!",
            "Research drives prototypes!",
            "Complete countries grant bonuses!",
            "Crates do not lie!",
            "Garage grows every pull!",
        ],
        "save_created": "Save created.",
        "rare_reward": "RARE ACQUISITION",
        "saves": "SAVES",
        "collections": "COLLECTIONS",
        "missions": "MISSIONS",
        "achievements": "ACHIEVEMENTS",
        "statistics": "STATS",
        "saves_title": "SAVE SLOTS",
        "slot": "SLOT {slot}",
        "slot_stats": "Level {level} | {credits} Credits | Garage {owned} | Pulls {pulls}",
        "load_slot": "LOAD",
        "new_slot": "NEW SLOT",
        "delete_slot": "DELETE",
        "active_slot": "ACTIVE",
        "slot_loaded": "Slot {slot} loaded.",
        "slot_created": "Slot {slot} created.",
        "slot_deleted": "Slot {slot} deleted.",
        "collections_title": "COUNTRY COLLECTIONS",
        "missions_title": "DAILY MISSIONS",
        "achievements_title": "ACHIEVEMENTS",
        "claim_reward": "CLAIM",
        "claimed": "ACTIVE",
        "mission_claimed": "CLAIMED",
        "upgrade_points": "Upgrade points: {points}",
        "statistics_title": "PLAYER STATISTICS",
        "campaign_title": "CAMPAIGN",
        "campaign_deck": "3-CARD BATTLE DECK",
        "campaign_enemy": "NEXT ENEMY",
        "campaign_power": "Power",
        "campaign_fight": "ATTACK",
        "campaign_clear": "CLEAR DECK",
        "campaign_need_cards": "Choose exactly 3 vehicles from your garage.",
        "campaign_empty": "You need at least 3 vehicles in your garage.",
        "hidden_vehicle": "UNDISCOVERED",
        "intel_report": "RESEARCH REPORT",
        "tutorial_steps": [
            ("Crates & Resources", "Crates cost Credits. Prototype crates also require rare PF, mainly from bosses and campaign milestones."),
            ("Research Points", "RP are a core resource: battles, bosses, missions and defeats grant RP for the lab, parts and progression."),
            ("Garage", "Pulled vehicles land in the garage. There you see condition, modules, value, class, flag and combat stats."),
            ("Battle Deck", "Choose three combat-ready vehicles. Battles grant Credits, RP, PF chances and progress, but wear vehicles down."),
            ("Condition & Repair", "Damaged vehicles fight weaker. Repairs consume spare parts and Credits; heavier damage costs more."),
            ("Lab & Weapon Crates", "In the shop, the lab crafts spare parts from RP. Weapon crates contain modules instead of vehicles."),
            ("Modules", "Each vehicle can equip one module. Attack, defense, speed and special bonuses count in combat."),
            ("Collections & Missions", "Missions give daily goals. Collections and milestones add bonuses and keep progress moving."),
            ("Game Over & Endgame", "If no combat-ready vehicles and no useful Credit source remain, the campaign fails. Endgame focuses on Prototype crates."),
        ],
        "coach_steps": [
            ("1/8 OPEN YOUR FIRST CRATE", "Click OPEN CRATE at the bottom. This is your first vehicle pull."),
            ("2/8 VISIT THE GARAGE", "Click GARAGE at the top to inspect your pulled vehicle."),
            ("3/8 INSPECT A CARD", "Click a vehicle card in the garage. Watch condition, stats and module slots."),
            ("4/8 OPEN BATTLE", "Click BATTLE at the top. This is where you build your 3-card deck."),
            ("5/8 OPEN MISSIONS", "Click MISSIONS at the top. Daily goals and rewards are available there."),
            ("6/8 USE THE SHOP", "Open SHOP. It contains supply, the lab, spare parts and weapon crates."),
            ("7/8 CHECK COLLECTIONS", "Open COLLECTIONS to inspect country progress and permanent bonuses."),
            ("8/8 FINISH", "Tutorial complete. Press FINISH to return to the menu."),
        ],
    },
}


class CanvasButton:
    def __init__(self, app, key: str, text: str, x: int, y: int, w: int, h: int, command, accent: bool = False):
        self.app = app
        self.key = key
        self.text = text
        self.bounds = (x, y, w, h)
        self.command = command
        self.accent = accent
        self.hover = 0.0
        self.enabled = True

    def contains(self, x: int, y: int) -> bool:
        bx, by, bw, bh = self.bounds
        return self.enabled and bx <= x <= bx + bw and by <= y <= by + bh

    def draw(self) -> None:
        if not self.text:
            return
        c = self.app.canvas
        x, y, w, h = self.bounds
        glow = int(self.hover * 18)
        fill = GOLD if self.accent else "#1d2b36"
        outline = "#ffe08a" if self.accent else "#405261"
        text = "#101418" if self.accent else INK
        if not self.enabled:
            fill = "#20262b"
            outline = "#353c42"
            text = "#6f7980"
        elif self.hover:
            fill = "#ffd36c" if self.accent else self.app.mix("#273a48", GOLD, min(0.72, 0.28 + self.hover * 0.44))
            outline = "#ffe08a" if self.accent else self.app.mix("#405261", GOLD, min(0.9, 0.35 + self.hover * 0.55))
            text = "#101418" if self.hover > 0.65 else INK

        if self.hover and self.enabled:
            c.create_rectangle(x - 4, y - 4, x + w + 4, y + h + 4, fill=self.app.mix("#19242d", outline, self.hover), outline="")
        self.app.rect(x + 4, y + 6, w, h, "#020304")
        self.app.rect(x, y, w, h, fill, outline, 2)
        c.create_line(x + 4, y + 4, x + w - 4, y + 4, fill=self.app.mix(fill, "#ffffff", 0.35), width=1)
        font_size = 10 if self.key.startswith("nav_") else 12
        c.create_text(x + w // 2, y + h // 2, text=self.text, fill=text, font=("Consolas", font_size, "bold"), width=w - 12)


class SteelVaultCanvasApp(tk.Tk):
    GAME_WIDTH = 1366
    GAME_HEIGHT = 768
    CHEST_SKINS = {
        "Standard Crate": "Standart",
        "NATO Crate": "Nato",
        "Warsaw Pact Crate": "Warsaw",
        "Air Force Crate": "Air Force",
        "Naval Crate": "Naval",
        "Cold War Crate": "Cold War",
        "Modern Warfare Crate": "Modern Warfare",
        "Prototype Crate": "Prototyp",
    }

    def __init__(self):
        super().__init__()
        self.tk.call("tk", "scaling", 4 / 3)
        self.title(APP_NAME)
        self.geometry(f"{self.GAME_WIDTH}x{self.GAME_HEIGHT}")
        self.minsize(1120, 700)
        self.configure(bg=BG)
        self.configure(cursor="none")
        self._set_window_icon()
        self.report_callback_exception = self._tk_exception

        self.game = SteelVaultGame()
        ensure_assets(list(self.game.vehicles.values()))
        self.sound = SoundBoard(
            enabled=self.game.save.sfx_enabled,
            music_enabled=self.game.save.music_enabled,
            music_volume=self.game.save.music_volume,
        )
        self.scene = "loading"
        self.slot_active = False
        self.buttons: list[CanvasButton] = []
        self.tick = 0
        self.message = self.t("system_online")
        self.selected_crate_index = 0
        self.selected_vehicle_id: int | None = None
        self.enlarged_vehicle_id: int | None = None
        self.last_vehicle: Vehicle | None = None
        self.opening = False
        self.open_frame = 0
        self.roll_items: list[Vehicle] = []
        self.roll_result_index = 0
        self.roll_done = False
        self.reward_reveal = False
        self.reward_frame = 0
        self.cinematic_sound_played = False
        self.flash = 0
        self.shake = 0
        self.particles = self._make_particles(85)
        self.fx_particles: list[dict] = []
        self.notifications: list[dict] = []
        self.images: dict[str, tk.PhotoImage] = {}
        self.search_text = ""
        self.filter_rarity = "All"
        self.filter_country = "All"
        self.selected_save_slot = self.game.save_manager.slot_id
        self.splash_index = random.randrange(len(self.t("splashes")))
        self.mouse_x = -1
        self.mouse_y = -1
        self.hovering_button = False
        self.cursor_hovering = False
        self.displayed_credits = float(self.game.save.credits)
        self.last_credit_total = self.game.save.credits
        self.credit_popups: list[dict] = []
        self.campaign_preview: dict | None = None
        self.campaign_battle: dict | None = None
        self.previous_scene_before_settings = "menu"
        self.fullscreen = self.game.save.fullscreen if self.game.save.fullscreen_configured else True
        self.render_scale = 1.0
        self.render_offset_x = 0
        self.render_offset_y = 0
        self.font_cache: dict[tuple[str, float], tkfont.Font] = {}

        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.configure(cursor="none")
        self.attributes("-fullscreen", self.fullscreen)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.bind("<Key>", self._on_key)
        self.protocol("WM_DELETE_WINDOW", self._quit_game)
        self.after(150, self._finish_loading)
        self.after(16, self._loop)
        self.after(1200, self._music_watchdog)

    def _set_window_icon(self) -> None:
        icon_path = ASSET_DIR / "icon" / "steel_vault_icon.png"
        ico_path = ASSET_DIR / "icon" / "steel_vault_icon.ico"
        try:
            if ico_path.exists():
                self.iconbitmap(default=str(ico_path))
            if icon_path.exists():
                self.window_icon = tk.PhotoImage(file=str(icon_path))
                self.iconphoto(True, self.window_icon)
        except tk.TclError:
            self.window_icon = None

    def _make_particles(self, count: int) -> list[dict]:
        return [
            {
                "x": random.randint(0, 1280),
                "y": random.randint(0, 780),
                "r": random.choice([1, 1, 2]),
                "s": random.uniform(0.15, 0.6),
                "a": random.uniform(0.25, 1.0),
            }
            for _ in range(count)
        ]

    def _preload_images(self) -> None:
        for vehicle in self.game.vehicles.values():
            self._image_cache(vehicle_sprite_path(vehicle))
            self._image_cache(flag_sprite_path(vehicle.country))

    def _finish_loading(self) -> None:
        self._preload_images()
        self.scene = "menu"
        self.message = self.t("system_online")
        if self.game.daily_bonus_message:
            self._push_notification("TAGESBERICHT", self.game.daily_bonus_message, GOLD)

    def t(self, key: str, **kwargs) -> str:
        language = self.game.save.language if self.game.save.language in TEXT else "de"
        value = TEXT[language].get(key, TEXT["en"].get(key, key))
        return value.format(**kwargs) if kwargs else value

    def _format_real_price(self, amount: int) -> str:
        language = self.game.save.language if self.game.save.language in TEXT else "de"
        if amount >= 1_000_000_000:
            value = amount / 1_000_000_000
            number = f"{value:.1f}".rstrip("0").rstrip(".")
            suffix = "Mrd." if language == "de" else "B"
        elif amount >= 1_000_000:
            value = amount / 1_000_000
            number = f"{value:.1f}".rstrip("0").rstrip(".")
            suffix = "Mio." if language == "de" else "M"
        else:
            return f"${amount:,}".replace(",", ".")
        if language == "de":
            number = number.replace(".", ",")
            return f"${number} {suffix}"
        return f"${number}{suffix}"

    def _crate_label(self, crate: Crate) -> str:
        if self.game.save.language != "de":
            return crate.name
        return crate.name.replace(" Crate", "-Kiste")

    def _is_cinematic_reward(self) -> bool:
        if not self.last_vehicle or self.last_vehicle.rarity not in RARITY_ORDER:
            return False
        return RARITY_ORDER.index(self.last_vehicle.rarity) >= RARITY_ORDER.index("Epic")

    def _save_settings(self) -> None:
        self.game.save.sfx_enabled = self.sound.enabled
        self.game.save.music_enabled = self.sound.music_enabled
        self.game.save.music_volume = self.sound.music_volume
        self.game.save_manager.save(self.game.save)

    def _save_fullscreen_setting(self) -> None:
        self.game.save.fullscreen = self.fullscreen
        self.game.save.fullscreen_configured = True
        self.game.save_manager.save(self.game.save)

    def _loop(self) -> None:
        self.tick += 1
        self._animate()
        self._draw()
        self.after(16, self._loop)

    def _music_watchdog(self) -> None:
        if self.sound.music_enabled and not self.sound.music_paused and self.sound.music_status() != "playing":
            self.sound.start_music()
        self.after(1200, self._music_watchdog)

    def _animate(self) -> None:
        w = max(1, self._screen_width())
        h = max(1, self._screen_height())
        for particle in self.particles:
            particle["y"] -= particle["s"]
            particle["x"] += math.sin((self.tick + particle["y"]) / 70) * 0.12
            if particle["y"] < -5:
                particle["y"] = h + random.randint(0, 60)
                particle["x"] = random.randint(0, w)
        for button in self.buttons:
            target = 1.0 if getattr(button, "_is_hover", False) else 0.0
            button.hover += (target - button.hover) * 0.25
        credit_target = self.game.save.credits
        if credit_target != self.last_credit_total:
            delta = credit_target - self.last_credit_total
            if delta > 0:
                self.credit_popups.append({"amount": delta, "age": 0, "life": 70})
            self.last_credit_total = credit_target
        credit_diff = credit_target - self.displayed_credits
        if abs(credit_diff) < 1:
            self.displayed_credits = float(credit_target)
        else:
            step = max(1, int(abs(credit_diff) * 0.18))
            self.displayed_credits += step if credit_diff > 0 else -step
        for popup in list(self.credit_popups):
            popup["age"] += 1
            popup["life"] -= 1
            if popup["life"] <= 0:
                self.credit_popups.remove(popup)
        if self.campaign_preview:
            self.campaign_preview["frame"] += 1
        if self.campaign_battle and not self.campaign_battle.get("finished"):
            self.campaign_battle["frame"] += 1
            if self.campaign_battle["frame"] in self.campaign_battle.get("sfx_frames", set()):
                self.sound.play_battle_sfx("crit" if self.campaign_battle.get("enemy", {}).get("boss") else "hit")
            if self.campaign_battle["frame"] >= self.campaign_battle["duration"]:
                self.game.apply_campaign_result(self.campaign_battle["result"])
                self.campaign_battle["finished"] = True
                self.campaign_battle["finish_frame"] = 0
                self.message = self.campaign_battle["message"]
                self.sound.stop_battle_music()
                if self.campaign_battle["result"].get("won"):
                    self._push_notification("KAMPAGNE GEWONNEN", self.campaign_battle["message"], GREEN)
                    self.sound.play_battle_sfx("victory")
                else:
                    self.sound.play_battle_sfx("defeat")
                    self.sound.play_error()
        elif self.campaign_battle and self.campaign_battle.get("finished"):
            self.campaign_battle["finish_frame"] = self.campaign_battle.get("finish_frame", 0) + 1
            if self.campaign_battle["result"].get("won") and self.campaign_battle["finish_frame"] % 14 == 0 and self.campaign_battle["finish_frame"] < 120:
                self.sound.play_battle_sfx("reward")
        if self.flash:
            self.flash = max(0, self.flash - 16)
        if self.shake:
            self.shake = max(0, self.shake - 1)
        for p in list(self.fx_particles):
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += p.get("g", 0)
            p["life"] -= 1
            if p["life"] <= 0:
                self.fx_particles.remove(p)
        if self.opening:
            self.open_frame += 1
            if self.open_frame in (18, 42, 70, 96):
                self._spawn_crate_fx()
            if self.open_frame == 104:
                self.flash = 72
                self.shake = 12
                self._spawn_reward_fx()
                self.roll_done = True
                self.opening = False
                self.reward_reveal = True
                self.reward_frame = 0
                self.cinematic_sound_played = False
        if self.reward_reveal:
            self.reward_frame += 1
            if self._is_cinematic_reward() and not self.cinematic_sound_played and self.reward_frame >= 8:
                self.sound.play_rare()
                self.cinematic_sound_played = True

    def _draw(self) -> None:
        actual_w = max(1, tk.Canvas.winfo_width(self.canvas))
        actual_h = max(1, tk.Canvas.winfo_height(self.canvas))
        self.render_scale = max(0.1, min(actual_w / self.GAME_WIDTH, actual_h / self.GAME_HEIGHT))
        self.render_offset_x = int((actual_w - self.GAME_WIDTH * self.render_scale) / 2)
        self.render_offset_y = int((actual_h - self.GAME_HEIGHT * self.render_scale) / 2)
        self.canvas.delete("all")
        ox = random.randint(-self.shake, self.shake) if self.shake else 0
        oy = random.randint(-self.shake, self.shake) if self.shake else 0
        self.canvas.move("all", ox, oy)
        self._draw_background()
        self.buttons = []
        if self.scene == "loading":
            self._draw_loading()
        elif self.scene == "menu":
            self._draw_menu()
        elif self.scene == "crates":
            self._draw_crates()
        elif self.scene == "garage":
            self._draw_garage()
        elif self.scene == "campaign":
            if self.game.save.game_over:
                self._draw_game_over()
            elif self.campaign_preview:
                self._draw_campaign_preview()
            elif self.campaign_battle:
                self._draw_campaign_arena()
            else:
                self._draw_campaign()
        elif self.scene == "shop":
            self._draw_shop()
        elif self.scene == "tutorial":
            self._draw_tutorial()
        elif self.scene == "settings":
            self._draw_settings()
        elif self.scene == "saves":
            self._draw_saves()
        elif self.scene == "collections":
            self._draw_collections()
        elif self.scene == "missions":
            self._draw_missions()
        elif self.scene == "achievements":
            self._draw_achievements()
        elif self.scene == "statistics":
            self._draw_statistics()
        cinematic_reward = self.reward_reveal and self._is_cinematic_reward()
        if self.game.tutorial_running() and self.scene not in {"menu", "loading", "saves", "settings"} and not cinematic_reward and not self.enlarged_vehicle_id:
            self._draw_tutorial_coach()
        self._draw_fx_particles()
        arena_active = self.scene == "campaign" and (self.campaign_battle is not None or self.campaign_preview is not None)
        if not cinematic_reward and not arena_active and self.scene not in {"loading", "menu", "saves", "settings"} and not self.enlarged_vehicle_id:
            self._draw_top_bar()
        for button in self.buttons:
            button._is_hover = button.contains(self.mouse_x, self.mouse_y)
            button.draw()
        self.hovering_button = any(button.contains(self.mouse_x, self.mouse_y) for button in self.buttons)
        if self.flash:
            alpha = min(0.36, self.flash / 255)
            flash_color = self._reward_effect_color(self.last_vehicle.rarity if self.last_vehicle else "Rare")
            self.canvas.create_rectangle(0, 0, self._screen_width(), self._screen_height(), fill=self.mix(BG, flash_color, alpha), outline="")
        self._draw_notifications()
        self._draw_cursor()
        self._scale_rendered_scene()

    def _screen_width(self) -> int:
        return self.GAME_WIDTH

    def _screen_height(self) -> int:
        return self.GAME_HEIGHT

    def _to_game_coords(self, x: int, y: int) -> tuple[int, int]:
        return (
            int((x - self.render_offset_x) / self.render_scale),
            int((y - self.render_offset_y) / self.render_scale),
        )

    def _scale_rendered_scene(self) -> None:
        scale = self.render_scale
        self.canvas.scale("all", 0, 0, scale, scale)
        if self.render_offset_x or self.render_offset_y:
            self.canvas.move("all", self.render_offset_x, self.render_offset_y)
        self._scale_text_items(scale)
        self._scale_stroke_widths(scale)
        self._mask_letterbox_edges()

    def _mask_letterbox_edges(self) -> None:
        actual_w = max(1, tk.Canvas.winfo_width(self.canvas))
        actual_h = max(1, tk.Canvas.winfo_height(self.canvas))
        scene_w = int(round(self.GAME_WIDTH * self.render_scale))
        scene_h = int(round(self.GAME_HEIGHT * self.render_scale))
        left = self.render_offset_x
        top = self.render_offset_y
        right = left + scene_w
        bottom = top + scene_h
        if left > 0:
            self.canvas.create_rectangle(0, 0, left + 1, actual_h, fill=BG, outline="")
        if right < actual_w:
            self.canvas.create_rectangle(right - 1, 0, actual_w, actual_h, fill=BG, outline="")
        if top > 0:
            self.canvas.create_rectangle(0, 0, actual_w, top + 1, fill=BG, outline="")
        if bottom < actual_h:
            self.canvas.create_rectangle(0, bottom - 1, actual_w, actual_h, fill=BG, outline="")

    def _scale_text_items(self, scale: float) -> None:
        for item in self.canvas.find_all():
            if self.canvas.type(item) != "text":
                continue
            font = self.canvas.itemcget(item, "font")
            cache_key = (font, round(scale, 3))
            scaled_font = self.font_cache.get(cache_key)
            if scaled_font is None:
                source = tkfont.Font(font=font)
                size = max(1, int(round(abs(source.cget("size")) * scale)))
                scaled_font = tkfont.Font(
                    family=source.cget("family"),
                    size=size,
                    weight=source.cget("weight"),
                    slant=source.cget("slant"),
                )
                self.font_cache[cache_key] = scaled_font
            self.canvas.itemconfigure(item, font=scaled_font)
            width = self.canvas.itemcget(item, "width")
            if width:
                try:
                    self.canvas.itemconfigure(item, width=int(float(width) * scale))
                except tk.TclError:
                    pass

    def _scale_stroke_widths(self, scale: float) -> None:
        for item in self.canvas.find_all():
            if self.canvas.type(item) not in {"line", "rectangle", "oval", "polygon"}:
                continue
            try:
                width = float(self.canvas.itemcget(item, "width") or 1)
                self.canvas.itemconfigure(item, width=max(1, int(round(width * scale))))
            except tk.TclError:
                pass

    def _draw_cursor(self) -> None:
        if self.mouse_x < 0 or self.mouse_y < 0:
            return
        self.canvas.delete("custom_cursor")
        self._paint_cursor(self.mouse_x, self.mouse_y, self.hovering_button)

    def _paint_cursor(self, x: int, y: int, hovering: bool) -> None:
        color = "#7ff8ff" if hovering else "#d8f6ff"
        pulse = (math.sin(self.tick / 5) + 1) / 2
        ring = self.mix(color, "#ffffff", pulse * 0.35)
        radius = 13 if hovering else 10
        shadow = "#041014"
        tag = "custom_cursor"
        self.canvas.create_oval(x - radius - 2, y - radius - 2, x + radius + 2, y + radius + 2, outline=shadow, width=2, tags=tag)
        self.canvas.create_line(x - 24, y + 1, x - 7, y + 1, fill=shadow, width=3, tags=tag)
        self.canvas.create_line(x + 7, y + 1, x + 24, y + 1, fill=shadow, width=3, tags=tag)
        self.canvas.create_line(x + 1, y - 24, x + 1, y - 7, fill=shadow, width=3, tags=tag)
        self.canvas.create_line(x + 1, y + 7, x + 1, y + 24, fill=shadow, width=3, tags=tag)
        self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius, outline=ring, width=2, tags=tag)
        self.canvas.create_line(x - 22, y, x - 7, y, fill=ring, width=2, tags=tag)
        self.canvas.create_line(x + 7, y, x + 22, y, fill=ring, width=2, tags=tag)
        self.canvas.create_line(x, y - 22, x, y - 7, fill=ring, width=2, tags=tag)
        self.canvas.create_line(x, y + 7, x, y + 22, fill=ring, width=2, tags=tag)
        self.canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill=ring, outline="", tags=tag)
        if hovering:
            self.canvas.create_oval(x - 18, y - 18, x + 18, y + 18, outline=self.mix(ring, GOLD, 0.5), width=1, tags=tag)
        self.cursor_hovering = hovering
        self.canvas.tag_raise(tag)

    def _draw_loading(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        pulse = (math.sin(self.tick / 16) + 1) / 2
        self.canvas.create_text(w // 2, h // 2 - 92, text="STEEL VAULT", fill=self.mix(GOLD, "#ffffff", pulse * 0.25), font=("Consolas", 44, "bold"))
        self.canvas.create_text(w // 2, h // 2 - 34, text=self.t("loading"), fill=INK, font=("Consolas", 18, "bold"))
        self.canvas.create_text(w // 2, h // 2 + 2, text=self.t("loading_detail"), fill=MUTED, font=("Consolas", 11, "bold"))
        bar_w = min(420, w - 180)
        x = w // 2 - bar_w // 2
        y = h // 2 + 54
        self.rect(x, y, bar_w, 14, "#070b0e", "#344650", 1)
        fill_w = int(bar_w * (0.18 + 0.82 * pulse))
        self.rect(x + 1, y + 1, fill_w - 2, 12, GOLD)
        self.canvas.create_text(w // 2, y + 42, text="INITIALISIERE CACHE", fill="#657784", font=("Consolas", 9, "bold"))

    def _draw_background(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self.canvas.create_rectangle(0, 0, w, h, fill=BG, outline="")
        for i in range(0, h, 5):
            shade = 9 + int(18 * i / max(1, h))
            self.canvas.create_rectangle(0, i, w, i + 5, fill=f"#{shade:02x}{shade + 4:02x}{shade + 8:02x}", outline="")
        for x in range(-120, w + 120, 80):
            drift = int(math.sin((self.tick + x) / 80) * 12)
            self.canvas.create_line(x + drift, 0, x - 220 + drift, h, fill="#101820", width=1)
        radar_x = w - 170
        radar_y = h - 170
        self.canvas.create_oval(radar_x - 92, radar_y - 92, radar_x + 92, radar_y + 92, outline="#14313a", width=1)
        self.canvas.create_oval(radar_x - 52, radar_y - 52, radar_x + 52, radar_y + 52, outline="#173943", width=1)
        angle = self.tick / 34
        self.canvas.create_line(radar_x, radar_y, radar_x + math.cos(angle) * 92, radar_y + math.sin(angle) * 92, fill="#2ed6c9", width=2)
        scan_y = int((self.tick * 1.8) % max(1, h))
        self.canvas.create_rectangle(0, scan_y, w, scan_y + 2, fill="#17333a", outline="")
        glow = int(26 + 12 * (math.sin(self.tick / 40) + 1))
        self.canvas.create_oval(w // 2 - 360, h // 2 - 220, w // 2 + 360, h // 2 + 220, outline=f"#0b{glow:02x}{glow + 8:02x}", width=1)
        for particle in self.particles:
            color = self.mix("#435b62", "#f3d083", particle["a"] * 0.35)
            self.canvas.create_rectangle(particle["x"], particle["y"], particle["x"] + particle["r"], particle["y"] + particle["r"], fill=color, outline="")
        self.canvas.create_rectangle(0, h - 110, w, h, fill="#080c0f", outline="")
        for x in range(0, w, 46):
            self.canvas.create_rectangle(x, h - 86, x + 28, h - 84, fill="#18232b", outline="")

    def _draw_top_bar(self) -> None:
        w = self._screen_width()
        self.rect(22, 18, w - 44, 112, "#0d141b", "#2f414e", 2)
        if not self.slot_active or self.scene in {"menu", "saves"}:
            return
        owned, total = self.game.collection_count()
        xp_need = self.game.xp_needed()
        shown_credits = int(round(self.displayed_credits))
        stats = [
            ("CREDITS", f"{shown_credits:,}".replace(",", "."), 150, GOLD, True),
            ("FP", str(self.game.save.premium), 72, CYAN, False),
            ("PF", str(self.game.save.prototype_fragments), 64, RED, False),
            ("TEILE", str(self.game.save.spare_parts), 82, GREEN, False),
            ("LEVEL", str(self.game.save.level), 72, GREEN, False),
            ("XP", f"{self.game.save.xp}/{xp_need}", 118, GOLD, False),
            ("ARCHIV", f"{owned}/{total}", 96, INK, False),
        ]
        gap = 7
        total_w = sum(item[2] for item in stats) + gap * (len(stats) - 1)
        x = max(34, w - total_w - 34)
        credit_x = x
        hovered_tip: tuple[str, int, int] | None = None
        for label, value, chip_w, color, emphasis in stats:
            self._status_chip(x, 84, chip_w, label, value, color, emphasis)
            if x <= self.mouse_x <= x + chip_w and 84 <= self.mouse_y <= 112:
                hovered_tip = (self._hud_tooltip(label), x + chip_w // 2, 118)
            x += chip_w + gap
        self._draw_credit_popups(credit_x, 84, stats[0][2])
        if hovered_tip:
            text, tip_x, tip_y = hovered_tip
            self._draw_tooltip(text, tip_x, tip_y)

    def _status_chip(self, x: int, y: int, w: int, label: str, value: str, color: str, emphasis: bool = False) -> None:
        fill = "#211807" if emphasis else "#111b24"
        self.rect(x, y, w, 28, fill, color if emphasis else "#344650", 1)
        self.canvas.create_text(x + 10, y + 8, anchor="w", text=label, fill=color, font=("Consolas", 7, "bold"), width=w - 18)
        self.canvas.create_text(x + 10, y + 20, anchor="w", text=value, fill=INK, font=("Consolas", 11 if emphasis else 9, "bold"), width=w - 18)

    def _hud_tooltip(self, label: str) -> str:
        if self.game.save.language == "en":
            tips = {
                "CREDITS": "Credits: used to open crates, repair vehicles and buy weapon crates.",
                "FP": "Research Points: earned from battles, bosses and missions; used in the lab.",
                "PF": "Prototype Fragments: rare endgame currency for Prototype crates.",
                "TEILE": "Spare Parts: required for vehicle repairs.",
                "LEVEL": "Level: unlocks stronger crates and later progression.",
                "XP": "XP: fills through crates and battles until the next level.",
                "ARCHIV": "Garage: discovered vehicles compared to the full database.",
            }
        else:
            tips = {
                "CREDITS": "Credits: für Kisten, Reparaturen und Waffenkisten.",
                "FP": "Forschungspunkte: aus Kämpfen, Bossen und Missionen; wichtig fürs Labor.",
                "PF": "Prototype-Fragmente: seltene Endgame-Währung für Prototype-Kisten.",
                "TEILE": "Ersatzteile: werden für Fahrzeug-Reparaturen verbraucht.",
                "LEVEL": "Level: schaltet stärkere Kisten und späteren Fortschritt frei.",
                "XP": "XP: füllt sich durch Kisten und Kämpfe bis zum nächsten Level.",
                "ARCHIV": "Archiv: entdeckte Fahrzeuge im Vergleich zur gesamten Datenbank.",
            }
        return tips.get(label, label)

    def _draw_tooltip(self, text: str, x: int, y: int) -> None:
        w = self._screen_width()
        max_w = 330
        x = max(24 + max_w // 2, min(w - 24 - max_w // 2, x))
        text_id = self.canvas.create_text(x, y + 18, text=text, fill=INK, font=("Consolas", 9, "bold"), width=max_w - 24, justify="center")
        bbox = self.canvas.bbox(text_id)
        if not bbox:
            return
        pad = 10
        x1, y1, x2, y2 = bbox
        rect_id = self.canvas.create_rectangle(x1 - pad, y1 - pad, x2 + pad, y2 + pad, fill="#091017", outline=GOLD, width=1)
        self.canvas.tag_raise(text_id, rect_id)

    def _draw_credit_popups(self, x: int, y: int, w: int) -> None:
        for index, popup in enumerate(self.credit_popups[-3:]):
            age = popup["age"]
            rise = min(24, age // 2)
            fade = max(0.0, min(1.0, popup["life"] / 35))
            color = self.mix("#4b3210", GOLD, fade)
            text = f"+{popup['amount']:,} CR".replace(",", ".")
            self.canvas.create_text(x + w - 8, y - 6 - rise - index * 16, anchor="e", text=text, fill=color, font=("Consolas", 10, "bold"))

    def _push_notification(self, title: str, body: str, color: str = GOLD) -> None:
        self.notifications.append({"title": title, "body": body, "color": color, "life": 210, "age": 0})
        self.sound.play_sell()

    def _draw_notifications(self) -> None:
        w = self._screen_width()
        for index, note in enumerate(list(self.notifications)):
            note["age"] += 1
            note["life"] -= 1
            if note["life"] <= 0:
                self.notifications.remove(note)
                continue
            slide = min(1.0, note["age"] / 22)
            x = int(w - 366 + (1 - slide) * 390)
            y = 96 + index * 82
            pulse = (math.sin(self.tick / 6) + 1) / 2
            color = self.mix(note["color"], "#ffffff", pulse * 0.22)
            self.rect(x + 6, y + 8, 320, 66, "#020304")
            self.rect(x, y, 320, 66, "#121d26", color, 2)
            self.canvas.create_text(x + 18, y + 20, anchor="w", text=note["title"], fill=color, font=("Consolas", 12, "bold"))
            self.canvas.create_text(x + 18, y + 45, anchor="w", text=note["body"], fill=INK, font=("Consolas", 10, "bold"), width=286)

    def _draw_menu(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        pulse = (math.sin(self.tick / 28) + 1) / 2
        title_y = 118
        self.canvas.create_text(w // 2 + 4, title_y + 5, text="STEEL VAULT", fill="#000000", font=("Consolas", 54, "bold"))
        self.canvas.create_text(w // 2, title_y, text="STEEL VAULT", fill=self.mix(GOLD, "#ffffff", pulse * 0.35), font=("Consolas", 54, "bold"))
        self.canvas.create_text(w // 2, title_y + 52, text=self.t("subtitle"), fill="#9fb0bd", font=("Consolas", 14, "bold"))
        start_action = lambda: self._set_scene("saves")
        start_label = self.t("start")
        helper_text = self.t("menu_hint")
        if self.game.tutorial_running():
            start_action = self._continue_tutorial
            start_label = self.t("continue")
        elif not self.game.save.tutorial_done:
            start_action = self._start_tutorial
            helper_text = self.t("first_hint")

        splashes = self.t("splashes")
        splash = splashes[self.splash_index % len(splashes)]
        self.canvas.create_text(w // 2 + 314, 106, text=splash, fill="#000000", font=("Consolas", 15, "bold"), angle=-12)
        self.canvas.create_text(w // 2 + 310, 102, text=splash, fill=GOLD, font=("Consolas", 15, "bold"), angle=-12)

        content_y = max(230, min(292, h // 2 - 86))
        crate_w = min(330, max(280, w // 4))
        crate_x = w // 2 - crate_w - 92
        self._draw_crate_skin(None, crate_x, content_y + 18, crate_w, 165, opening=0, fallback_color=GOLD)

        menu_x = w // 2 + 70
        button_w = min(300, max(250, w // 4))
        self.rect(menu_x - 24, content_y - 12, button_w + 48, 284, "#0b1117", "#2f414e", 1)
        self.canvas.create_text(menu_x, content_y + 12, anchor="w", text=helper_text, fill=GOLD, font=("Consolas", 10, "bold"), width=button_w)
        self._add_button("start", start_label, menu_x, content_y + 54, button_w, 56, start_action, True)
        self._add_button("saves", self.t("saves"), menu_x, content_y + 124, button_w, 44, lambda: self._set_scene("saves"))
        self._add_button("settings", self.t("settings"), menu_x, content_y + 178, button_w, 44, lambda: self._set_scene("settings"))
        self._add_button("exit", self.t("exit"), menu_x, content_y + 232, button_w, 44, self._quit_game)
        self.canvas.create_text(w // 2, h - 30, text=self.t("footer"), fill="#5f707b", font=("Consolas", 10))

    def _draw_saves(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._panel(104, 116, w - 208, h - 176, self.t("saves_title"))

        slots = self.game.save_manager.list_slots()
        if slots and self.selected_save_slot not in slots:
            self.selected_save_slot = slots[0]

        left = 150
        top = 178
        row_w = min(620, w - 420)
        for index, slot_id in enumerate(slots[:8]):
            y = top + index * 62
            summary = self.game.save_manager.slot_summary(slot_id)
            active = slot_id == self.game.save_manager.slot_id
            selected = slot_id == self.selected_save_slot
            outline = GOLD if selected else ("#5f7f8f" if active else "#344650")
            self.rect(left, y, row_w, 48, "#14202a", outline, 2 if selected else 1)
            title = self.t("slot", slot=slot_id)
            if active:
                title = f"{title}  {self.t('active_slot')}"
            self.canvas.create_text(left + 16, y + 15, anchor="w", text=title, fill=GOLD if active else INK, font=("Consolas", 12, "bold"))
            stats = self.t(
                "slot_stats",
                level=summary.get("level", 1),
                credits=f"{summary.get('credits', 0):,}".replace(",", "."),
                owned=summary.get("owned", 0),
                pulls=summary.get("pulls", 0),
            )
            self.canvas.create_text(left + 16, y + 34, anchor="w", text=stats, fill=MUTED, font=("Consolas", 10, "bold"))
            self._add_button(f"save_slot_{slot_id}", "", left, y, row_w, 48, lambda sid=slot_id: self._select_save_slot(sid))

        side_x = left + row_w + 42
        self.rect(side_x - 18, top - 4, 260, 244, "#0e151b", "#334650", 1)
        self._add_button("load_slot", self.t("load_slot"), side_x, top + 20, 220, 46, self._load_selected_slot, True)
        self._add_button("new_slot", self.t("new_slot"), side_x, top + 86, 220, 46, self._create_save_slot)
        self._add_button("delete_slot", self.t("delete_slot"), side_x, top + 152, 220, 46, self._delete_selected_slot)
        self._add_button("saves_back", self.t("back_menu"), w // 2 - 150, h - 106, 300, 48, lambda: self._set_scene("menu"), True)

    def _draw_collections(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        self._panel(44, 96, w - 88, h - 132, self.t("collections_title"))
        items = [
            {"type": "country", "key": item["country"], "label": item["country"], "owned": item["owned"], "total": item["total"], "complete": item["complete"], "claimed": item["claimed"], "reward": item["reward"]}
            for item in self.game.country_collections()
        ] + [
            {"type": "class", "key": item["class"], "label": f"Klasse: {item['class']}", "owned": item["owned"], "total": item["total"], "complete": item["complete"], "claimed": item["claimed"], "reward": item["reward"]}
            for item in self.game.class_collections()
        ]
        cols = 2
        card_w = (w - 160) // cols
        for index, item in enumerate(items[:12]):
            x = 76 + (index % cols) * (card_w + 20)
            y = 150 + (index // cols) * 86
            color = GOLD if item["complete"] else "#405261"
            self.rect(x, y, card_w, 66, "#121d26", color, 2 if item["complete"] else 1)
            pct = item["owned"] / max(1, item["total"])
            text_w = max(180, card_w - 220)
            self.canvas.create_text(x + 16, y + 18, anchor="w", text=f"{item['label']}  {item['owned']}/{item['total']}", fill=INK, font=("Consolas", 12, "bold"), width=text_w)
            self.canvas.create_text(x + 16, y + 42, anchor="w", text=item["reward"], fill=GOLD if item["complete"] else MUTED, font=("Consolas", 9, "bold"), width=text_w)
            self._bar(x + card_w - 170, y + 28, 130, 9, pct, color)
            if item["complete"] and not item["claimed"]:
                self._add_button(f"claim_collection_{index}", self.t("claim_reward"), x + card_w - 140, y + 14, 116, 38, lambda i=item: self._claim_collection_reward(i), True)
            elif item["claimed"]:
                self.canvas.create_text(x + card_w - 82, y + 48, text=self.t("claimed"), fill=GREEN, font=("Consolas", 9, "bold"))

    def _draw_missions(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self.game.ensure_daily_missions()
        self._nav_buttons()
        self._panel(104, 116, w - 208, h - 176, self.t("missions_title"))
        for index, mission in enumerate(self.game.save.missions):
            x = 154
            y = 176 + index * 118
            goal = max(1, mission.get("goal", 1))
            progress = min(goal, mission.get("progress", 0))
            complete = progress >= goal
            claimed = mission.get("claimed", False)
            color = GREEN if complete else GOLD
            self.rect(x, y, w - 308, 86, "#121d26", color if complete else "#405261", 2 if complete else 1)
            self.canvas.create_text(x + 22, y + 22, anchor="w", text=mission["title"], fill=INK, font=("Consolas", 13, "bold"), width=360)
            reward = f"+{mission.get('credits', 0)} Credits"
            if mission.get("intel", 0):
                reward += f"  +{mission['intel']} FP"
            self.canvas.create_text(x + 22, y + 50, anchor="w", text=reward, fill=GOLD, font=("Consolas", 11, "bold"))
            self._bar(x + 260, y + 46, 260, 11, progress / goal, color)
            self.canvas.create_text(x + 536, y + 51, anchor="w", text=f"{progress}/{goal}", fill=MUTED, font=("Consolas", 10, "bold"))
            if complete and not claimed:
                self._add_button(f"claim_mission_{index}", self.t("claim_reward"), w - 300, y + 22, 150, 42, lambda mid=mission["id"]: self._claim_mission(mid), True)
            elif claimed:
                self.canvas.create_text(w - 225, y + 44, text=self.t("mission_claimed"), fill=GREEN, font=("Consolas", 11, "bold"))

    def _draw_achievements(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        self._panel(104, 116, w - 208, h - 176, self.t("achievements_title"))
        for index, item in enumerate(self.game.achievement_items()):
            x = 154
            y = 176 + index * 92
            complete = item["progress"] >= item["goal"]
            color = GREEN if item["claimed"] else (GOLD if complete else "#405261")
            self.rect(x, y, w - 308, 66, "#121d26", color, 2 if complete else 1)
            self.canvas.create_text(x + 18, y + 18, anchor="w", text=item["title"], fill=INK, font=("Consolas", 13, "bold"))
            self.canvas.create_text(x + 18, y + 42, anchor="w", text=item["desc"], fill=MUTED, font=("Consolas", 10, "bold"))
            self._bar(w - 390, y + 28, 180, 10, item["progress"] / max(1, item["goal"]), color)
            self.canvas.create_text(w - 190, y + 33, anchor="w", text=f"{item['progress']}/{item['goal']}", fill=GOLD, font=("Consolas", 10, "bold"))
            if item["claimed"]:
                self.canvas.create_text(w - 250, y + 52, text=self.t("mission_claimed"), fill=GREEN, font=("Consolas", 9, "bold"))

    def _draw_statistics(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        self._panel(104, 116, w - 208, h - 176, self.t("statistics_title"))
        stats = self.game.player_statistics()
        rows = [
            ("Aktiver Titel", stats["active_title"]),
            ("Tagesserie", f"Tag {stats['daily_streak']}"),
            ("Kisten geöffnet", stats["pulls"]),
            ("Fahrzeuge gesammelt", f"{stats['owned']}/{stats['total']}"),
            (self.t("real_value"), self._format_real_price(stats["total_value"])),
            ("Seltenstes Fahrzeug", stats["rarest"]),
            ("Häufigstes Land", stats["top_country"]),
            ("Häufigste Klasse", stats["top_class"]),
            ("Legendary gezogen", stats["legendary"]),
            ("Mythic gezogen", stats["mythic"]),
            ("Prototype gezogen", stats["prototype"]),
            ("Geheimprojekte", stats["secret_projects"]),
            ("Missionen abgeschlossen", stats["missions_done"]),
        ]
        cols = 3 if w >= 1080 else 2
        card_w = min(290, max(240, (w - 300) // cols))
        gap = 22
        left = max(120, w // 2 - (cols * card_w + (cols - 1) * gap) // 2)
        top = 176
        for index, (label, value) in enumerate(rows):
            x = left + (index % cols) * (card_w + gap)
            y = top + (index // cols) * 54
            self.rect(x, y, card_w, 44, "#121d26", "#344650", 1)
            self.canvas.create_text(x + 14, y + 14, anchor="w", text=label.upper(), fill=MUTED, font=("Consolas", 8, "bold"), width=card_w - 28)
            self.canvas.create_text(x + 14, y + 31, anchor="w", text=str(value), fill=INK, font=("Consolas", 10, "bold"), width=card_w - 28)
        self.canvas.create_text(left, h - 158, anchor="w", text="WELTRANGLISTE IM EINZELSPIELER-STIL", fill=GOLD, font=("Consolas", 12, "bold"))
        self._bar(left, h - 128, 360, 12, stats["vehicle_progress"], GOLD, "FAHRZEUGFORTSCHRITT")
        self._bar(left + 430, h - 128, 360, 12, stats["country_progress"], GREEN, "LÄNDERFORTSCHRITT")

    def _draw_crates(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        crates = self.game.crates
        focus_mode = self.opening or self.reward_reveal
        if self.reward_reveal and self.last_vehicle:
            self._draw_reward_reveal(74, 122, w - 148, h - 178)
            return
        if not focus_mode:
            self._panel(34, 112, 318, h - 148, self.t("crate_inventory"))
            y = 161
            for index, crate in enumerate(crates):
                unlocked = self.game.is_crate_unlocked(crate)
                selected = index == self.selected_crate_index
                color = GOLD if selected else "#344650"
                self.rect(58, y, 270, 48, "#15202a" if unlocked else "#11161b", color, 2 if selected else 1)
                label = self._crate_label(crate) if unlocked else self.t("locked_level", level=crate.unlock_level)
                self.canvas.create_text(72, y + 17, anchor="w", text=label, fill=INK if unlocked else "#66737b", font=("Consolas", 11, "bold"))
                price = f"{crate.cost} CR | {self.t('level')} {crate.unlock_level}"
                if crate.name == "Prototype Crate":
                    price = f"{crate.cost} CR + 3 PF | {self.t('level')} {crate.unlock_level}"
                self.canvas.create_text(72, y + 35, anchor="w", text=price, fill=GOLD if unlocked else "#5f666b", font=("Consolas", 9))
                self._add_button(f"crate_{index}", "", 58, y, 270, 48, lambda i=index: self._select_crate(i))
                y += 58

        crate = crates[self.selected_crate_index]
        rarity = self._preview_rarity(crate)
        result_rarity = self.last_vehicle.rarity if self.opening and self.last_vehicle else rarity
        color_known = self.opening and self.open_frame >= 104
        color = RARITY_COLORS.get(result_rarity, GOLD) if color_known else "#b8dbe6"
        opening_amount = self._crate_open_progress() if self.opening else 0.0
        if self.opening:
            dim = min(0.55, self.open_frame / 220)
            self.canvas.create_rectangle(0, 0, w, h, fill=self.mix(BG, "#000000", dim), outline="")
        stage_x = 388 if not focus_mode else 74
        stage_y = 112 if not focus_mode else 122
        stage_w = w - 426 if not focus_mode else w - 148
        stage_h = h - 160 if not focus_mode else h - 178
        self._draw_crate_stage(stage_x, stage_y, stage_w, stage_h, crate, color, opening_amount)
        if not focus_mode:
            self._add_button("open_crate", self.t("open_crate"), w // 2 - 128, h - 92, 256, 52, self._open_selected_crate, True)

        if self.opening and self.roll_items:
            self._draw_case_roll(w // 2 - min(440, w // 2 - 90), h - 250, min(880, w - 180), 176)
        elif self.last_vehicle:
            self._draw_reward_card(w - 354, 116, 314, 475, self.last_vehicle, large=False)

    def _crate_open_progress(self) -> float:
        if not self.opening:
            return 0.0
        if self.open_frame < 18:
            return 0.0
        progress = min(1.0, (self.open_frame - 18) / 48)
        return 1 - (1 - progress) ** 3

    def _draw_crate_stage(self, x: int, y: int, w: int, h: int, crate: Crate, color: str, opening: float) -> None:
        self._panel(x, y, w, h, self.t("crate_chamber"))
        cx = x + w // 2
        cy = y + h // 2 - 20
        zoom = 1 + opening * 0.08
        if opening:
            self._draw_crate_opening_fx(cx, cy, opening, color)
        self._draw_crate_skin(crate, int(cx - 170 * zoom), int(cy - 118 * zoom), int(340 * zoom), int(236 * zoom), opening, color)
        info_y = y + h - 118
        self.rect(x + 28, info_y, w - 56, 92, "#0d141a", "#2f414e", 1)
        self.canvas.create_text(x + 48, info_y + 20, anchor="w", text=self._crate_label(crate).upper(), fill=INK, font=("Consolas", 17, "bold"))
        self.canvas.create_text(x + 48, info_y + 48, anchor="w", text=crate.description, fill=MUTED, font=("Consolas", 10), width=max(260, w - 360))
        self._draw_crate_odds(x + w - 372, info_y + 12, 334, 68, crate)

    def _draw_case_roll(self, x: int, y: int, w: int, h: int) -> None:
        self.rect(x + 8, y + 10, w, h, "#020304")
        self.rect(x, y, w, h, "#0b1117", "#455967", 2)
        self.rect(x, y, w, 34, "#17232d", "#455967", 1)
        self.canvas.create_text(x + 18, y + 18, anchor="w", text=self.t("vault_roll"), fill=GOLD, font=("Consolas", 12, "bold"))

        card_w = 116
        gap = 10
        center_x = x + w // 2
        progress = min(1.0, self.open_frame / 132)
        eased = 1 - (1 - progress) ** 3
        target_offset = self.roll_result_index * (card_w + gap) + card_w // 2
        start_offset = max(0, target_offset - (w * 2.7))
        current_offset = start_offset + (target_offset - start_offset) * eased
        strip_x = center_x - current_offset

        self.rect(x + 16, y + 48, w - 32, h - 70, "#070b0f", "#263541", 1)
        for idx, vehicle in enumerate(self.roll_items):
            cx = int(strip_x + idx * (card_w + gap))
            if cx + card_w < x + 12 or cx > x + w - 12:
                continue
            self._draw_mystery_roll_card(cx, y + 58, card_w, 88, idx == self.roll_result_index and self.roll_done)

        marker_color = RARITY_COLORS.get(self.last_vehicle.rarity if self.roll_done and self.last_vehicle else "Rare", GOLD)
        self.canvas.create_polygon(center_x - 16, y + 38, center_x + 16, y + 38, center_x, y + 58, fill=marker_color, outline="")
        self.canvas.create_polygon(center_x - 16, y + h - 12, center_x + 16, y + h - 12, center_x, y + h - 32, fill=marker_color, outline="")
        self.canvas.create_line(center_x, y + 42, center_x, y + h - 18, fill=marker_color, width=2)
        status = "SIGNATUR ERKANNT" if self.roll_done else "SCANNING..."
        self.canvas.create_text(center_x, y + h - 18, text=status, fill=marker_color, font=("Consolas", 11, "bold"))

    def _draw_mystery_roll_card(self, x: int, y: int, w: int, h: int, selected: bool) -> None:
        pulse = (math.sin(self.tick / 7 + x * 0.03) + 1) / 2
        outline = GOLD if selected else self.mix("#344650", "#6f8790", pulse * 0.35)
        self.rect(x + 3, y + 5, w, h, "#010203")
        self.rect(x, y, w, h, "#111a22", outline, 2 if selected else 1)
        self.rect(x + 10, y + 12, w - 20, 14, "#1d2b36", "")
        self.canvas.create_text(x + w // 2, y + 19, text="SIGNAL", fill=MUTED, font=("Consolas", 7, "bold"))
        for i in range(5):
            bar_w = int((w - 34) * (0.25 + ((self.tick + i * 13 + x) % 41) / 80))
            self.rect(x + 17, y + 36 + i * 8, bar_w, 3, self.mix("#263541", "#7d98a4", pulse), "")
        self.canvas.create_text(x + w // 2, y + h - 12, text="UNBEKANNT", fill="#66737b", font=("Consolas", 7, "bold"))

    def _draw_roll_card(self, x: int, y: int, w: int, h: int, vehicle: Vehicle, selected: bool) -> None:
        color = RARITY_COLORS.get(vehicle.rarity, MUTED)
        if vehicle.rarity == "Prototype":
            color = self._rainbow()
        self.rect(x + 3, y + 5, w, h, "#010203")
        self.rect(x, y, w, h, "#111a22", color if selected else "#33434d", 2 if selected else 1)
        self.rect(x + 6, y + 6, w - 12, 18, self.mix("#18232d", color, 0.22), "")
        self.canvas.create_text(x + w // 2, y + 15, text=vehicle.rarity.upper(), fill=color, font=("Consolas", 7, "bold"))
        self._image_fit(vehicle_sprite_path(vehicle), x + 20, y + 30, 76, 42)
        self.canvas.create_text(x + w // 2, y + h - 12, text=vehicle.name, fill=INK, font=("Consolas", 7, "bold"), width=w - 10)

    def _draw_crate_odds(self, x: int, y: int, w: int, h: int, crate: Crate) -> None:
        self.canvas.create_text(x, y - 2, anchor="sw", text="SELTENHEITEN", fill=GOLD, font=("Consolas", 9, "bold"))
        rows = [(rarity, weight) for rarity, weight in crate.weights.items() if weight > 0]
        max_weight = max(weight for _, weight in rows) if rows else 1
        col_w = w // 2
        for idx, (rarity, weight) in enumerate(rows[:8]):
            col = idx % 2
            row = idx // 2
            rx = x + col * col_w
            ry = y + 6 + row * 15
            color = RARITY_COLORS.get(rarity, MUTED)
            self.rect(rx, ry + 2, 8, 8, color)
            self.canvas.create_text(rx + 14, ry + 6, anchor="w", text=rarity[:9], fill=color, font=("Consolas", 8, "bold"))
            bar_w = int(34 * (weight / max_weight))
            self.rect(rx + 82, ry + 3, 36, 6, "#071014", "#26333d", 1)
            self.rect(rx + 83, ry + 4, max(1, bar_w), 4, color)
            self.canvas.create_text(rx + 124, ry + 6, anchor="w", text=f"{weight:g}", fill="#b7c3cc", font=("Consolas", 8))

    def _draw_crate_opening_fx(self, cx: int, cy: int, opening: float, color: str) -> None:
        rarity = self.last_vehicle.rarity if self.last_vehicle else "Rare"
        effect_color = self._reward_effect_color(rarity)
        pulse = (math.sin(self.tick / 5) + 1) / 2
        ring_w = int(240 + opening * 250)
        ring_h = int(80 + opening * 120)
        self.canvas.create_oval(cx - ring_w // 2, cy + 42 - ring_h // 2, cx + ring_w // 2, cy + 42 + ring_h // 2, outline=self.mix("#1b2b32", effect_color, 0.45 + pulse * 0.22), width=2)
        ray_count = {"Common": 4, "Uncommon": 5, "Rare": 7, "Epic": 10, "Legendary": 14, "Mythic": 16, "Classified": 18, "Prototype": 24}.get(rarity, 7)
        for i in range(ray_count):
            angle = self.tick / 30 + i * math.tau / ray_count
            inner = 28 + opening * 36
            outer = 78 + opening * {"Common": 90, "Uncommon": 115, "Rare": 145, "Epic": 180, "Legendary": 210, "Mythic": 230, "Classified": 230, "Prototype": 270}.get(rarity, 140)
            self.canvas.create_line(
                cx + math.cos(angle) * inner,
                cy + math.sin(angle) * inner * 0.55,
                cx + math.cos(angle) * outer,
                cy + math.sin(angle) * outer * 0.55,
                fill=self.mix(color, effect_color, 0.65),
                width=2 if rarity in {"Epic", "Legendary", "Mythic", "Classified", "Prototype"} else 1,
            )
        if rarity in {"Legendary", "Mythic", "Classified", "Prototype"}:
            for i in range(6):
                spark_x = cx + math.cos(self.tick / 18 + i) * (90 + opening * 145)
                spark_y = cy + math.sin(self.tick / 22 + i * 1.7) * (28 + opening * 64)
                self.rect(int(spark_x), int(spark_y), 4, 4, effect_color)

    def _reward_effect_color(self, rarity: str) -> str:
        if rarity == "Prototype":
            return self._rainbow()
        return {
            "Common": "#9aa4ad",
            "Uncommon": GREEN,
            "Rare": CYAN,
            "Epic": "#a16bff",
            "Legendary": GOLD,
            "Mythic": RED,
            "Classified": "#f4f4f4",
        }.get(rarity, GOLD)

    def _draw_reward_reveal(self, x: int, y: int, w: int, h: int) -> None:
        vehicle = self.last_vehicle
        if vehicle is None:
            return
        self._draw_cinematic_reward(vehicle)
        return
        color = RARITY_COLORS.get(vehicle.rarity, GOLD)
        if vehicle.rarity == "Prototype":
            color = self._rainbow()
        pulse = (math.sin(self.tick / 10) + 1) / 2
        glow = self.mix("#131b22", color, 0.28 + pulse * 0.18)
        self.rect(x + 10, y + 12, w, h, "#020304")
        self.rect(x, y, w, h, "#0c1218", color, 3)
        for i in range(6):
            inset = 12 + i * 12
            self.canvas.create_rectangle(x + inset, y + inset, x + w - inset, y + h - inset, outline=self.mix("#18232c", color, 0.12 + i * 0.05), width=1)
        self.rect(x + 30, y + 26, w - 60, 54, glow, color, 2)
        self.canvas.create_text(x + w // 2, y + 54, text="GEZOGEN", fill=INK, font=("Consolas", 18, "bold"))
        self.canvas.create_text(x + w // 2, y + 94, text=vehicle.rarity.upper(), fill=color, font=("Consolas", 17, "bold"))

        image_w = 384 if w > 680 else 256
        image_h = 240 if w > 680 else 160
        image_x = x + w // 2 - image_w // 2
        image_y = y + 122
        self.rect(image_x - 18, image_y - 18, image_w + 36, image_h + 36, "#081014", color, 2)
        self._image_fit(vehicle_sprite_path(vehicle), image_x, image_y, image_w, image_h)
        self._image_fit(flag_sprite_path(vehicle.country), x + w - 144, y + 126, 120, 75)

        info_x = x + 48
        info_y = y + h - 172
        self.canvas.create_text(info_x, info_y, anchor="w", text=vehicle.name.upper(), fill=INK, font=("Consolas", 20, "bold"), width=w - 96)
        self.canvas.create_text(info_x, info_y + 30, anchor="w", text=f"{vehicle.country} | {vehicle.year} | {vehicle.vehicle_class}", fill=MUTED, font=("Consolas", 11, "bold"), width=w - 96)
        self.canvas.create_text(info_x, info_y + 56, anchor="w", text=f"{self.t('real_price')} {self._format_real_price(vehicle.market_value)}", fill=GOLD, font=("Consolas", 12, "bold"))
        self._stat_lines(info_x, info_y + 92, min(360, w - 96), vehicle)
        self._add_button("reward_continue", "WEITER", x + w - 220, y + h - 74, 170, 46, self._close_reward_reveal, True)

    def _draw_cinematic_reward(self, vehicle: Vehicle) -> None:
        w = self._screen_width()
        h = self._screen_height()
        real_color = RARITY_COLORS.get(vehicle.rarity, GOLD)
        if vehicle.rarity == "Prototype":
            real_color = self._rainbow()
        frame = self.reward_frame
        rarity_known = frame >= 20
        name_known = frame >= 72
        color = real_color if rarity_known else "#d8f6ff"
        intro = max(0.0, min(1.0, (frame - 16) / 52))
        eased = 1 - (1 - intro) ** 3
        pulse = (math.sin(self.tick / 8) + 1) / 2

        self.canvas.create_rectangle(0, 0, w, h, fill="#020304", outline="")
        self._draw_reward_backdrop(vehicle.rarity, color)
        for i in range(8):
            inset = i * 46
            outline = self.mix("#0a1117", color, 0.12 + pulse * 0.08)
            self.canvas.create_rectangle(inset, inset // 2, w - inset, h - inset // 2, outline=outline, width=1)

        title_y = 118
        self.canvas.create_text(w // 2, title_y, text="SIGNAL WIRD ENTSCHLÜSSELT", fill=GOLD, font=("Consolas", 18, "bold"))
        rarity_text = vehicle.rarity.upper() if rarity_known else "???"
        self.canvas.create_text(w // 2, title_y + 44, text=rarity_text, fill=color, font=("Consolas", 28, "bold"))
        if rarity_known:
            self._draw_rarity_burst(w // 2, h // 2, vehicle.rarity, color)

        image_w = min(720, max(420, int(w * 0.52)))
        image_h = min(430, max(260, int(h * 0.46)))
        target_x = w // 2 - image_w // 2
        start_x = -image_w - 80
        cls = vehicle.vehicle_class
        if cls in {"Kampfjets", "Bomber"}:
            start_x = -image_w - 220
            fly_y = int(h * 0.30 + (h // 2 - image_h // 2 - h * 0.30) * eased)
        elif cls == "Hubschrauber":
            fly_y = int(-image_h - 80 + (h // 2 - image_h // 2) * eased)
        else:
            fly_y = h // 2 - image_h // 2 + int(math.sin(frame / 7) * (10 * (1 - min(1.0, frame / 70))))
        fly_x = int(start_x + (target_x - start_x) * eased)

        bay_fill = self.mix("#101820", color, 0.10 if vehicle.vehicle_class == "Hubschrauber" else 0.06)
        self.canvas.create_oval(w // 2 - 340, fly_y + image_h - 24, w // 2 + 340, fly_y + image_h + 40, fill="#000000", outline="")
        self.rect(fly_x - 26, fly_y - 24, image_w + 52, image_h + 48, bay_fill, color, 3)
        if vehicle.vehicle_class == "Hubschrauber":
            for i in range(5):
                line_y = fly_y + 34 + i * 44
                self.canvas.create_line(fly_x - 10, line_y, fly_x + image_w + 10, line_y, fill=self.mix("#263541", color, 0.18), width=1)
        self._image_fit(vehicle_sprite_path(vehicle), fly_x, fly_y, image_w, image_h)

        flag_progress = max(0.0, min(1.0, (frame - 72) / 20))
        flag_x = int(w - 210 + (1 - flag_progress) * 180)
        flag_y = 188
        if name_known:
            self.rect(flag_x - 12, flag_y - 12, 168, 111, "#081014", color, 2)
            self._image_fit(flag_sprite_path(vehicle.country), flag_x, flag_y, 144, 90)

        name_y = h - 168
        if name_known:
            self.canvas.create_text(w // 2 + 4, name_y + 4, text=vehicle.name.upper(), fill="#000000", font=("Consolas", 34, "bold"), width=w - 180)
            self.canvas.create_text(w // 2, name_y, text=vehicle.name.upper(), fill=INK, font=("Consolas", 34, "bold"), width=w - 180)
            self.canvas.create_text(w // 2, name_y + 44, text=f"{vehicle.country} | {vehicle.year} | {vehicle.vehicle_class}", fill=MUTED, font=("Consolas", 13, "bold"))
            self.canvas.create_text(w // 2, name_y + 72, text=f"{self.t('real_price')} {self._format_real_price(vehicle.market_value)}", fill=GOLD, font=("Consolas", 14, "bold"))
        else:
            self.canvas.create_text(w // 2, name_y + 20, text="FAHRZEUGIDENTITÄT VERSCHLÜSSELT", fill=MUTED, font=("Consolas", 16, "bold"))

        if name_known:
            self._add_button("reward_continue", "WEITER", w // 2 - 90, h - 76, 180, 46, self._close_reward_reveal, True)

    def _draw_reward_backdrop(self, rarity: str, color: str) -> None:
        w = self._screen_width()
        h = self._screen_height()
        pulse = (math.sin(self.tick / 7) + 1) / 2
        if rarity in {"Common", "Uncommon"}:
            self.canvas.create_oval(w // 2 - 260, h // 2 - 150, w // 2 + 260, h // 2 + 150, outline=self.mix("#12202a", color, 0.18), width=2)
            return
        for i in range({"Rare": 2, "Epic": 3, "Legendary": 4, "Mythic": 5, "Classified": 5, "Prototype": 7}.get(rarity, 2)):
            inset = 38 + i * 30 + int(pulse * 10)
            self.canvas.create_oval(
                w // 2 - 330 - inset,
                h // 2 - 190 - inset // 3,
                w // 2 + 330 + inset,
                h // 2 + 190 + inset // 3,
                outline=self.mix("#071014", color, 0.16 + i * 0.05),
                width=1 + (1 if rarity in {"Legendary", "Mythic", "Prototype"} and i % 2 == 0 else 0),
            )
        if rarity in {"Classified", "Prototype"}:
            for x in range(0, w, 54):
                offset = int((self.tick * 2 + x) % 108)
                self.canvas.create_line(x - offset, 0, x + 180 - offset, h, fill=self.mix("#071014", color, 0.12), width=1)

    def _draw_rarity_burst(self, cx: int, cy: int, rarity: str, color: str) -> None:
        pulse = (math.sin(self.tick / 4) + 1) / 2
        ray_count = {"Uncommon": 5, "Rare": 7, "Epic": 10, "Legendary": 14, "Mythic": 16, "Classified": 18, "Prototype": 22}.get(rarity, 4)
        radius = {"Common": 110, "Uncommon": 135, "Rare": 160, "Epic": 190, "Legendary": 230, "Mythic": 250, "Classified": 260, "Prototype": 290}.get(rarity, 130)
        for i in range(ray_count):
            angle = self.tick / 32 + i * math.tau / ray_count
            inner = 48 + pulse * 16
            outer = radius + pulse * 36
            self.canvas.create_line(
                cx + math.cos(angle) * inner,
                cy + math.sin(angle) * inner,
                cx + math.cos(angle) * outer,
                cy + math.sin(angle) * outer,
                fill=color,
                width=2 if rarity in {"Epic", "Legendary", "Mythic", "Classified", "Prototype"} else 1,
            )
        if rarity in {"Epic", "Mythic", "Classified", "Prototype"}:
            for i in range(7):
                x = cx + random.randint(-260, 260)
                y = cy + random.randint(-160, 160)
                self.canvas.create_line(x, y, x + random.randint(-40, 40), y + random.randint(30, 90), fill=color, width=2)
        if rarity in {"Legendary", "Mythic", "Prototype"}:
            self.canvas.create_oval(cx - radius // 2, cy - radius // 3, cx + radius // 2, cy + radius // 3, outline=color, width=3)

    def _close_reward_reveal(self) -> None:
        self.reward_reveal = False
        self.reward_frame = 0
        self.sound.play_pull()

    def _draw_hangar_crate(self, x: int, y: int, w: int, h: int, opening: float, rarity: str) -> None:
        lid_y = y - int(opening * 54)
        self.rect(x + 18, y + h - 34, w - 36, 28, "#050708")
        self.rect(x + 24, y + 50, w - 48, h - 62, "#1a252e", "#4c6170", 3)
        self.rect(x + 38, y + 65, w - 76, h - 92, "#263643", "#0b1115", 2)
        for i in range(7):
            sx = x + 54 + i * ((w - 110) // 6)
            self.canvas.create_line(sx, y + 68, sx - 22, y + h - 42, fill="#101820", width=3)
            self.canvas.create_line(sx + 2, y + 68, sx - 20, y + h - 42, fill="#3d4e59", width=1)
        self.rect(x + 38, lid_y + 15, w - 76, 52, "#303f4a", "#71818d", 3)
        self.rect(x + 60, lid_y + 28, w - 120, 18, "#131b21", rarity, 2)
        for led in range(5):
            lx = x + 68 + led * max(24, (w - 136) // 4)
            pulse = (math.sin(self.tick / 8 + led) + 1) / 2
            self.rect(lx, lid_y + 33, 12, 8, self.mix("#26303a", rarity, pulse), "")
        self.rect(x + w // 2 - 38, y + 88, 76, 40, "#0c1217", rarity, 2)
        self.canvas.create_text(x + w // 2, y + 108, text="SV", fill=rarity, font=("Consolas", max(12, w // 14), "bold"))

    def _draw_crate_skin(self, crate: Crate | None, x: int, y: int, w: int, h: int, opening: float, fallback_color: str) -> None:
        path = self._crate_skin_path(crate, "open" if opening > 0.55 else "closed")
        if not path:
            self._draw_hangar_crate(x, y, w, h, opening, fallback_color)
            return
        bob = int(math.sin(self.tick / 18) * 2 * (1 - min(1.0, opening)))
        self._draw_crate_shadow(x, y + bob, w, h, opening)
        if opening:
            pulse = min(1.0, opening * 1.4)
            self.canvas.create_oval(x - 28, y - 18, x + w + 28, y + h + 18, outline=self.mix("#20323a", fallback_color, pulse), width=2)
            for i in range(7):
                angle = self.tick / 22 + i * math.tau / 7
                self.canvas.create_line(
                    x + w // 2,
                    y + h // 2,
                    x + w // 2 + math.cos(angle) * (w * 0.55),
                    y + h // 2 + math.sin(angle) * (h * 0.45),
                    fill=fallback_color,
                    width=1,
                )
        if opening > 0.55:
            self.canvas.create_oval(x + w * 0.18, y + h * 0.18, x + w * 0.82, y + h * 0.88, fill=self.mix("#101820", fallback_color, 0.25), outline="")
        self._image_fit_bottom(path, x, y + bob, w, h)

    def _draw_crate_shadow(self, x: int, y: int, w: int, h: int, opening: float) -> None:
        floor_y = y + h - max(8, int(h * 0.035))
        lift = max(0.0, min(1.0, opening))
        spread = 1.0 + lift * 0.16
        squash = 1.0 - lift * 0.18
        layers = [
            (0.03, 0.84, 0.030, "#020303"),
            (0.08, 0.76, 0.046, "#040607"),
            (0.15, 0.62, 0.060, "#070a0c"),
            (0.26, 0.40, 0.075, "#0b1013"),
        ]
        for inset, width_pct, height_pct, color in layers:
            shadow_w = w * width_pct * spread
            shadow_h = max(8, h * height_pct * squash)
            cx = x + w / 2
            self.canvas.create_oval(
                cx - shadow_w / 2,
                floor_y - shadow_h / 2,
                cx + shadow_w / 2,
                floor_y + shadow_h / 2,
                fill=color,
                outline="",
            )
        contact_w = w * (0.70 + lift * 0.08)
        contact_h = max(4, h * 0.018)
        self.canvas.create_oval(
            x + w / 2 - contact_w / 2,
            floor_y - contact_h,
            x + w / 2 + contact_w / 2,
            floor_y + contact_h,
            fill="#000000",
            outline="",
        )
        for side in (-1, 1):
            foot_x = x + w * (0.18 if side < 0 else 0.82)
            self.canvas.create_oval(
                foot_x - w * 0.09,
                floor_y - h * 0.024,
                foot_x + w * 0.09,
                floor_y + h * 0.018,
                fill="#020303",
                outline="",
            )

    def _crate_skin_path(self, crate: Crate | None, state: str = "closed"):
        stem = self.CHEST_SKINS.get(crate.name if crate else "Standard Crate")
        if not stem:
            return None
        candidates = [
            CHEST_DIR / f"{stem}_{state}.png",
            CHEST_DIR / f"{stem}_closed.png",
            CHEST_DIR / f"{stem}.png",
        ]
        return next((path for path in candidates if path.exists()), None)

    def _draw_garage(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        self._panel(34, 112, w - 68, h - 148, self.t("garage"))
        self._draw_filters(62, 150)
        owned_items = self._filtered_collection()
        owned_ids = {vehicle.id for vehicle, _ in owned_items}
        hidden_items = [
            vehicle
            for vehicle in sorted(self.game.vehicles.values(), key=lambda item: (RARITY_ORDER.index(item.rarity), item.country, item.name))
            if vehicle.id not in owned_ids and (self.filter_rarity == "All" or vehicle.rarity == self.filter_rarity)
        ]
        grid_items = [("owned", vehicle, count) for vehicle, count in owned_items] + [("hidden", vehicle, 0) for vehicle in hidden_items]
        detail_x = w - 360
        detail_y = 116
        detail_h = 430
        detail_bottom = detail_y + detail_h
        left_x, top_y = 64, 214
        card_w, card_h = 188, 136
        cols = max(3, (detail_x - left_x - 26) // (card_w + 16))
        for idx, (state, vehicle, count) in enumerate(grid_items[:18]):
            cx = left_x + (idx % cols) * (card_w + 16)
            cy = top_y + (idx // cols) * (card_h + 16)
            if state == "owned":
                self._draw_mini_card(cx, cy, card_w, card_h, vehicle, count)
                self._add_button(f"veh_{vehicle.id}", "", cx, cy, card_w, card_h, lambda vid=vehicle.id: self._select_vehicle(vid))
            else:
                self._draw_hidden_card(cx, cy, card_w, card_h, vehicle)
        vehicle = self.game.vehicles.get(self.selected_vehicle_id) if self.selected_vehicle_id else (owned_items[0][0] if owned_items else None)
        if vehicle:
            self._draw_reward_card(detail_x, detail_y, 300, detail_h, vehicle, large=True)
            count = self.game.save.inventory.get(str(vehicle.id), 0)
            sell_value = self.game.vehicle_sell_value(vehicle) * count
            self.canvas.create_text(detail_x + 18, detail_bottom + 14, anchor="w", text=f"{self.t('sell_value')}: {sell_value:,} Credits".replace(",", "."), fill=GOLD, font=("Consolas", 10, "bold"), width=264)
            parts, repair_credits = self.game.repair_cost(vehicle.id)
            self._add_button("repair_selected", f"REPARIEREN {parts}T {repair_credits}CR", detail_x, detail_bottom + 30, 300, 36, lambda vid=vehicle.id: self._repair_vehicle(vid), parts > 0)
            self._add_button("equip_module", "MODUL AN/AB", detail_x, detail_bottom + 72, 144, 36, lambda vid=vehicle.id: self._equip_module(vid), True)
            self._add_button("sell_selected", self.t("sell_vehicle"), detail_x + 156, detail_bottom + 72, 144, 36, lambda vid=vehicle.id: self._sell_vehicle(vid))
        else:
            self.canvas.create_text(w // 2, h // 2, text=self.t("empty_garage"), fill=MUTED, font=("Consolas", 18, "bold"))
        all_value = self.game.inventory_sell_value()
        self._add_button("sell_dupes", self.t("sell_dupes"), detail_x, detail_bottom + 114, 144, 36, self._sell_duplicates)
        self._add_button("sell_all", f"{self.t('sell_all')} +{all_value:,}".replace(",", "."), detail_x + 156, detail_bottom + 114, 144, 36, self._sell_all_vehicles)
        if self.enlarged_vehicle_id:
            enlarged = self.game.vehicles.get(self.enlarged_vehicle_id)
            if enlarged and str(enlarged.id) in self.game.save.inventory:
                self.buttons = []
                self._draw_vehicle_modal(enlarged)
            else:
                self.enlarged_vehicle_id = None

    def _draw_filters(self, x: int, y: int) -> None:
        self.rect(x, y, 250, 38, "#0e151b", "#344650", 1)
        self.canvas.create_text(x + 12, y + 20, anchor="w", text=f"{self.t('search')}: {self.search_text or '*'}", fill=INK, font=("Consolas", 10, "bold"))
        rarities = ["All", "Rare", "Epic", "Legendary", "Mythic", "Prototype"]
        bx = x + 270
        for rarity in rarities:
            active = self.filter_rarity == rarity
            label = "ALLE" if rarity == "All" and self.game.save.language == "de" else rarity.upper()
            self._add_button(f"filter_{rarity}", label, bx, y, 96, 38, lambda r=rarity: self._set_rarity_filter(r), active)
            bx += 104

    def _draw_campaign(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        self._panel(34, 112, w - 68, h - 148, self.t("campaign_title"))
        owned_items = self.game.collection_items()
        deck = self.game.campaign_deck()
        deck_ids = {vehicle.id for vehicle in deck}
        enemy = self.game.campaign_enemy()
        deck_power = self.game.campaign_deck_power()

        left = 64
        top = 160
        self.rect(left, top, 420, 168, "#101923", "#344650", 1)
        self.canvas.create_text(left + 18, top + 20, anchor="w", text=self.t("campaign_deck"), fill=GOLD, font=("Consolas", 13, "bold"))
        for index in range(3):
            x = left + 22 + index * 132
            y = top + 48
            if index < len(deck):
                vehicle = deck[index]
                self.rect(x, y, 116, 96, "#111a22", RARITY_COLORS.get(vehicle.rarity, GOLD), 2)
                self._image_fit(vehicle_sprite_path(vehicle), x + 12, y + 12, 92, 44)
                self.canvas.create_text(x + 8, y + 66, anchor="w", text=vehicle.name, fill=INK, font=("Consolas", 8, "bold"), width=100)
                self.canvas.create_text(x + 8, y + 84, anchor="w", text=f"{self.game.vehicle_combat_power(vehicle)} PWR", fill=GOLD, font=("Consolas", 8, "bold"))
                self._add_button(f"campaign_deck_{vehicle.id}", "", x, y, 116, 96, lambda vid=vehicle.id: self._toggle_campaign_deck(vid))
            else:
                self.rect(x, y, 116, 96, "#080d12", "#26333c", 1)
                self.canvas.create_text(x + 58, y + 48, text="+", fill="#405261", font=("Consolas", 26, "bold"))
        self.canvas.create_text(left + 18, top + 150, anchor="w", text=f"{self.t('campaign_power')}: {deck_power}", fill=CYAN, font=("Consolas", 11, "bold"))

        right = max(left + 456, w - 430)
        self.rect(right, top, 366, 168, "#111923", RED if enemy["boss"] else "#344650", 2 if enemy["boss"] else 1)
        badge = "BOSS" if enemy["boss"] else f"STUFE {enemy['stage']}"
        self.canvas.create_text(right + 18, top + 20, anchor="w", text=f"{self.t('campaign_enemy')} | {badge}", fill=RED if enemy["boss"] else GOLD, font=("Consolas", 13, "bold"))
        self.canvas.create_text(right + 18, top + 52, anchor="w", text=enemy["name"].upper(), fill=INK, font=("Consolas", 18, "bold"), width=330)
        self.canvas.create_text(right + 18, top + 86, anchor="w", text=f"{self.t('campaign_power')}: {enemy['power']}", fill=MUTED, font=("Consolas", 11, "bold"))
        pf_text = f"  +{enemy['prototype_fragments']} PF" if enemy.get("prototype_fragments") else ""
        self.canvas.create_text(right + 18, top + 112, anchor="w", text=f"SIEG: +{enemy['credits']} CR  +{enemy['research']} FP{pf_text}  +{enemy['spare_parts']} Teile", fill=GOLD, font=("Consolas", 10, "bold"), width=330)
        result = self.game.save.last_campaign_result
        if result:
            outcome = "SIEG" if result.get("won") else "NIEDERLAGE"
            color = GREEN if result.get("won") else RED
            self.canvas.create_text(right + 18, top + 142, anchor="w", text=f"{outcome}: {result.get('player_roll', 0)} vs {result.get('enemy_roll', 0)}", fill=color, font=("Consolas", 10, "bold"))

        fight_enabled = len(deck) == 3
        fight_label = self.t("campaign_fight") if fight_enabled else f"DECK {len(deck)}/3"
        self._add_button("campaign_fight", fight_label, right, top + 190, 240, 44, self._fight_campaign, fight_enabled)
        self._add_button("campaign_clear", self.t("campaign_clear"), right + 254, top + 190, 112, 44, self._clear_campaign_deck)

        list_y = top + 236
        self.canvas.create_text(left, list_y - 18, anchor="w", text="ARCHIVKARTEN", fill=GOLD, font=("Consolas", 12, "bold"))
        if len(owned_items) < 3:
            self.canvas.create_text(w // 2, list_y + 90, text=self.t("campaign_empty"), fill=MUTED, font=("Consolas", 15, "bold"))
            return
        card_w, card_h = 168, 116
        cols = max(4, (w - 120) // (card_w + 14))
        for index, (vehicle, count) in enumerate(owned_items[:16]):
            x = left + (index % cols) * (card_w + 14)
            y = list_y + (index // cols) * (card_h + 14)
            selected = vehicle.id in deck_ids
            color = RARITY_COLORS.get(vehicle.rarity, GOLD)
            self.rect(x, y, card_w, card_h, "#111a22", GREEN if selected else color, 3 if selected else 1)
            self._image_fit(vehicle_sprite_path(vehicle), x + 18, y + 14, 106, 50)
            self._image_fit(flag_sprite_path(vehicle.country), x + card_w - 54, y + 12, 44, 28)
            self.canvas.create_text(x + 10, y + 76, anchor="w", text=vehicle.name, fill=INK, font=("Consolas", 8, "bold"), width=card_w - 20)
            self.canvas.create_text(x + 10, y + 98, anchor="w", text=f"{vehicle.rarity} x{count} | {self.game.vehicle_combat_power(vehicle)} PWR", fill=GREEN if selected else color, font=("Consolas", 8, "bold"), width=card_w - 20)
            self._add_button(f"campaign_pick_{vehicle.id}", "", x, y, card_w, card_h, lambda vid=vehicle.id: self._toggle_campaign_deck(vid))

    def _draw_campaign_preview(self) -> None:
        preview = self.campaign_preview
        if not preview:
            return
        w = self._screen_width()
        h = self._screen_height()
        frame = preview["frame"]
        enemy = preview["enemy"]
        deck = preview["deck"]
        team = self._enemy_team(enemy)
        boss = enemy.get("boss", False)
        shake = random.randint(-4, 4) if boss and frame < 42 and frame % 4 < 2 else 0
        warning = RED if boss else "#30424f"

        self.canvas.create_rectangle(0, 0, w, h, fill="#040608", outline="")
        for y in range(0, h, 18):
            self.canvas.create_line(0, y, w, y, fill="#0b151c")
        self.rect(34 + shake, 28, w - 68, h - 56, "#081017", warning, 3 if boss else 2)
        title = "BOSS-EINHEIT ERKANNT" if boss else "GEGNER SICHTUNG"
        self.canvas.create_text(w // 2 + shake, 62, text=title, fill=RED if boss else GOLD, font=("Consolas", 24, "bold"))
        self.canvas.create_text(w // 2 + shake, 92, text=f"STUFE {enemy['stage']} | ERWARTETE BELOHNUNG +{enemy['credits']} CR  +{enemy['research']} FP  +{enemy.get('xp', 0)} XP", fill=INK, font=("Consolas", 11, "bold"))
        if boss and frame % 34 < 17:
            self.rect(52, 112, w - 104, 24, "#36090d", RED, 1)
            self.canvas.create_text(w // 2, 124, text="WARNUNG: BOSS-PROTOKOLL AKTIV", fill="#ffd1d1", font=("Consolas", 11, "bold"))

        card_w = 178
        card_h = 118
        left_x = 82
        right_x = w - left_x - card_w
        top_y = max(154, h // 2 - 190)
        for index in range(3):
            y = top_y + index * 132
            slide = min(1.0, max(0.0, (frame - index * 10) / 34))
            player_x = int(left_x - (1 - slide) * 260)
            enemy_slide = min(1.0, max(0.0, (frame - 28 - index * 24) / 34))
            enemy_x = int(right_x + (1 - enemy_slide) * 280)
            if index < len(deck):
                vehicle = deck[index]
                self._draw_preview_vehicle_card(player_x, y, card_w, card_h, vehicle, self.game.vehicle_combat_power(vehicle), "DEIN DECK")
            unit = team[index]
            if enemy_slide > 0.02:
                self._draw_preview_enemy_card(enemy_x, y, card_w, card_h, unit, boss)
            else:
                self._draw_preview_hidden_card(enemy_x, y, card_w, card_h, index + 1)

        vs_scale = 1 + min(0.16, frame / 90) * math.sin(frame / 5)
        self.canvas.create_text(w // 2 + 4, h // 2 + 7, text="VS", fill="#020304", font=("Consolas", int(58 * vs_scale), "bold"))
        self.canvas.create_text(w // 2, h // 2, text="VS", fill=RED if boss else GOLD, font=("Consolas", int(58 * vs_scale), "bold"))
        self.rect(w // 2 - 132, h // 2 + 78, 264, 86, "#0c141b", warning, 2)
        self.canvas.create_text(w // 2, h // 2 + 100, text=enemy["name"].upper(), fill=RED if boss else INK, font=("Consolas", 13, "bold"), width=238)
        self.canvas.create_text(w // 2, h // 2 + 130, text=f"Grobe Stärke {enemy['power']} | {'BOSS' if boss else 'Standard'}", fill=GOLD, font=("Consolas", 10, "bold"))
        self.canvas.create_text(w // 2, h // 2 + 150, text=f"Typmix: {', '.join(unit['type'] for unit in team[:2])}", fill=MUTED, font=("Consolas", 9, "bold"), width=238)

        if frame > 118:
            self._add_button("campaign_start_battle", "KAMPF STARTEN", w // 2 - 178, h - 88, 210, 44, self._start_campaign_battle_from_preview, True)
            self._add_button("campaign_preview_back", "ZURÜCK ZUM DECK", w // 2 + 46, h - 88, 210, 44, self._close_campaign_preview)
        else:
            dots = "." * (1 + (frame // 18) % 3)
            self.canvas.create_text(w // 2, h - 66, text=f"Gegnerdaten werden entschlüsselt{dots}", fill=MUTED, font=("Consolas", 11, "bold"))

    def _draw_game_over(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        summary = self.game.game_over_summary()
        panel_w = 720
        panel_h = 430
        x = w // 2 - panel_w // 2
        y = h // 2 - panel_h // 2
        self.rect(x + 10, y + 12, panel_w, panel_h, "#020304")
        self.rect(x, y, panel_w, panel_h, "#101820", RED, 3)
        self.canvas.create_text(w // 2, y + 52, text="KAMPAGNE GESCHEITERT", fill=RED, font=("Consolas", 32, "bold"))
        rows = [
            ("Erreichte Stufe", summary["stage"]),
            ("Besiegte Bosse", summary["bosses"]),
            ("Verdiente Credits", summary["credits"]),
            ("Verdiente FP", summary["fp"]),
            ("Verdiente PF", summary["pf"]),
            ("Stärkstes Fahrzeug", summary["strongest"]),
            ("Gesammelte Fahrzeuge", summary["owned"]),
        ]
        for index, (label, value) in enumerate(rows):
            row_y = y + 104 + index * 32
            self.canvas.create_text(x + 80, row_y, anchor="w", text=str(label).upper(), fill=MUTED, font=("Consolas", 10, "bold"))
            self.canvas.create_text(x + panel_w - 80, row_y, anchor="e", text=str(value), fill=INK if index != 4 else RED, font=("Consolas", 12, "bold"), width=360)
        self._add_button("new_campaign", "NEUE KAMPAGNE", x + 130, y + panel_h - 70, 200, 44, self._new_campaign, True)
        self._add_button("gameover_archive", "ZURÜCK ZUM ARCHIV", x + panel_w - 330, y + panel_h - 70, 220, 44, lambda: self._set_scene("garage"))

    def _draw_campaign_arena(self) -> None:
        battle = self.campaign_battle
        if not battle:
            return
        w = self._screen_width()
        h = self._screen_height()
        frame = battle["frame"]
        duration = max(1, battle["duration"])
        progress = min(1.0, frame / duration)
        result = battle["result"]
        won = result.get("won", False)
        enemy = battle["enemy"]
        deck = battle["deck"]
        team = self._enemy_team(enemy)
        phase_names = self._battle_phase_names(enemy.get("boss", False))
        phase_index = min(len(phase_names) - 1, int(progress * len(phase_names)))
        phase = phase_names[phase_index]

        self.canvas.create_rectangle(0, 0, w, h, fill="#040608", outline="")
        for i in range(0, h, 6):
            shade = 7 + int(12 * i / max(1, h))
            self.canvas.create_rectangle(0, i, w, i + 6, fill=f"#{shade:02x}{shade + 3:02x}{shade + 7:02x}", outline="")
        if enemy.get("boss") and 0.62 < progress < 0.78 and frame % 18 < 9:
            self.canvas.create_rectangle(0, 0, w, h, fill="#260306", outline="")
        self.rect(34, 28, w - 68, h - 56, "#081017", RED if enemy.get("boss") else "#2f414e", 2)
        self.canvas.create_text(62, 58, anchor="w", text="KAMPFARENA", fill=GOLD, font=("Consolas", 18, "bold"))
        badge = "BOSS-GEFECHT" if enemy.get("boss") else f"KAMPAGNE STUFE {enemy['stage']}"
        self.canvas.create_text(w - 62, 58, anchor="e", text=f"{badge} | {enemy['name']}", fill=RED if enemy.get("boss") else INK, font=("Consolas", 12, "bold"), width=w - 150)

        remaining = max(0, int((duration - frame) / 60))
        self._bar(62, 84, w - 124, 10, progress, GOLD, phase)
        self.canvas.create_text(w - 62, 102, anchor="e", text=f"RESTZEIT {remaining // 60:02d}:{remaining % 60:02d}", fill=MUTED, font=("Consolas", 9, "bold"))

        arena_top = 128
        arena_h = h - 245
        mid_y = arena_top + arena_h // 2
        self.canvas.create_line(w // 2, arena_top + 12, w // 2, arena_top + arena_h - 12, fill="#1c313a", width=2)
        for x in range(86, w - 86, 86):
            pulse = (math.sin(frame / 45 + x / 40) + 1) / 2
            self.canvas.create_line(x, arena_top, x - 80, arena_top + arena_h, fill=self.mix("#0c1a21", "#27414a", pulse * 0.45), width=1)

        player_hp = max(0.0, 1.0 - progress * (0.54 if won else 1.08))
        enemy_hp = max(0.0, 1.0 - progress * (1.08 if won else 0.58))
        if not battle.get("finished"):
            player_hp = max(0.12 if won else 0.0, player_hp)
            enemy_hp = max(0.12 if not won else 0.0, enemy_hp)
        self._arena_health(72, arena_top + 18, 330, "DEIN 3ER-DECK", result.get("player_power", 0), player_hp, GREEN)
        self._arena_health(w - 402, arena_top + 18, 330, enemy["name"].upper(), result.get("enemy_power", 0), enemy_hp, RED if enemy.get("boss") else GOLD)

        hit_pulse = abs(math.sin(frame / 19))
        lane_step = max(92, (arena_h - 140) // 3)
        for index, vehicle in enumerate(deck):
            lane_y = arena_top + 100 + index * lane_step
            attack_turn = (frame // 92) % 3 == index and frame % 92 < 34 and 0.14 < progress < 0.95
            enemy_turn = (frame // 116) % 3 == index and frame % 116 < 34 and 0.22 < progress < 0.88
            attack = math.sin(frame / 28 + index) * 8 + (30 * hit_pulse if attack_turn else 0)
            retreat = -22 * hit_pulse if enemy_turn else 0
            player_unit_hp = self._unit_hp(progress, index, won, True, battle.get("finished", False))
            enemy_unit_hp = self._unit_hp(progress, index, won, False, battle.get("finished", False))
            shake_player = 5 if enemy_turn and frame % 8 < 4 else 0
            shake_enemy = 5 if attack_turn and frame % 8 < 4 else 0
            self._draw_arena_vehicle_card(84 + int(attack) + shake_player, lane_y, vehicle, self.game.vehicle_combat_power(vehicle), player_unit_hp, True)
            ex = w - 250 + int(retreat) + shake_enemy
            self._draw_enemy_card(ex, lane_y, index + 1, team[index], enemy_unit_hp, enemy.get("boss", False))
            if attack_turn:
                self._draw_projectile(226 + int(attack), lane_y + 46, ex - 8, lane_y + 46, frame, GOLD if index % 2 == 0 else CYAN)
            if enemy_turn:
                self._draw_projectile(ex, lane_y + 44, 234 + int(attack), lane_y + 44, frame, RED if enemy.get("boss") else "#a6b5bd")
        if enemy.get("boss"):
            r = 60 + int(math.sin(frame / 18) * 10)
            self.canvas.create_oval(w // 2 - r, mid_y - r, w // 2 + r, mid_y + r, outline=RED, width=2)
            self.canvas.create_text(w // 2, mid_y - 10, text="BOSS", fill=RED, font=("Consolas", 16, "bold"))
            if phase == "BOSS-PROTOKOLL":
                self.canvas.create_text(w // 2, mid_y + 18, text="SPEZIALANGRIFF", fill="#ffd1d1", font=("Consolas", 10, "bold"))

        log_y = h - 100
        self.rect(62, log_y, w - 124, 58, "#0b1218", "#2f414e", 1)
        logs = self._battle_log_lines(battle, phase, phase_index)
        self.canvas.create_text(82, log_y + 15, anchor="w", text=logs[0], fill=GOLD if "KRIT" in logs[0] or "BOSS" in logs[0] else INK, font=("Consolas", 10, "bold"), width=w - 164)
        self.canvas.create_text(82, log_y + 38, anchor="w", text=logs[1], fill=MUTED, font=("Consolas", 9, "bold"), width=w - 164)

        if battle.get("finished"):
            self._draw_campaign_result_panel(result, battle["message"])

    def _arena_health(self, x: int, y: int, w: int, title: str, power: int, hp: float, color: str) -> None:
        self.rect(x, y, w, 46, "#0d151d", "#344650", 1)
        self.canvas.create_text(x + 12, y + 14, anchor="w", text=title, fill=INK, font=("Consolas", 10, "bold"), width=w - 24)
        self.canvas.create_text(x + w - 12, y + 14, anchor="e", text=f"{power} PWR", fill=color, font=("Consolas", 10, "bold"))
        self._bar(x + 12, y + 34, w - 24, 8, hp, color)

    def _draw_arena_vehicle_card(self, x: int, y: int, vehicle: Vehicle, power: int, hp: float = 1.0, friendly: bool = True) -> None:
        color = RARITY_COLORS.get(vehicle.rarity, GOLD)
        y += int(math.sin((self.tick + vehicle.id) / 18) * 3)
        disabled = hp <= 0.02
        fill = "#0a0d10" if disabled else "#101820"
        self.rect(x + 5, y + 7, 150, 86, "#020304")
        self.rect(x, y, 150, 86, fill, color if not disabled else "#2c353b", 2)
        self._image_fit(vehicle_sprite_path(vehicle), x + 12, y + 12, 88, 42)
        self.canvas.create_text(x + 10, y + 63, anchor="w", text=vehicle.name, fill=INK, font=("Consolas", 8, "bold"), width=132)
        self.canvas.create_text(x + 108, y + 24, text=f"{power}", fill=GOLD, font=("Consolas", 10, "bold"))
        self._bar(x + 10, y + 78, 130, 5, hp, GREEN if friendly else RED)
        if disabled:
            self.canvas.create_rectangle(x, y, x + 150, y + 86, fill="#030405", stipple="gray50", outline="")
            self.canvas.create_text(x + 75, y + 43, text="AUSGESCHALTET", fill=RED, font=("Consolas", 9, "bold"))

    def _draw_enemy_card(self, x: int, y: int, index: int, unit: dict, hp: float, boss: bool = False) -> None:
        color = RED if boss or unit.get("boss") else "#8f9ca6"
        y += int(math.sin((self.tick + index * 11) / 19) * 3)
        disabled = hp <= 0.02
        self.rect(x + 5, y + 7, 150, 86, "#020304")
        self.rect(x, y, 150, 86, "#161016" if boss else "#151b22", color if not disabled else "#2c353b", 2)
        self.canvas.create_text(x + 75, y + 22, text="BOSS" if unit.get("boss") else "BOT", fill=color, font=("Consolas", 15, "bold"))
        self.canvas.create_text(x + 10, y + 48, anchor="w", text=unit.get("name", f"EINHEIT {index}"), fill=INK, font=("Consolas", 8, "bold"), width=132)
        self.canvas.create_text(x + 10, y + 64, anchor="w", text=f"L{unit.get('level', '?')} {unit.get('type', 'Einheit')}", fill=MUTED, font=("Consolas", 7, "bold"), width=104)
        self.canvas.create_text(x + 118, y + 64, text=f"{unit.get('power', 0)}", fill=GOLD, font=("Consolas", 9, "bold"))
        self._bar(x + 10, y + 78, 130, 5, hp, RED if boss else GOLD)
        if disabled:
            self.canvas.create_rectangle(x, y, x + 150, y + 86, fill="#030405", stipple="gray50", outline="")
            self.canvas.create_text(x + 75, y + 43, text="AUSGESCHALTET", fill=RED, font=("Consolas", 9, "bold"))

    def _draw_campaign_result_panel(self, result: dict, message: str) -> None:
        w = self._screen_width()
        h = self._screen_height()
        won = result.get("won", False)
        frame = self.campaign_battle.get("finish_frame", 0) if self.campaign_battle else 0
        color = GOLD if won else RED
        panel_w = min(620, w - 180)
        panel_h = 300
        x = w // 2 - panel_w // 2
        y = h // 2 - panel_h // 2
        if won:
            for i in range(28):
                angle = (frame / 11 + i * 0.73)
                radius = 120 + (i % 7) * 19 + (frame % 40)
                px = w // 2 + math.cos(angle) * radius
                py = h // 2 + math.sin(angle * 1.3) * radius * 0.45
                self.canvas.create_rectangle(px, py, px + 3, py + 3, fill=GOLD if i % 2 else CYAN, outline="")
        self.rect(x + 10, y + 12, panel_w, panel_h, "#020304")
        self.rect(x, y, panel_w, panel_h, "#101820", color, 3)
        title = "BOSS BESIEGT" if won and result.get("boss") else ("SIEG" if won else "NIEDERLAGE")
        self.canvas.create_text(w // 2, y + 44, text=title, fill=color, font=("Consolas", 34, "bold"))
        self.canvas.create_text(w // 2, y + 86, text=f"{result.get('player_roll', 0)} : {result.get('enemy_roll', 0)}", fill=INK, font=("Consolas", 18, "bold"))
        self.canvas.create_text(w // 2, y + 116, text=message, fill=GOLD if won else MUTED, font=("Consolas", 11, "bold"), width=panel_w - 60)
        if won:
            t = min(1.0, frame / 120)
            credits = int(result.get("credits", 0) * t)
            research = int(result.get("research", 0) * t)
            xp = int(result.get("xp", 0) * t)
            self.canvas.create_text(w // 2, y + 154, text=f"+{credits} CR     +{research} FP     +{xp} XP", fill=GOLD, font=("Consolas", 16, "bold"))
            self.canvas.create_text(w // 2, y + 188, text=f"+{result.get('credits', 0)} CR   +{result.get('research', 0)} FP   +{result.get('xp', 0)} XP", fill=INK, font=("Consolas", 11, "bold"))
            if result.get("boss"):
                self.canvas.create_text(w // 2, y + 216, text="Neue Kampagnenstufe freigeschaltet", fill=GREEN, font=("Consolas", 11, "bold"))
        else:
            self.canvas.create_text(w // 2, y + 154, text="+10 XP TROSTBONUS", fill=GOLD, font=("Consolas", 14, "bold"))
            self.canvas.create_text(w // 2, y + 188, text="Analyse: Deck zu schwach | Upgrade empfohlen | Archivkarten verbessern", fill=MUTED, font=("Consolas", 10, "bold"), width=panel_w - 70)
        self._add_button("campaign_result_close", "ZURÜCK ZUR KAMPAGNE", w // 2 - 150, y + panel_h - 58, 300, 42, self._close_campaign_battle, True)

    def _draw_preview_vehicle_card(self, x: int, y: int, w: int, h: int, vehicle: Vehicle, power: int, label: str) -> None:
        color = RARITY_COLORS.get(vehicle.rarity, GOLD)
        self.rect(x + 6, y + 8, w, h, "#020304")
        self.rect(x, y, w, h, "#111a22", color, 2)
        self.canvas.create_text(x + 12, y + 16, anchor="w", text=label, fill=MUTED, font=("Consolas", 8, "bold"))
        self._image_fit(vehicle_sprite_path(vehicle), x + 16, y + 32, 112, 52)
        self.canvas.create_text(x + 12, y + 91, anchor="w", text=vehicle.name, fill=INK, font=("Consolas", 8, "bold"), width=w - 24)
        self.canvas.create_text(x + w - 12, y + 18, anchor="e", text=f"{power} PWR", fill=GOLD, font=("Consolas", 9, "bold"))

    def _draw_preview_enemy_card(self, x: int, y: int, w: int, h: int, unit: dict, boss: bool) -> None:
        color = RED if boss or unit.get("boss") else GOLD
        self.rect(x + 6, y + 8, w, h, "#020304")
        self.rect(x, y, w, h, "#171018" if boss else "#141c23", color, 2)
        self.canvas.create_text(x + 12, y + 18, anchor="w", text="BOSS" if unit.get("boss") else "BOT-KARTE", fill=color, font=("Consolas", 8, "bold"))
        self.canvas.create_text(x + w - 12, y + 18, anchor="e", text=f"L{unit.get('level', 1)}", fill=INK, font=("Consolas", 9, "bold"))
        self.canvas.create_text(x + 12, y + 50, anchor="w", text=unit.get("name", "Gegner"), fill=INK, font=("Consolas", 11, "bold"), width=w - 24)
        self.canvas.create_text(x + 12, y + 76, anchor="w", text=unit.get("type", "Einheit"), fill=MUTED, font=("Consolas", 9, "bold"), width=w - 24)
        self.canvas.create_text(x + 12, y + 99, anchor="w", text=f"Stärke {unit.get('power', 0)} | HP {unit.get('hp', 0)}", fill=GOLD, font=("Consolas", 8, "bold"))

    def _draw_preview_hidden_card(self, x: int, y: int, w: int, h: int, index: int) -> None:
        self.rect(x + 6, y + 8, w, h, "#020304")
        self.rect(x, y, w, h, "#080d12", "#26333c", 2)
        self.canvas.create_text(x + w // 2, y + 54, text="?", fill="#405261", font=("Consolas", 28, "bold"))
        self.canvas.create_text(x + w // 2, y + 88, text=f"SIGNAL {index}", fill=MUTED, font=("Consolas", 9, "bold"))

    def _enemy_team(self, enemy: dict) -> list[dict]:
        team = list(enemy.get("team") or [])
        while len(team) < 3:
            index = len(team)
            team.append({
                "name": f"Einheit {index + 1}",
                "type": "Kampffahrzeug",
                "level": enemy.get("stage", 1) + index,
                "power": max(80, enemy.get("power", 300) // 3),
                "hp": 100,
                "boss": enemy.get("boss", False) and index == 1,
            })
        return team[:3]

    def _battle_phase_names(self, boss: bool) -> list[str]:
        phases = ["AUFMARSCH", "ERSTKONTAKT", "FEUERGEFECHT", "DURCHBRUCH", "ENTSCHEIDUNG"]
        if boss:
            phases.insert(4, "BOSS-PROTOKOLL")
        return phases

    def _unit_hp(self, progress: float, index: int, won: bool, friendly: bool, finished: bool) -> float:
        offset = index * 0.08
        pressure = max(0.0, min(1.0, (progress - 0.12 - offset) / 0.82))
        if friendly:
            damage = pressure * (0.46 if won else 1.14)
        else:
            damage = pressure * (1.14 if won else 0.52)
        hp = max(0.0, 1.0 - damage)
        if not finished:
            floor = 0.09 if ((friendly and won) or (not friendly and not won)) else 0.0
            hp = max(floor, hp)
        return hp

    def _draw_projectile(self, sx: int, sy: int, tx: int, ty: int, frame: int, color: str) -> None:
        local = (frame % 34) / 34
        px = sx + (tx - sx) * local
        py = sy + (ty - sy) * local + math.sin(frame / 4) * 5
        self.canvas.create_line(sx, sy, px, py, fill=color, width=2)
        self.canvas.create_oval(px - 4, py - 4, px + 4, py + 4, fill=color, outline="")
        if local > 0.72:
            self.canvas.create_oval(tx - 12, ty - 12, tx + 12, ty + 12, outline=color, width=2)
            self.canvas.create_line(tx - 15, ty, tx + 15, ty, fill=color, width=1)
            self.canvas.create_line(tx, ty - 15, tx, ty + 15, fill=color, width=1)

    def _battle_log_lines(self, battle: dict, phase: str, phase_index: int) -> list[str]:
        enemy = battle["enemy"]
        frame = battle["frame"]
        result = battle["result"]
        phase_lines = {
            "AUFMARSCH": "Teams rücken in die Arena ein. Sensoren erfassen Ziele.",
            "ERSTKONTAKT": "Erste Schusswechsel. Beide Decks testen Reichweite und Panzerung.",
            "FEUERGEFECHT": "Dauerfeuer auf allen drei Bahnen. Einschläge auf der Frontlinie.",
            "DURCHBRUCH": "Kritische Treffer möglich. Eine Karte prescht nach vorne.",
            "BOSS-PROTOKOLL": "BOSS-PROTOKOLL: Spezialangriff lädt. Warnfelder aktiv.",
            "ENTSCHEIDUNG": "Finaler Schlagabtausch. Der letzte Vorstoß entscheidet die Stufe.",
        }
        detail = phase_lines.get(phase, phase)
        if frame % 420 < 70 and phase_index >= 2:
            detail = "KRITISCHER TREFFER: Panzerung gebrochen, HP fällt sichtbar."
        if battle.get("finished"):
            detail = "Sieg bestätigt." if result.get("won") else "Rückzug bestätigt. Deckanalyse gespeichert."
        second = f"{enemy['name']} | Spieler {result.get('player_roll', 0)} vs Gegner {result.get('enemy_roll', 0)}"
        return [detail, second]

    def _draw_shop(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        self._panel(34, 112, w - 68, h - 148, self.t("shop_title"))
        offers = [
            (self.t("daily_supply"), self.t("daily_supply_desc"), "+Credits +FP", 0, self._claim_supply),
            (self.t("field_pack"), self.t("field_pack_desc"), "+1.500 Credits", 25, lambda: self._buy_pack(1500, 25)),
            (self.t("armored_pack"), self.t("armored_pack_desc"), "+4.000 Credits", 55, lambda: self._buy_pack(4000, 55)),
            (self.t("prototype_budget"), self.t("prototype_budget_desc"), "+9.000 Credits", 110, lambda: self._buy_pack(9000, 110)),
        ]
        gap = 18
        card_w = max(220, min(260, (w - 144 - gap * 3) // 4))
        start_x = max(58, w // 2 - (card_w * 4 + gap * 3) // 2)
        card_y = 170
        for i, offer in enumerate(offers):
            x = start_x + i * (card_w + gap)
            self._draw_offer_card(x, card_y, card_w, 294, *offer[:4])
            self._add_button(f"offer_{i}", self.t("claim") if offer[3] == 0 else self.t("buy_intel", cost=offer[3]), x + 20, card_y + 247, card_w - 40, 40, offer[4], i == 0)

        lab_y = 500
        self.rect(58, lab_y - 18, w - 116, 112, "#0e151b", "#334650", 1)
        self.canvas.create_text(78, lab_y + 2, anchor="w", text="LABOR & WAFFENKISTEN", fill=GOLD, font=("Consolas", 14, "bold"))
        self.canvas.create_text(78, lab_y + 30, anchor="w", text=f"FP {self.game.save.premium} | Ersatzteile {self.game.save.spare_parts} | Waffenkiste 180 Credits", fill=MUTED, font=("Consolas", 10, "bold"))
        self._add_button("craft_parts_1", "10 FP -> 1 Teil", 78, lab_y + 58, 150, 38, lambda: self._craft_parts(10, 1))
        self._add_button("craft_parts_5", "45 FP -> 5 Teile", 242, lab_y + 58, 160, 38, lambda: self._craft_parts(45, 5))
        self._add_button("craft_parts_10", "80 FP -> 10 Teile", 416, lab_y + 58, 170, 38, lambda: self._craft_parts(80, 10), True)
        self._add_button("weapon_crate", "WAFFENKISTE 180 CR", 616, lab_y + 58, 210, 38, self._open_weapon_crate, True)
        self.canvas.create_text(w // 2, h - 66, text=self.t("shop_note"), fill=MUTED, font=("Consolas", 10))

    def _draw_tutorial(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._nav_buttons()
        self._panel(104, 116, w - 208, h - 176, self.t("field_manual"))
        entries = self.t("tutorial_steps")
        left = 136
        top = 166
        gap = 16
        cols = 3
        card_w = max(260, (w - 272 - gap * (cols - 1)) // cols)
        card_h = 134
        for i, (title, body) in enumerate(entries):
            col = i % cols
            row = i // cols
            x = left + col * (card_w + gap)
            y = top + row * (card_h + 16)
            color = GOLD if i == 0 else "#4b6574"
            self.rect(x + 4, y + 6, card_w, card_h, "#020304")
            self.rect(x, y, card_w, card_h, "#0f171f", "#314551", 1)
            self.rect(x + 14, y + 14, 34, 34, "#18242e", color, 2)
            self.canvas.create_text(x + 31, y + 31, text=str(i + 1), fill=color, font=("Consolas", 13, "bold"))
            self.canvas.create_text(x + 60, y + 14, anchor="nw", text=title.upper(), fill=INK, font=("Consolas", 11, "bold"), width=card_w - 76)
            self.canvas.create_text(x + 18, y + 58, anchor="nw", text=body, fill="#aebbc4", font=("Consolas", 9), width=card_w - 36)
        if self.game.tutorial_running():
            self._add_button("tutorial_back", self.t("crates"), w // 2 - 150, h - 106, 300, 48, lambda: self._set_scene("crates"), True)
        else:
            self._add_button("tutorial_back", self.t("back_menu"), w // 2 - 150, h - 106, 300, 48, lambda: self._set_scene("menu"), True)

    def _draw_settings(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        self._panel(w // 2 - 480, 108, 960, 540, self.t("settings_title"))

        left_x = w // 2 - 420
        right_x = w // 2 + 70
        y = 176
        card_w = 390
        desc_w = card_w - 40

        self.rect(left_x - 22, y - 28, card_w, 368, "#0e151b", "#334650", 1)
        self.canvas.create_text(left_x, y, anchor="w", text=self.t("audio"), fill=INK, font=("Consolas", 16, "bold"))
        self.canvas.create_text(left_x, y + 34, anchor="w", text=self.t("sfx_desc"), fill=MUTED, font=("Consolas", 9), width=desc_w)
        audio_label = self.t("sfx_state", state=self.t("on") if self.sound.enabled else self.t("off"))
        self._add_button("toggle_audio", audio_label, left_x, y + 98, 190, 42, self._toggle_audio, self.sound.enabled)

        y += 162
        self.canvas.create_text(left_x, y, anchor="w", text=self.t("music"), fill=INK, font=("Consolas", 16, "bold"))
        self.canvas.create_text(left_x, y + 34, anchor="w", text=self.t("music_desc"), fill=MUTED, font=("Consolas", 9), width=desc_w)
        music_label = self.t("music_state", state=self.t("on") if self.sound.music_enabled else self.t("off"))
        self._add_button("toggle_music", music_label, left_x, y + 98, 190, 42, self._toggle_music, self.sound.music_enabled)
        self.canvas.create_text(left_x, y + 154, anchor="w", text="Musik ist dauerhaft leiser gemischt.", fill="#657784", font=("Consolas", 9, "bold"), width=desc_w)

        y = 176
        self.rect(right_x - 22, y - 28, card_w, 368, "#0e151b", "#334650", 1)
        self.canvas.create_text(right_x, y, anchor="w", text=self.t("graphics"), fill=INK, font=("Consolas", 16, "bold"))
        self.canvas.create_text(right_x, y + 34, anchor="w", text=self.t("display_desc"), fill=MUTED, font=("Consolas", 9), width=desc_w)
        fullscreen_label = self.t("fullscreen_state", state=self.t("on") if self.fullscreen else self.t("off"))
        self._add_button("toggle_fullscreen", fullscreen_label, right_x, y + 98, 230, 42, self._toggle_fullscreen, self.fullscreen)

        y += 162
        self.canvas.create_text(right_x, y, anchor="w", text=self.t("language"), fill=INK, font=("Consolas", 16, "bold"))
        self.canvas.create_text(right_x, y + 34, anchor="w", text=self.t("language_desc"), fill=MUTED, font=("Consolas", 9), width=desc_w)
        self._add_button("lang_de", "DEUTSCH", right_x, y + 88, 132, 42, lambda: self._set_language("de"), self.game.save.language == "de")
        self._add_button("lang_en", self.t("lang_en"), right_x + 148, y + 88, 132, 42, lambda: self._set_language("en"), self.game.save.language == "en")
        self.canvas.create_text(right_x, y + 154, anchor="w", text=self.t("esc_hint"), fill="#657784", font=("Consolas", 9, "bold"), width=desc_w)

        self._add_button("settings_back", self.t("back_menu"), w // 2 - 150, 598, 300, 46, self._back_from_settings, True)

    def _draw_tutorial_coach(self) -> None:
        w = self._screen_width()
        h = self._screen_height()
        step = self.game.save.tutorial_step
        steps = self.t("coach_steps")
        title, body = steps[min(step, len(steps) - 1)]
        x = w - 360
        y = 104
        self.rect(x + 8, y + 10, 318, 198, "#020304")
        self.rect(x, y, 318, 198, "#101820", GOLD, 2)
        self.rect(x, y, 318, 42, "#263541", GOLD, 1)
        self.canvas.create_text(x + 18, y + 23, anchor="w", text=self.t("tutorial_panel"), fill=GOLD, font=("Consolas", 12, "bold"))
        self.canvas.create_text(x + 18, y + 66, anchor="nw", text=title, fill=INK, font=("Consolas", 12, "bold"), width=282)
        self.canvas.create_text(x + 18, y + 100, anchor="nw", text=body, fill="#b8c4cc", font=("Consolas", 10), width=282)
        total = max(1, len(steps))
        self._bar(x + 18, y + 166, 282, 9, (min(step, total - 1) + 1) / total, GOLD)
        if step >= total - 1:
            self._add_button("tutorial_finish", self.t("finish"), x + 72, y + 122, 174, 38, self._finish_tutorial, True)

    def _draw_offer_card(self, x: int, y: int, w: int, h: int, title: str, desc: str, reward: str, price: int) -> None:
        self.rect(x + 6, y + 8, w, h, "#020304")
        self.rect(x, y, w, h, "#14202a", "#48606e", 2)
        self.rect(x, y, w, 42, "#24333f", "#48606e", 1)
        self.canvas.create_text(x + 16, y + 23, anchor="w", text=title, fill=GOLD, font=("Consolas", 12, "bold"), width=w - 28)
        self.canvas.create_polygon(x + w - 76, y + 58, x + w - 14, y + 58, x + w - 14, y + 94, x + w - 92, y + 94, fill=RED if price else GREEN, outline="")
        self.canvas.create_text(x + w - 52, y + 76, text=self.t("sale") if price else self.t("free"), fill="#101418", font=("Consolas", 11, "bold"))
        self._draw_crate_skin(None, x + 38, y + 96, 184, 132, 0, GOLD if price else GREEN)
        self.canvas.create_text(x + 20, y + 246, anchor="w", text=desc, fill=INK, font=("Consolas", 11, "bold"), width=w - 40)
        self.canvas.create_text(x + 20, y + 282, anchor="w", text=reward, fill=GOLD, font=("Consolas", 14, "bold"))

    def _draw_reward_card(self, x: int, y: int, w: int, h: int, vehicle: Vehicle, large: bool) -> None:
        color = RARITY_COLORS[vehicle.rarity]
        if vehicle.rarity == "Prototype":
            color = self._rainbow()
        self.rect(x + 7, y + 9, w, h, "#020304")
        self.rect(x, y, w, h, "#101820", color, 3)
        self.rect(x + 12, y + 12, w - 24, 42, "#1d2b36", color, 1)
        self.canvas.create_text(x + 24, y + 34, anchor="w", text=vehicle.name.upper(), fill=INK, font=("Consolas", 13 if large else 11, "bold"), width=w - 76)
        self.canvas.create_text(x + w - 20, y + 34, anchor="e", text=vehicle.rarity, fill=color, font=("Consolas", 10, "bold"))
        self._image_fit(vehicle_sprite_path(vehicle), x + 28, y + 76, w - 56, 150 if large else 122)
        self._image_fit(flag_sprite_path(vehicle.country), x + w - 132, y + 80, 120, 75)
        self.canvas.create_text(x + 22, y + 256, anchor="w", text=f"{vehicle.country} | {vehicle.year}", fill=MUTED, font=("Consolas", 10, "bold"), width=w - 44)
        self.canvas.create_text(x + 22, y + 282, anchor="w", text=f"{vehicle.vehicle_class} | {self.t('real_price')} {self._format_real_price(vehicle.market_value)}", fill=GOLD, font=("Consolas", 10, "bold"), width=w - 44)
        points = self.game.save.vehicle_upgrade_points.get(str(vehicle.id), 0)
        condition = self.game.vehicle_condition(vehicle.id)
        module = self.game.equipped_module(vehicle.id)
        self.canvas.create_text(x + 22, y + 306, anchor="w", text=f"Zustand {condition}% | {self.game.vehicle_condition_label(vehicle.id)}", fill=GREEN if condition >= 75 else (GOLD if condition >= 25 else RED), font=("Consolas", 9, "bold"), width=w - 44)
        self.canvas.create_text(x + 22, y + 326, anchor="w", text=f"Modul: {module['name'] if module else '-'}", fill=CYAN if module else MUTED, font=("Consolas", 9, "bold"), width=w - 44)
        self.canvas.create_text(x + 22, y + 346, anchor="w", text=self.t("upgrade_points", points=points), fill=GREEN if points else MUTED, font=("Consolas", 9, "bold"), width=w - 44)
        self._stat_lines(x + 22, y + 374, w - 44, vehicle)
        self.canvas.create_text(x + 22, y + 426, anchor="nw", text=vehicle.description, fill="#b8c4cc", font=("Consolas", 9), width=w - 44)

    def _draw_vehicle_modal(self, vehicle: Vehicle) -> None:
        w = self._screen_width()
        h = self._screen_height()
        color = self._rainbow() if vehicle.rarity == "Prototype" else RARITY_COLORS.get(vehicle.rarity, GOLD)
        modal_w = min(900, w - 130)
        modal_h = min(590, h - 135)
        x = w // 2 - modal_w // 2
        y = h // 2 - modal_h // 2 + 18
        count = self.game.save.inventory.get(str(vehicle.id), 0)
        points = self.game.save.vehicle_upgrade_points.get(str(vehicle.id), 0)

        self.canvas.create_rectangle(0, 0, w, h, fill="#020304", outline="")
        self.rect(x + 10, y + 12, modal_w, modal_h, "#020304")
        self.rect(x, y, modal_w, modal_h, "#101820", color, 3)
        self.rect(x + 18, y + 18, modal_w - 36, 56, "#1a2934", color, 2)
        self.canvas.create_text(x + 34, y + 38, anchor="w", text=vehicle.name.upper(), fill=INK, font=("Consolas", 19, "bold"), width=modal_w - 230)
        self.canvas.create_text(x + modal_w - 34, y + 38, anchor="e", text=vehicle.rarity.upper(), fill=color, font=("Consolas", 14, "bold"), width=190)
        self.canvas.create_text(x + 34, y + 62, anchor="w", text=f"{vehicle.country} | {vehicle.year} | {vehicle.vehicle_class}", fill=MUTED, font=("Consolas", 11, "bold"), width=modal_w - 70)

        image_x = x + 34
        image_y = y + 104
        image_w = int(modal_w * 0.55)
        image_h = min(250, modal_h - 305)
        self.rect(image_x - 12, image_y - 12, image_w + 24, image_h + 24, "#071014", color, 2)
        self._image_fit(vehicle_sprite_path(vehicle), image_x, image_y, image_w, image_h)

        side_x = image_x + image_w + 34
        self.rect(side_x, image_y - 12, modal_w - (side_x - x) - 34, image_h + 24, "#0d151d", "#30424f", 1)
        self._image_fit(flag_sprite_path(vehicle.country), side_x + 20, image_y + 8, 150, 94)
        self.canvas.create_text(side_x + 20, image_y + 124, anchor="w", text=f"{self.t('real_price').upper()} {self._format_real_price(vehicle.market_value)}", fill=GOLD, font=("Consolas", 11, "bold"), width=modal_w - side_x + x - 70)
        self.canvas.create_text(side_x + 20, image_y + 150, anchor="w", text=f"EXEMPLARE x{count}", fill=INK, font=("Consolas", 10, "bold"))
        sell_value = self.game.vehicle_sell_value(vehicle)
        self.canvas.create_text(side_x + 20, image_y + 174, anchor="w", text=f"{self.t('sell_value')}: {sell_value:,} CR / Stück".replace(",", "."), fill=GOLD, font=("Consolas", 10, "bold"))
        self.canvas.create_text(side_x + 20, image_y + 198, anchor="w", text=self.t("upgrade_points", points=points), fill=GREEN if points else MUTED, font=("Consolas", 10, "bold"))
        self._stat_lines(side_x + 20, image_y + 232, modal_w - (side_x - x) - 74, vehicle)

        desc_y = image_y + image_h + 48
        self.rect(x + 34, desc_y, modal_w - 68, 92, "#0d151d", "#30424f", 1)
        self.canvas.create_text(x + 52, desc_y + 18, anchor="w", text="ARCHIVBERICHT", fill=GOLD, font=("Consolas", 11, "bold"))
        self.canvas.create_text(x + 52, desc_y + 40, anchor="nw", text=vehicle.description, fill="#b8c4cc", font=("Consolas", 10), width=modal_w - 104)

        self._add_button("vehicle_modal_sell", f"{self.t('sell_vehicle')} +{sell_value * count:,}".replace(",", "."), x + 34, y + modal_h - 64, 250, 42, lambda vid=vehicle.id: self._sell_vehicle(vid), True)
        self._add_button("vehicle_modal_close", "ZURÜCK", x + modal_w - 172, y + modal_h - 64, 132, 42, self._close_vehicle_modal, True)

    def _draw_mini_card(self, x: int, y: int, w: int, h: int, vehicle: Vehicle, count: int) -> None:
        color = RARITY_COLORS[vehicle.rarity]
        self.rect(x + 4, y + 6, w, h, "#030405")
        self.rect(x, y, w, h, "#111a22", color, 2)
        self._image_fit(vehicle_sprite_path(vehicle), x + 22, y + 28, 118, 54)
        self._image_fit(flag_sprite_path(vehicle.country), x + w - 70, y + 16, 60, 38)
        self.canvas.create_text(x + 12, y + 92, anchor="w", text=vehicle.name, fill=INK, font=("Consolas", 9, "bold"), width=w - 24)
        self.canvas.create_text(x + 12, y + 116, anchor="w", text=f"{vehicle.rarity}  x{count}", fill=color, font=("Consolas", 9, "bold"))

    def _draw_hidden_card(self, x: int, y: int, w: int, h: int, vehicle: Vehicle) -> None:
        color = RARITY_COLORS.get(vehicle.rarity, MUTED)
        self.rect(x + 4, y + 6, w, h, "#030405")
        self.rect(x, y, w, h, "#0a0f14", "#26333c", 2)
        self.rect(x + 26, y + 28, w - 52, 54, "#070b0f", "#1f2b34", 1)
        self.canvas.create_oval(x + 58, y + 44, x + w - 58, y + 72, fill="#151f27", outline="#26333c")
        self.canvas.create_text(x + w // 2, y + 53, text="?", fill="#3f5362", font=("Consolas", 28, "bold"))
        self.canvas.create_text(x + 12, y + 92, anchor="w", text="?????", fill="#6c7b84", font=("Consolas", 10, "bold"), width=w - 24)
        self.canvas.create_text(x + 12, y + 116, anchor="w", text=f"{vehicle.rarity} | {self.t('hidden_vehicle')}", fill=color, font=("Consolas", 8, "bold"), width=w - 24)

    def _stat_lines(self, x: int, y: int, w: int, vehicle: Vehicle) -> None:
        self._bar(x, y, w, 9, vehicle.firepower / 100, "#ff655f", "FIRE")
        self._bar(x, y + 22, w, 9, vehicle.armor / 100, "#5aa9ff", "ARMOR")
        self._bar(x, y + 44, w, 9, vehicle.speed / 100, "#66d18f", "SPEED")

    def _bar(self, x: int, y: int, w: int, h: int, pct: float, color: str, label: str | None = None) -> None:
        if label:
            self.canvas.create_text(x, y - 4, anchor="sw", text=label, fill=MUTED, font=("Consolas", 8, "bold"))
        self.rect(x, y, w, h, "#070b0e", "#24313a", 1)
        self.rect(x + 1, y + 1, max(1, int((w - 2) * max(0, min(1, pct)))), h - 2, color)

    def _panel(self, x: int, y: int, w: int, h: int, title: str) -> None:
        self.rect(x + 7, y + 9, w, h, "#020304")
        self.rect(x, y, w, h, PANEL, "#30424f", 2)
        self.rect(x, y, w, 42, PANEL_2, "#30424f", 1)
        self.canvas.create_text(x + 18, y + 23, anchor="w", text=title, fill=INK, font=("Consolas", 13, "bold"))

    def _nav_buttons(self) -> None:
        if self.game.save.language == "de":
            labels = ["MENÜ", "KISTEN", "ARCHIV", "KAMPF", "MISSION", "LADEN", "SAMMLUNG", "STATS", "HILFE", "OPTIONEN"]
        else:
            labels = ["MENU", "CRATES", "GARAGE", "BATTLE", "MISSIONS", "SHOP", "COLLECT", "STATS", "HELP", "OPTIONS"]
        actions = [
            lambda: self._set_scene("menu"),
            lambda: self._set_scene("crates"),
            lambda: self._set_scene("garage"),
            lambda: self._set_scene("campaign"),
            lambda: self._set_scene("missions"),
            lambda: self._set_scene("shop"),
            lambda: self._set_scene("collections"),
            lambda: self._set_scene("statistics"),
            lambda: self._set_scene("tutorial"),
            lambda: self._set_scene("settings"),
        ]
        keys = ["nav_menu", "nav_crates", "nav_garage", "nav_campaign", "nav_missions", "nav_shop", "nav_collections", "nav_statistics", "nav_tutorial", "nav_settings"]
        x = 34
        for key, label, command in zip(keys, labels, actions):
            self._add_button(key, label, x, 26, 76, 28, command)
            x += 82

    def _add_button(self, key, text, x, y, w, h, command, accent=False) -> None:
        button = CanvasButton(self, key, text, x, y, w, h, command, accent)
        button._is_hover = button.contains(self.mouse_x, self.mouse_y)
        button.hover = 1.0 if button._is_hover else 0.0
        self.buttons.append(button)

    def _run_button_command(self, button: CanvasButton) -> None:
        try:
            button.command()
        except Exception as exc:
            self._log_exception(f"Button failed: {button.key}", exc)
            self.message = f"UI error logged: {button.key}"
            self.sound.play_error()

    def _log_exception(self, context: str, exc: Exception) -> None:
        log_dir = BASE_DIR / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        with (log_dir / "crash.log").open("a", encoding="utf-8") as handle:
            handle.write(f"\n[{context}] {type(exc).__name__}: {exc}\n")
            handle.write(traceback.format_exc())

    def _tk_exception(self, exc_type, exc_value, exc_traceback) -> None:
        log_dir = BASE_DIR / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        with (log_dir / "crash.log").open("a", encoding="utf-8") as handle:
            handle.write(f"\n[Tk callback] {exc_type.__name__}: {exc_value}\n")
            handle.write("".join(traceback.format_exception(exc_type, exc_value, exc_traceback)))
        self.message = "UI error logged."

    def _open_selected_crate(self) -> None:
        if self.opening:
            return
        if not self.game.save.tutorial_done and not self.game.tutorial_running():
            self.message = self.t("tutorial_gate")
            self.scene = "menu"
            self.sound.play_error()
            return
        crate = self.game.crates[self.selected_crate_index]
        before_missions = {m["id"]: (m.get("progress", 0), m.get("goal", 1), m.get("claimed", False)) for m in self.game.save.missions}
        vehicle, message = self.game.pull(crate)
        if vehicle is None:
            self.message = message
            self.sound.play_error()
            return
        self._notify_progress_unlocks(before_missions)
        self.last_vehicle = vehicle
        self.message = message
        self.opening = True
        self.open_frame = 0
        self.roll_done = False
        self.reward_reveal = False
        self.roll_items = self._build_roll_items(vehicle)
        self.roll_result_index = min(len(self.roll_items) - 1, 28)
        self.flash = 0
        self.shake = 5
        self.sound.play_crate()
        if vehicle.rarity in {"Legendary", "Mythic", "Classified", "Prototype"} and not self._is_cinematic_reward():
            self.sound.play_rare()
        if self.game.tutorial_running() and self.game.save.tutorial_step == 0:
            self.game.set_tutorial_step(1)

    def _notify_progress_unlocks(self, before_missions: dict) -> None:
        if self.game.last_critical:
            self._push_notification("KRITISCHER FUND", self.game.last_critical["label"], RED)
        if self.game.last_secret_fragment:
            data = self.game.last_secret_fragment
            body = f"{data['project']} | Fragment {data['current']}/{data['needed']}"
            self._push_notification("GEHEIMAKTE GEFUNDEN", body, CYAN)
        if self.game.last_secret_unlock:
            self._push_notification("PROTOTYPE FREIGESCHALTET", self.game.last_secret_unlock.name, GOLD)
        for mission in self.game.save.missions:
            old_progress, old_goal, old_claimed = before_missions.get(mission["id"], (0, mission.get("goal", 1), False))
            now_complete = mission.get("progress", 0) >= mission.get("goal", 1)
            was_complete = old_progress >= old_goal
            if now_complete and not was_complete and not mission.get("claimed", False):
                reward = f"+{mission.get('credits', 0)} Credits"
                if mission.get("intel", 0):
                    reward += f" +{mission['intel']} FP"
                self._push_notification("MISSION ABGESCHLOSSEN", reward, GREEN)
        for achievement in self.game.last_achievement_unlocks:
            reward = f"+{achievement['credits']} Credits"
            if achievement.get("intel", 0):
                reward += f" +{achievement['intel']} FP"
            self._push_notification("ERFOLG FREIGESCHALTET", f"{achievement['title']} | {reward}", GOLD)

    def _build_roll_items(self, result: Vehicle) -> list[Vehicle]:
        vehicles = list(self.game.vehicles.values())
        weighted_pool = []
        for vehicle in vehicles:
            rarity_rank = RARITY_ORDER.index(vehicle.rarity) if vehicle.rarity in RARITY_ORDER else 0
            copies = max(1, 9 - rarity_rank)
            weighted_pool.extend([vehicle] * copies)
        items = [random.choice(weighted_pool) for _ in range(38)]
        result_index = 28
        items[result_index] = result
        for near in (result_index - 2, result_index + 2):
            if 0 <= near < len(items) and random.random() < 0.55:
                items[near] = random.choice([v for v in vehicles if v.rarity == result.rarity] or vehicles)
        return items

    def _select_crate(self, index: int) -> None:
        self.selected_crate_index = index
        self.sound.play_pull()

    def _select_vehicle(self, vehicle_id: int) -> None:
        self.selected_vehicle_id = vehicle_id
        self.enlarged_vehicle_id = vehicle_id
        self.sound.play_pull()
        if self.game.tutorial_running() and self.game.save.tutorial_step == 2:
            self.game.set_tutorial_step(3)

    def _close_vehicle_modal(self) -> None:
        self.enlarged_vehicle_id = None
        self.sound.play_pull()

    def _sell_duplicates(self) -> None:
        sold, earned, points = self.game.sell_duplicates()
        self.message = f"{self.t('sold_dupes', sold=sold, earned=earned)} +{points} Upgradepunkte." if sold else self.t("no_dupes")
        self.sound.play_sell() if sold else self.sound.play_error()

    def _sell_vehicle(self, vehicle_id: int) -> None:
        sold, earned, points = self.game.sell_vehicle(vehicle_id)
        if sold:
            self.message = f"{sold} Fahrzeug(e) verkauft: +{earned:,} Credits, +{points} Upgradepunkte.".replace(",", ".")
            if str(vehicle_id) not in self.game.save.inventory:
                self.selected_vehicle_id = None
                self.enlarged_vehicle_id = None
            self.sound.play_sell()
        else:
            self.message = "Dieses Fahrzeug ist nicht im Besitz."
            self.sound.play_error()

    def _sell_all_vehicles(self) -> None:
        sold, earned, points = self.game.sell_all_vehicles()
        if sold:
            self.selected_vehicle_id = None
            self.enlarged_vehicle_id = None
            self.message = f"Alle Fahrzeuge verkauft: {sold} Stück, +{earned:,} Credits, +{points} Upgradepunkte.".replace(",", ".")
            self.sound.play_sell()
        else:
            self.message = self.t("empty_garage")
            self.sound.play_error()

    def _toggle_campaign_deck(self, vehicle_id: int) -> None:
        ok, msg = self.game.toggle_campaign_deck_vehicle(vehicle_id)
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _clear_campaign_deck(self) -> None:
        self.game.clear_campaign_deck()
        self.message = "Kampfdeck geleert."
        self.sound.play_pull()

    def _fight_campaign(self) -> None:
        if self.campaign_preview or (self.campaign_battle and not self.campaign_battle.get("finished")):
            return
        deck = self.game.campaign_deck()
        if len(deck) != 3:
            self.message = "Wähle genau 3 Fahrzeuge für dein Kampfdeck."
            self.sound.play_error()
            return
        enemy = self.game.campaign_enemy()
        self.campaign_preview = {
            "frame": 0,
            "deck": deck,
            "enemy": enemy,
        }
        self.message = "Gegner gesichtet."
        self.sound.play_battle_sfx("hit")

    def _start_campaign_battle_from_preview(self) -> None:
        if not self.campaign_preview or self.campaign_battle and not self.campaign_battle.get("finished"):
            return
        deck = self.game.campaign_deck()
        if len(deck) != 3:
            self._close_campaign_preview()
            self.message = "Wähle genau 3 Fahrzeuge für dein Kampfdeck."
            self.sound.play_error()
            return
        enemy = self.campaign_preview["enemy"]
        won, msg, result = self.game.simulate_campaign_battle()
        if not result:
            self.message = msg
            self.sound.play_error()
            return
        result["enemy_team"] = enemy.get("team", result.get("enemy_team", []))
        stage = max(1, result.get("stage", enemy.get("stage", 1)))
        if enemy.get("boss"):
            duration = min(14_400, 7_500 + stage * 180)
        else:
            duration = min(7_500, 3_900 + stage * 60)
        sfx_frames = set(range(96, duration, 360)) | set(range(180, duration, 540))
        self.campaign_battle = {
            "frame": 0,
            "duration": duration,
            "deck": deck,
            "enemy": enemy,
            "result": result,
            "message": msg,
            "finished": False,
            "finish_frame": 0,
            "sfx_frames": sfx_frames,
        }
        self.campaign_preview = None
        self.message = "Kampf läuft..."
        self.sound.start_battle_music(enemy.get("boss", False))
        self.sound.play_battle_sfx("hit")

    def _close_campaign_preview(self) -> None:
        self.campaign_preview = None
        self.message = self.t("campaign_title")
        self.sound.play_pull()

    def _close_campaign_battle(self) -> None:
        self.sound.stop_battle_music()
        self.campaign_battle = None
        self.message = self.t("campaign_title")
        self.sound.play_pull()

    def _claim_country_reward(self, country: str) -> None:
        ok, msg = self.game.claim_country_reward(country)
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _claim_collection_reward(self, item: dict) -> None:
        if item["type"] == "class":
            ok, msg = self.game.claim_class_reward(item["key"])
        else:
            ok, msg = self.game.claim_country_reward(item["key"])
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _claim_mission(self, mission_id: str) -> None:
        ok, msg = self.game.claim_mission(mission_id)
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _claim_supply(self) -> None:
        ok, msg = self.game.claim_supply_drop()
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()
        if ok and self.game.tutorial_running() and self.game.save.tutorial_step == 4:
            self.game.set_tutorial_step(5)

    def _buy_pack(self, credits: int, cost: int) -> None:
        ok, msg = self.game.claim_credit_pack(credits, cost)
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _craft_parts(self, fp_cost: int, parts: int) -> None:
        ok, msg = self.game.craft_spare_parts(fp_cost, parts)
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _open_weapon_crate(self) -> None:
        ok, msg, _ = self.game.open_weapon_crate()
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _repair_vehicle(self, vehicle_id: int) -> None:
        ok, msg = self.game.repair_vehicle(vehicle_id)
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _equip_module(self, vehicle_id: int) -> None:
        ok, msg = self.game.equip_module(vehicle_id)
        self.message = msg
        self.sound.play_sell() if ok else self.sound.play_error()

    def _new_campaign(self) -> None:
        self.game.reset_campaign_run()
        self.scene = "campaign"
        self.message = "Neue Kampagne gestartet."
        self.sound.play_sell()

    def _set_scene(self, scene: str) -> None:
        if scene != "garage":
            self.enlarged_vehicle_id = None
        if scene == "settings" and self.scene != "settings":
            self.previous_scene_before_settings = self.scene
        if scene == "crates" and not self.game.save.tutorial_done and not self.game.tutorial_running():
            self.message = self.t("tutorial_gate")
            self.scene = "menu"
            self.sound.play_error()
            return
        self.scene = scene
        if scene in {"crates", "garage", "campaign", "shop", "tutorial", "collections", "missions", "achievements", "statistics"}:
            self.slot_active = True
        if self.game.tutorial_running():
            if scene == "garage" and self.game.save.tutorial_step == 1:
                self.game.set_tutorial_step(2)
            elif scene == "campaign" and self.game.save.tutorial_step == 3:
                self.game.set_tutorial_step(4)
            elif scene == "missions" and self.game.save.tutorial_step == 4:
                self.game.set_tutorial_step(5)
            elif scene == "shop" and self.game.save.tutorial_step == 5:
                self.game.set_tutorial_step(6)
            elif scene == "collections" and self.game.save.tutorial_step == 6:
                self.game.set_tutorial_step(7)
        self.sound.play_pull()

    def _back_from_settings(self) -> None:
        target = self.previous_scene_before_settings if self.previous_scene_before_settings != "settings" else "menu"
        self._set_scene(target)

    def _start_tutorial(self) -> None:
        self.game.start_tutorial()
        self.message = self.t("tutorial_started")
        self.slot_active = True
        self.scene = "crates"
        self.sound.play_sell()

    def _start_game(self) -> None:
        self.game.save_manager.save(self.game.save)
        self.message = self.t("save_created")
        self.slot_active = True
        self._set_scene("crates")

    def _select_save_slot(self, slot_id: int) -> None:
        self.selected_save_slot = slot_id
        self.sound.play_pull()

    def _apply_loaded_save_settings(self) -> None:
        self.sound.enabled = self.game.save.sfx_enabled
        self.sound.music_volume = self.game.save.music_volume
        if self.game.save.music_enabled:
            self.sound.music_enabled = True
            self.sound.set_music_volume(self.game.save.music_volume)
            self.sound.resume_music()
        else:
            self.sound.music_enabled = False
            self.sound.pause_music()
        self.fullscreen = self.game.save.fullscreen if self.game.save.fullscreen_configured else True
        self.attributes("-fullscreen", self.fullscreen)
        self.selected_vehicle_id = None
        self.search_text = ""
        self.filter_rarity = "All"

    def _load_selected_slot(self) -> None:
        self.game.save = self.game.save_manager.load(self.selected_save_slot)
        self.selected_save_slot = self.game.save_manager.slot_id
        self._apply_loaded_save_settings()
        self.message = self.t("slot_loaded", slot=self.selected_save_slot)
        if self.game.tutorial_running():
            self._continue_tutorial()
        elif not self.game.save.tutorial_done:
            self._start_tutorial()
        else:
            self._start_game()

    def _create_save_slot(self) -> None:
        slot_id, save = self.game.save_manager.create_slot()
        self.game.save = save
        self.selected_save_slot = slot_id
        self._apply_loaded_save_settings()
        self.scene = "saves"
        self.slot_active = False
        self.message = self.t("slot_created", slot=slot_id)
        self.sound.play_sell()

    def _delete_selected_slot(self) -> None:
        slot_id = self.selected_save_slot
        self.game.save = self.game.save_manager.delete_slot(slot_id)
        self.selected_save_slot = self.game.save_manager.slot_id
        self._apply_loaded_save_settings()
        self.scene = "saves"
        self.slot_active = False
        self.message = self.t("slot_deleted", slot=slot_id)
        self.sound.play_error()

    def _continue_tutorial(self) -> None:
        self.game.save_manager.save(self.game.save)
        self.slot_active = True
        step = self.game.save.tutorial_step
        if step == 0:
            self.scene = "crates"
        elif step in (1, 2):
            self.scene = "garage"
        elif step == 3:
            self.scene = "campaign"
        elif step == 4:
            self.scene = "missions"
        elif step == 5:
            self.scene = "shop"
        elif step >= 6:
            self.scene = "collections"
        self.message = self.t("tutorial_resumed")
        self.sound.play_pull()

    def _toggle_audio(self) -> None:
        enabled = self.sound.toggle()
        self.message = self.t("sfx_enabled") if enabled else self.t("sfx_disabled")
        self._save_settings()
        if enabled:
            self.sound.play_sell()

    def _toggle_music(self) -> None:
        enabled = self.sound.toggle_music()
        self.message = self.t("music_enabled") if enabled else self.t("music_disabled")
        self._save_settings()
        if self.sound.enabled:
            self.sound.play_pull()

    def _change_music_volume(self, delta: int) -> None:
        volume = self.sound.set_music_volume(max(10, min(100, self.sound.music_volume + delta)))
        self.message = self.t("music_volume_msg", volume=volume)
        self._save_settings()

    def _toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        self.attributes("-fullscreen", self.fullscreen)
        self.message = self.t("fullscreen_enabled") if self.fullscreen else self.t("fullscreen_disabled")
        self._save_fullscreen_setting()
        self.sound.play_pull()

    def _quit_game(self) -> None:
        self.sound.shutdown()
        self.destroy()

    def _set_language(self, language: str) -> None:
        self.game.save.language = language
        self.game.save_manager.save(self.game.save)
        self.message = "Sprache: Deutsch" if language == "de" else "Language: English"
        self.sound.play_pull()

    def _finish_tutorial(self) -> None:
        self.game.complete_tutorial()
        self.message = self.t("tutorial_complete")
        self.scene = "menu"
        self.sound.play_sell()

    def _set_rarity_filter(self, rarity: str) -> None:
        self.filter_rarity = rarity

    def _filtered_collection(self) -> list[tuple[Vehicle, int]]:
        items = self.game.collection_items()
        if self.search_text:
            q = self.search_text.lower()
            items = [(v, c) for v, c in items if q in v.name.lower() or q in v.country.lower() or q in v.vehicle_class.lower()]
        if self.filter_rarity != "All":
            items = [(v, c) for v, c in items if v.rarity == self.filter_rarity]
        return items

    def _preview_rarity(self, crate: Crate) -> str:
        best = max(crate.weights.items(), key=lambda item: (RARITY_ORDER.index(item[0]) if item[0] in RARITY_ORDER else 0, item[1]))
        return best[0]

    def _spawn_crate_fx(self) -> None:
        color = RARITY_COLORS.get(self.last_vehicle.rarity if self.last_vehicle else "Rare", GOLD)
        w = self._screen_width()
        h = self._screen_height()
        for _ in range(22):
            self.fx_particles.append({
                "x": w // 2 + random.randint(-70, 70),
                "y": h // 2 + random.randint(-50, 40),
                "vx": random.uniform(-3.2, 3.2),
                "vy": random.uniform(-5.2, -0.8),
                "g": 0.08,
                "life": random.randint(30, 70),
                "color": color,
                "size": random.choice([2, 2, 3, 4]),
            })

    def _spawn_reward_fx(self) -> None:
        rarity = self.last_vehicle.rarity if self.last_vehicle else "Rare"
        base = RARITY_COLORS.get(rarity, GOLD)
        amount = {"Common": 12, "Uncommon": 18, "Rare": 28, "Epic": 40, "Legendary": 54, "Mythic": 64, "Classified": 72, "Prototype": 86}.get(rarity, 26)
        for _ in range(amount):
            self.fx_particles.append({
                "x": self._screen_width() // 2,
                "y": self._screen_height() // 2 - 40,
                "vx": random.uniform(-5.0, 5.0),
                "vy": random.uniform(-5.0, 4.0),
                "g": 0.04 if rarity not in {"Mythic", "Classified"} else -0.01,
                "life": random.randint(40, 110),
                "color": self._rainbow() if rarity == "Prototype" else base,
                "size": random.choice([2, 3, 4, 5]),
            })

    def _draw_fx_particles(self) -> None:
        for p in self.fx_particles:
            self.canvas.create_rectangle(p["x"], p["y"], p["x"] + p["size"], p["y"] + p["size"], fill=p["color"], outline="")

    def _image(self, path, x: int, y: int, scale: int = 1) -> None:
        render_scale = max(0.1, self.render_scale)
        key = f"{path}:{scale}:{render_scale:.3f}"
        if key not in self.images:
            img = tk.PhotoImage(file=str(path))
            image_scale = max(1, int(round(abs(scale) * render_scale)))
            if image_scale > 1:
                img = img.zoom(image_scale, image_scale)
            elif scale < -1:
                factor = abs(scale)
                img = img.subsample(factor, factor)
            self.images[key] = img
        self.canvas.create_image(x, y, anchor="nw", image=self.images[key])

    def _image_cache(self, path) -> None:
        raw_key = f"{path}:raw"
        if raw_key not in self.images:
            self.images[raw_key] = tk.PhotoImage(file=str(path))

    def _image_fit(self, path, x: int, y: int, max_w: int, max_h: int) -> None:
        raw_key = f"{path}:raw"
        self._image_cache(path)
        raw = self.images[raw_key]
        render_scale = max(0.1, self.render_scale)
        target_w = max(1, int(max_w * render_scale))
        target_h = max(1, int(max_h * render_scale))
        factor = max(1, math.ceil(raw.width() / target_w), math.ceil(raw.height() / target_h))
        zoom = 1
        if raw.width() <= target_w and raw.height() <= target_h:
            zoom = max(1, int(min(target_w / max(1, raw.width()), target_h / max(1, raw.height()))))
        key = f"{path}:fit:{max_w}:{max_h}:{factor}:{zoom}:{render_scale:.3f}"
        if key not in self.images:
            if factor > 1:
                self.images[key] = raw.subsample(factor, factor)
            elif zoom > 1:
                self.images[key] = raw.zoom(zoom, zoom)
            else:
                self.images[key] = raw
        img = self.images[key]
        logical_w = img.width() / render_scale
        logical_h = img.height() / render_scale
        self.canvas.create_image(
            x + max(0, int((max_w - logical_w) / 2)),
            y + max(0, int((max_h - logical_h) / 2)),
            anchor="nw",
            image=img,
        )

    def _image_fit_bottom(self, path, x: int, y: int, max_w: int, max_h: int) -> None:
        raw_key = f"{path}:raw"
        self._image_cache(path)
        raw = self.images[raw_key]
        render_scale = max(0.1, self.render_scale)
        target_w = max(1, int(max_w * render_scale))
        target_h = max(1, int(max_h * render_scale))
        factor = max(1, math.ceil(raw.width() / target_w), math.ceil(raw.height() / target_h))
        zoom = 1
        if raw.width() <= target_w and raw.height() <= target_h:
            zoom = max(1, int(min(target_w / max(1, raw.width()), target_h / max(1, raw.height()))))
        key = f"{path}:fit-bottom:{max_w}:{max_h}:{factor}:{zoom}:{render_scale:.3f}"
        if key not in self.images:
            if factor > 1:
                self.images[key] = raw.subsample(factor, factor)
            elif zoom > 1:
                self.images[key] = raw.zoom(zoom, zoom)
            else:
                self.images[key] = raw
        img = self.images[key]
        logical_w = img.width() / render_scale
        logical_h = img.height() / render_scale
        self.canvas.create_image(
            x + max(0, int((max_w - logical_w) / 2)),
            y + max(0, int(max_h - logical_h)),
            anchor="nw",
            image=img,
        )

    def _on_motion(self, event) -> None:
        self.mouse_x, self.mouse_y = self._to_game_coords(event.x, event.y)
        self.hovering_button = False
        for button in self.buttons:
            button._is_hover = button.contains(self.mouse_x, self.mouse_y)
            self.hovering_button = self.hovering_button or button._is_hover
        self.canvas.delete("custom_cursor")

    def _on_click(self, event) -> None:
        x, y = self._to_game_coords(event.x, event.y)
        for button in reversed(self.buttons):
            if button.contains(x, y):
                self._run_button_command(button)
                return

    def _on_wheel(self, event) -> None:
        if self.scene == "crates":
            self.selected_crate_index = max(0, min(len(self.game.crates) - 1, self.selected_crate_index + (-1 if event.delta > 0 else 1)))

    def _on_key(self, event) -> None:
        if self.enlarged_vehicle_id and event.keysym == "Escape":
            self.enlarged_vehicle_id = None
            return
        if event.keysym == "Escape" and self.fullscreen:
            self.fullscreen = False
            self.attributes("-fullscreen", False)
            self.message = self.t("fullscreen_session_disabled")
            return
        if self.scene != "garage":
            return
        if event.keysym == "BackSpace":
            self.search_text = self.search_text[:-1]
        elif event.keysym == "Escape":
            self.search_text = ""
        elif len(event.char) == 1 and event.char.isprintable():
            self.search_text = (self.search_text + event.char)[:22]

    def rect(self, x: int, y: int, w: int, h: int, fill: str, outline: str | None = None, width: int = 1) -> None:
        self.canvas.create_rectangle(x, y, x + w, y + h, fill=fill, outline=outline or fill, width=width)

    def mix(self, a: str, b: str, t: float) -> str:
        t = max(0, min(1, t))
        ar, ag, ab = int(a[1:3], 16), int(a[3:5], 16), int(a[5:7], 16)
        br, bg, bb = int(b[1:3], 16), int(b[3:5], 16), int(b[5:7], 16)
        return f"#{int(ar + (br - ar) * t):02x}{int(ag + (bg - ag) * t):02x}{int(ab + (bb - ab) * t):02x}"

    def _rainbow(self) -> str:
        r = int(128 + 127 * math.sin(self.tick / 11))
        g = int(128 + 127 * math.sin(self.tick / 13 + 2))
        b = int(128 + 127 * math.sin(self.tick / 17 + 4))
        return f"#{r:02x}{g:02x}{b:02x}"


def run_app() -> None:
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SteelVault.IndieGame.App")
    except (AttributeError, OSError):
        pass
    app = SteelVaultCanvasApp()
    app.mainloop()

