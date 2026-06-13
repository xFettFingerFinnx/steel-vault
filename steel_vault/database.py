import json
import sqlite3
from pathlib import Path

from .config import DATA_DIR, DB_PATH
from .models import Crate, Vehicle


VEHICLES = [
    ("M1A2 Abrams", "USA", 1992, "Kampfpanzer", "Legendary", 12500000, "Moderner amerikanischer Kampfpanzer mit starker Sensorik und Verbundpanzerung.", 94, 92, 64),
    ("Leopard 2A7", "Deutschland", 2014, "Kampfpanzer", "Legendary", 13800000, "Weiterentwicklung des Leopard 2 mit verbessertem Schutz, Optik und Feuerleitsystem.", 95, 90, 68),
    ("T-72B3", "Russland", 2013, "Kampfpanzer", "Rare", 3500000, "Modernisierte T-72-Variante mit neuer Optik, Reaktivpanzerung und verbesserter Kanone.", 82, 74, 60),
    ("T-90M Proryv", "Russland", 2019, "Kampfpanzer", "Epic", 4500000, "Aktuelle T-90-Modernisierung mit Relikt-Schutz, neuer Optik und verbessertem Turm.", 88, 84, 60),
    ("Challenger 2", "Vereinigtes Königreich", 1998, "Kampfpanzer", "Epic", 8200000, "Britischer Kampfpanzer, bekannt für robuste Dorchester-Panzerung.", 88, 96, 56),
    ("Merkava Mk.4", "Israel", 2004, "Kampfpanzer", "Epic", 6500000, "Israelischer Kampfpanzer mit Fokus auf Besatzungsschutz und urbanen Einsatz.", 86, 91, 60),
    ("Type 99A", "China", 2011, "Kampfpanzer", "Epic", 5000000, "Chinesischer Kampfpanzer mit digitaler Feuerleitung und hoher Mobilität.", 87, 82, 76),
    ("CV90", "Schweden", 1993, "Schützenpanzer", "Rare", 4700000, "Modularer Schützenpanzer mit guter Mobilität und Variantenvielfalt.", 72, 58, 70),
    ("M2 Bradley", "USA", 1981, "Schützenpanzer", "Uncommon", 3200000, "US-Schützenpanzer mit Maschinenkanone und Panzerabwehrraketen.", 68, 52, 61),
    ("BMP-2", "Sowjetunion", 1980, "Schützenpanzer", "Common", 700000, "Weit verbreiteter sowjetischer Schützenpanzer mit 30-mm-Kanone.", 54, 39, 65),
    ("Puma IFV", "Deutschland", 2015, "Schützenpanzer", "Epic", 7200000, "Moderner deutscher Schützenpanzer mit starkem Schutz und digitaler Architektur.", 76, 70, 70),
    ("M113", "USA", 1960, "Transportfahrzeuge", "Common", 300000, "Klassischer Ketten-Transportpanzer, millionenfach genutzt und modernisiert.", 24, 30, 64),
    ("BTR-80", "Sowjetunion", 1986, "Transportfahrzeuge", "Common", 500000, "Achtachsiger Transportpanzer für schnelle Infanteriebewegung.", 38, 28, 80),
    ("Boxer MRAV", "Deutschland/Niederlande", 2011, "Transportfahrzeuge", "Rare", 4300000, "Modulares Radfahrzeug mit hohem Schutz und austauschbaren Missionsmodulen.", 45, 67, 103),
    ("Humvee", "USA", 1985, "Transportfahrzeuge", "Common", 220000, "Leichtes Mehrzweckfahrzeug, Symbol moderner Militärlogistik.", 20, 18, 113),
    ("PzH 2000", "Deutschland", 1998, "Artillerie", "Epic", 4500000, "Selbstfahrhaubitze mit hoher Feuergeschwindigkeit und Reichweite.", 91, 55, 60),
    ("M109A7 Paladin", "USA", 2015, "Artillerie", "Rare", 9000000, "Modernisierte US-Artillerieplattform mit digitaler Feuerleitung.", 84, 49, 61),
    ("BM-21 Grad", "Sowjetunion", 1963, "Artillerie", "Uncommon", 750000, "Mehrfachraketenwerfer, bekannt für Flächenwirkung und einfache Logistik.", 77, 18, 75),
    ("K9 Thunder", "Südkorea", 1999, "Artillerie", "Rare", 3900000, "Südkoreanische Selbstfahrhaubitze mit starker Exportpräsenz.", 86, 48, 67),
    ("Gepard", "Deutschland", 1976, "Flugabwehr", "Rare", 1500000, "Flugabwehrkanonenpanzer auf Leopard-1-Basis mit Radarzielverfolgung.", 73, 52, 65),
    ("S-300PS", "Sowjetunion", 1982, "Flugabwehr", "Epic", 11500000, "Langstrecken-Flugabwehrsystem für Gebietsverteidigung.", 92, 30, 40),
    ("Patriot PAC-3", "USA", 2001, "Flugabwehr", "Legendary", 100000000, "Hochwertiges Luft- und Raketenabwehrsystem mit moderner Lenkmunition.", 98, 34, 35),
    ("FIM-92 Stinger Team", "USA", 1981, "Flugabwehr", "Uncommon", 120000, "Schultergestütztes Luftabwehrsystem für mobile Infanterieeinheiten.", 49, 8, 35),
    ("F-16 Fighting Falcon", "USA", 1978, "Kampfjets", "Rare", 19000000, "Mehrzweckkampfflugzeug mit großer internationaler Verbreitung.", 78, 26, 95),
    ("F-22 Raptor", "USA", 2005, "Kampfjets", "Mythic", 150000000, "Stealth-Luftüberlegenheitsjäger mit extremer Sensorfusion.", 99, 35, 99),
    ("Eurofighter Typhoon", "Europa", 2003, "Kampfjets", "Legendary", 110000000, "Agiler Mehrzweckjäger europäischer Kooperation.", 91, 30, 98),
    ("MiG-29 Fulcrum", "Sowjetunion", 1982, "Kampfjets", "Rare", 22000000, "Wendiger sowjetischer Frontjäger mit starkem Schub-Gewichts-Verhältnis.", 76, 24, 94),
    ("Su-57 Felon", "Russland", 2020, "Kampfjets", "Classified", 42000000, "Russischer Stealth-Jäger der fünften Generation mit begrenzter Stückzahl.", 95, 34, 97),
    ("B-52 Stratofortress", "USA", 1955, "Bomber", "Epic", 84000000, "Strategischer Langstreckenbomber mit ungewöhnlich langer Dienstzeit.", 93, 22, 84),
    ("B-2 Spirit", "USA", 1997, "Bomber", "Mythic", 2100000000, "Stealth-Bomber für tiefes Eindringen in stark verteidigte Lufträume.", 100, 28, 90),
    ("Tu-160 Blackjack", "Sowjetunion", 1987, "Bomber", "Legendary", 250000000, "Überschallfähiger strategischer Bomber mit variabler Flügelgeometrie.", 96, 24, 99),
    ("AH-64 Apache", "USA", 1986, "Hubschrauber", "Epic", 35000000, "Kampfhubschrauber mit Longbow-Radar und präzisen Panzerabwehrwaffen.", 89, 36, 72),
    ("Mi-24 Hind", "Sowjetunion", 1972, "Hubschrauber", "Rare", 12000000, "Schwer bewaffneter Kampf- und Transporthubschrauber.", 79, 42, 68),
    ("UH-60 Black Hawk", "USA", 1979, "Hubschrauber", "Uncommon", 21000000, "Taktischer Transporthubschrauber für Luftbeweglichkeit und Rettung.", 35, 30, 74),
    ("HMS Dreadnought", "Vereinigtes Königreich", 1906, "Kriegsschiffe", "Legendary", 9000000, "Revolutionäres Schlachtschiff, das eine neue Ära der Marine einleitete.", 88, 89, 39),
    ("Arleigh Burke-class Destroyer", "USA", 1991, "Kriegsschiffe", "Epic", 1800000000, "Aegis-Zerstörer mit starker Luftabwehr und Mehrzweckbewaffnung.", 91, 64, 56),
    ("Admiral Kuznetsov", "Russland", 1990, "Kriegsschiffe", "Rare", 2500000000, "Russischer Flugzeugträger mit wechselvoller Einsatzgeschichte.", 75, 68, 54),
    ("Type 055 Destroyer", "China", 2020, "Kriegsschiffe", "Legendary", 950000000, "Moderner chinesischer Lenkwaffenzerstörer mit großer VLS-Kapazität.", 94, 70, 56),
    ("USS Virginia SSN", "USA", 2004, "U-Boote", "Legendary", 3200000000, "Nuklear angetriebenes Jagd-U-Boot für Aufklärung und Präzisionsschläge.", 90, 72, 65),
    ("Type 212A", "Deutschland", 2005, "U-Boote", "Epic", 650000000, "Leises dieselelektrisches U-Boot mit Brennstoffzellenantrieb.", 75, 58, 52),
    ("Typhoon-class Submarine", "Sowjetunion", 1981, "U-Boote", "Mythic", 3000000000, "Größte je gebaute U-Boot-Klasse, ausgelegt für strategische Abschreckung.", 97, 82, 49),
    ("XM1202 MCS", "USA", 2009, "Kampfpanzer", "Prototype", 18000000, "Abgebrochener Future-Combat-Systems-Prototyp für ein leichtes Kampffahrzeug.", 83, 48, 82),
    ("Object 195", "Russland", 2010, "Kampfpanzer", "Prototype", 25000000, "Experimenteller russischer Panzerentwurf mit unbemanntem Turm.", 96, 89, 70),
    ("YF-23 Black Widow II", "USA", 1990, "Kampfjets", "Prototype", 120000000, "Stealth-Prototyp im ATF-Wettbewerb, schnell und schwer erfassbar.", 93, 30, 100),
    ("SR-71 Blackbird", "USA", 1966, "Kampfjets", "Classified", 34000000, "Extrem schneller strategischer Aufklärer mit ikonischem Tarnprofil.", 20, 24, 100),
]

CRATES = [
    ("Standard Crate", 100, 1, "Solide Einstiegskiste mit Fahrzeugen aller Klassen.", "{}", {"Common": 58, "Uncommon": 25, "Rare": 12, "Epic": 4, "Legendary": 0.8, "Mythic": 0.15, "Classified": 0.04, "Prototype": 0.01}),
    ("NATO Crate", 180, 2, "Fahrzeuge aus NATO-Ländern und westlichen Partnern.", '{"countries":["USA","Deutschland","Vereinigtes Königreich","Deutschland/Niederlande","Europa","Schweden","Israel","Südkorea"]}', {"Common": 45, "Uncommon": 27, "Rare": 17, "Epic": 8, "Legendary": 2.4, "Mythic": 0.5, "Classified": 0.08, "Prototype": 0.02}),
    ("Warsaw Pact Crate", 180, 3, "Sowjetische und russische Fahrzeuge aus mehreren Epochen.", '{"countries":["Sowjetunion","Russland"]}', {"Common": 47, "Uncommon": 28, "Rare": 16, "Epic": 7, "Legendary": 1.5, "Mythic": 0.35, "Classified": 0.1, "Prototype": 0.05}),
    ("Air Force Crate", 260, 4, "Jets, Bomber und Hubschrauber mit höherem Risiko.", '{"classes":["Kampfjets","Bomber","Hubschrauber"]}', {"Common": 20, "Uncommon": 22, "Rare": 25, "Epic": 18, "Legendary": 10, "Mythic": 3.5, "Classified": 1, "Prototype": 0.5}),
    ("Naval Crate", 260, 5, "Kriegsschiffe und U-Boote für maritime Sammler.", '{"classes":["Kriegsschiffe","U-Boote"]}', {"Common": 16, "Uncommon": 20, "Rare": 24, "Epic": 20, "Legendary": 14, "Mythic": 4.5, "Classified": 1, "Prototype": 0.5}),
    ("Cold War Crate", 220, 6, "Historische Fahrzeuge aus der Hochphase des Kalten Kriegs.", '{"year_max":1991}', {"Common": 38, "Uncommon": 27, "Rare": 20, "Epic": 10, "Legendary": 3.8, "Mythic": 0.9, "Classified": 0.25, "Prototype": 0.05}),
    ("Modern Warfare Crate", 320, 8, "Moderne Plattformen ab 1992 mit besseren High-End-Chancen.", '{"year_min":1992}', {"Common": 20, "Uncommon": 23, "Rare": 25, "Epic": 18, "Legendary": 10, "Mythic": 2.7, "Classified": 0.9, "Prototype": 0.4}),
    ("Prototype Crate", 600, 12, "Teure Spezialkiste für Prototypen und streng seltene Funde.", '{"rarities":["Prototype","Classified","Mythic","Legendary","Epic"]}', {"Epic": 42, "Legendary": 28, "Mythic": 16, "Classified": 8, "Prototype": 6}),
]


class SteelVaultDatabase:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path

    def initialize(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    country TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    vehicle_class TEXT NOT NULL,
                    rarity TEXT NOT NULL,
                    market_value INTEGER NOT NULL,
                    description TEXT NOT NULL,
                    firepower INTEGER NOT NULL,
                    armor INTEGER NOT NULL,
                    speed INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS crates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    cost INTEGER NOT NULL,
                    unlock_level INTEGER NOT NULL,
                    description TEXT NOT NULL,
                    filters TEXT NOT NULL,
                    weights TEXT NOT NULL
                )
                """
            )
            self._seed(conn)

    def _seed(self, conn: sqlite3.Connection) -> None:
        conn.executemany(
            """
            INSERT OR IGNORE INTO vehicles
            (name, country, year, vehicle_class, rarity, market_value, description, firepower, armor, speed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            VEHICLES,
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO crates
            (name, cost, unlock_level, description, filters, weights)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [(name, cost, level, desc, filters, json.dumps(weights)) for name, cost, level, desc, filters, weights in CRATES],
        )

    def get_vehicles(self) -> list[Vehicle]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM vehicles ORDER BY market_value DESC").fetchall()
        return [Vehicle(**dict(row)) for row in rows]

    def get_crates(self) -> list[Crate]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM crates ORDER BY unlock_level, cost").fetchall()
        crates = []
        for row in rows:
            data = dict(row)
            data["weights"] = json.loads(data["weights"])
            crates.append(Crate(**data))
        return crates
