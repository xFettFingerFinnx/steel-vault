import tkinter as tk
from tkinter import messagebox, ttk

from .config import APP_NAME, RARITY_COLORS
from .game import SteelVaultGame
from .models import Crate, Vehicle
from .pixelart import PixelVehicleCard
from .sound import SoundBoard


def format_real_price(amount: int) -> str:
    if amount >= 1_000_000_000:
        return f"${amount / 1_000_000_000:.1f}B".replace(".0B", "B")
    if amount >= 1_000_000:
        return f"${amount / 1_000_000:.1f}M".replace(".0M", "M")
    return f"${amount:,}".replace(",", ".")


class SteelVaultApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1180x760")
        self.minsize(1050, 680)
        self.configure(bg="#0d1116")

        self.game = SteelVaultGame()
        self.sound = SoundBoard()
        self.selected_crate: Crate | None = None
        self.selected_vehicle: Vehicle | None = None

        self._configure_styles()
        self._build_layout()
        self._refresh_all()
        self.card.draw_idle()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#0d1116")
        style.configure("Panel.TFrame", background="#151d24", relief="flat")
        style.configure("TLabel", background="#0d1116", foreground="#d9e3ea", font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background="#0d1116", foreground="#8e9aa4", font=("Segoe UI", 9))
        style.configure("Panel.TLabel", background="#151d24", foreground="#d9e3ea", font=("Segoe UI", 10))
        style.configure("Title.TLabel", background="#0d1116", foreground="#f1b73f", font=("Segoe UI", 26, "bold"))
        style.configure("Header.TLabel", background="#151d24", foreground="#f4f7fb", font=("Segoe UI", 13, "bold"))
        style.configure("Accent.TButton", background="#f1b73f", foreground="#111417", font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#ffd166"), ("disabled", "#4a4332")])
        style.configure("Dark.TButton", background="#22303a", foreground="#f4f7fb", font=("Segoe UI", 10, "bold"), borderwidth=1)
        style.map("Dark.TButton", background=[("active", "#2e4050")])
        style.configure("TNotebook", background="#0d1116", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1a242c", foreground="#aeb9c3", padding=(16, 8), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#273642")], foreground=[("selected", "#f4f7fb")])
        style.configure("Treeview", background="#111820", fieldbackground="#111820", foreground="#d9e3ea", rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background="#1f2b35", foreground="#f4f7fb", font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#33495a")])

    def _build_layout(self) -> None:
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)

        header = ttk.Frame(root)
        header.pack(fill="x", pady=(0, 14))
        ttk.Label(header, text="STEEL VAULT", style="Title.TLabel").pack(side="left")
        self.status = ttk.Label(header, text="", style="Muted.TLabel")
        self.status.pack(side="right", anchor="s")

        body = ttk.Frame(root)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=0, minsize=300)
        body.columnconfigure(1, weight=1)
        body.columnconfigure(2, weight=0, minsize=320)
        body.rowconfigure(0, weight=1)

        self._build_left_panel(body)
        self._build_center_panel(body)
        self._build_right_panel(body)

    def _build_left_panel(self, parent) -> None:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=12)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        ttk.Label(panel, text="COMMAND", style="Header.TLabel").pack(anchor="w")
        self.credits_label = ttk.Label(panel, text="", style="Panel.TLabel", font=("Segoe UI", 16, "bold"))
        self.credits_label.pack(anchor="w", pady=(12, 0))
        self.level_label = ttk.Label(panel, text="", style="Panel.TLabel")
        self.level_label.pack(anchor="w", pady=(8, 0))
        self.xp_canvas = tk.Canvas(panel, height=18, bg="#0f151a", highlightthickness=1, highlightbackground="#33414c")
        self.xp_canvas.pack(fill="x", pady=(8, 18))

        ttk.Label(panel, text="CRATES", style="Header.TLabel").pack(anchor="w", pady=(0, 8))
        self.crate_list = tk.Listbox(
            panel,
            height=11,
            bg="#10171e",
            fg="#d9e3ea",
            selectbackground="#40566a",
            selectforeground="#ffffff",
            highlightthickness=1,
            highlightbackground="#33414c",
            activestyle="none",
            font=("Consolas", 10),
        )
        self.crate_list.pack(fill="x")
        self.crate_list.bind("<<ListboxSelect>>", self._on_crate_select)

        self.crate_info = ttk.Label(panel, text="", style="Panel.TLabel", wraplength=260, justify="left")
        self.crate_info.pack(fill="x", pady=12)

        ttk.Button(panel, text="OPEN CRATE", style="Accent.TButton", command=self._open_crate).pack(fill="x", pady=(8, 8))
        ttk.Button(panel, text="SELL DUPLICATES", style="Dark.TButton", command=self._sell_duplicates).pack(fill="x", pady=(0, 8))
        ttk.Button(panel, text="SOUND ON/OFF", style="Dark.TButton", command=self._toggle_sound).pack(fill="x")

    def _build_center_panel(self, parent) -> None:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=12)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.rowconfigure(2, weight=1)
        panel.columnconfigure(0, weight=1)

        ttk.Label(panel, text="CRATE CHAMBER", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        self.card = PixelVehicleCard(panel, width=450, height=260)
        self.card.grid(row=1, column=0, sticky="ew", pady=12)

        self.result_title = ttk.Label(panel, text="Bereit fuer Pulls.", style="Panel.TLabel", font=("Segoe UI", 14, "bold"))
        self.result_title.grid(row=2, column=0, sticky="nw", pady=(2, 0))
        self.result_text = tk.Text(
            panel,
            height=10,
            bg="#10171e",
            fg="#cbd6df",
            insertbackground="#f4f7fb",
            relief="flat",
            wrap="word",
            font=("Segoe UI", 10),
        )
        self.result_text.grid(row=3, column=0, sticky="nsew", pady=(10, 0))
        self.result_text.insert("1.0", "Wähle eine Crate und oeffne sie, um Fahrzeuge zu sammeln.")
        self.result_text.configure(state="disabled")

    def _build_right_panel(self, parent) -> None:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=12)
        panel.grid(row=0, column=2, sticky="nsew", padx=(12, 0))
        panel.rowconfigure(1, weight=1)
        panel.columnconfigure(0, weight=1)

        ttk.Label(panel, text="COLLECTION", style="Header.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.collection = ttk.Treeview(panel, columns=("count", "rarity", "class"), show="tree headings", selectmode="browse")
        self.collection.heading("#0", text="Vehicle")
        self.collection.heading("count", text="x")
        self.collection.heading("rarity", text="Rarity")
        self.collection.heading("class", text="Class")
        self.collection.column("#0", width=155)
        self.collection.column("count", width=38, anchor="center")
        self.collection.column("rarity", width=82)
        self.collection.column("class", width=86)
        self.collection.grid(row=1, column=0, sticky="nsew")
        self.collection.bind("<<TreeviewSelect>>", self._on_collection_select)

        self.detail = ttk.Label(panel, text="", style="Panel.TLabel", wraplength=290, justify="left")
        self.detail.grid(row=2, column=0, sticky="ew", pady=(12, 0))

    def _refresh_all(self) -> None:
        self._refresh_stats()
        self._refresh_crates()
        self._refresh_collection()

    def _refresh_stats(self) -> None:
        owned, total = self.game.collection_count()
        self.credits_label.configure(text=f"{self.game.save.credits:,} Credits".replace(",", "."))
        self.level_label.configure(text=f"Level {self.game.save.level} | Pulls {self.game.save.pulls} | Sammlung {owned}/{total}")
        self.status.configure(text=f"Save: JSON | Database: SQLite | Sound: {'ON' if self.sound.enabled else 'OFF'}")
        self._draw_xp_bar()

    def _draw_xp_bar(self) -> None:
        self.xp_canvas.delete("all")
        width = max(1, self.xp_canvas.winfo_width())
        needed = self.game.xp_needed()
        fill = int(width * min(1, self.game.save.xp / needed))
        self.xp_canvas.create_rectangle(0, 0, width, 18, fill="#0f151a", outline="")
        self.xp_canvas.create_rectangle(0, 0, fill, 18, fill="#f1b73f", outline="")
        self.xp_canvas.create_text(width // 2, 9, text=f"XP {self.game.save.xp}/{needed}", fill="#f4f7fb", font=("Consolas", 9, "bold"))

    def _refresh_crates(self) -> None:
        self.crate_list.delete(0, "end")
        for crate in self.game.crates:
            marker = "OK" if self.game.is_crate_unlocked(crate) else f"L{crate.unlock_level}"
            self.crate_list.insert("end", f"[{marker}] {crate.name} - {crate.cost} CR")
        if self.selected_crate is None and self.game.crates:
            self.crate_list.selection_set(0)
            self._set_selected_crate(self.game.crates[0])

    def _refresh_collection(self) -> None:
        for item in self.collection.get_children():
            self.collection.delete(item)
        for vehicle, count in self.game.collection_items():
            self.collection.insert("", "end", iid=str(vehicle.id), text=vehicle.name, values=(count, vehicle.rarity, vehicle.vehicle_class))

    def _on_crate_select(self, _event) -> None:
        selection = self.crate_list.curselection()
        if not selection:
            return
        self._set_selected_crate(self.game.crates[selection[0]])

    def _set_selected_crate(self, crate: Crate) -> None:
        self.selected_crate = crate
        state = "Unlocked" if self.game.is_crate_unlocked(crate) else f"Unlocks at Level {crate.unlock_level}"
        weights = ", ".join(f"{rarity}:{weight}%" for rarity, weight in crate.weights.items())
        self.crate_info.configure(text=f"{crate.name}\n{state}\nCost: {crate.cost} Credits\n{crate.description}\n\nOdds: {weights}")

    def _open_crate(self) -> None:
        if self.selected_crate is None:
            return
        vehicle, message = self.game.pull(self.selected_crate)
        if vehicle is None:
            self.sound.play_error()
            messagebox.showinfo(APP_NAME, message)
            return

        self.sound.play_pull()
        if vehicle.rarity in {"Legendary", "Mythic", "Classified", "Prototype"}:
            self.sound.play_rare()
        self.card.animate_reveal(vehicle)
        self._show_vehicle_details(vehicle, message)
        self._refresh_all()

    def _show_vehicle_details(self, vehicle: Vehicle, message: str = "") -> None:
        color = RARITY_COLORS[vehicle.rarity]
        self.result_title.configure(text=f"{vehicle.name} | {vehicle.rarity}", foreground=color)
        text = (
            f"{message}\n\n"
            f"Herkunft: {vehicle.country}\n"
            f"Baujahr: {vehicle.year}\n"
            f"Klasse: {vehicle.vehicle_class}\n"
            f"Echter Preis: {format_real_price(vehicle.market_value)}\n"
            f"Verkaufswert: {self.game.vehicle_sell_value(vehicle)} Credits\n\n"
            f"{vehicle.description}\n\n"
            f"Stats: Feuerkraft {vehicle.firepower} | Panzerung {vehicle.armor} | Geschwindigkeit {vehicle.speed}"
        ).replace(",", ".")
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", text)
        self.result_text.configure(state="disabled")

    def _sell_duplicates(self) -> None:
        sold, earned, _points = self.game.sell_duplicates()
        if not sold:
            self.sound.play_error()
            messagebox.showinfo(APP_NAME, "Keine Duplikate zum Verkaufen.")
            return
        self.sound.play_sell()
        messagebox.showinfo(APP_NAME, f"{sold} Duplikate verkauft.\n+{earned} Credits")
        self._refresh_all()

    def _toggle_sound(self) -> None:
        self.sound.toggle()
        self._refresh_stats()

    def _on_collection_select(self, _event) -> None:
        selection = self.collection.selection()
        if not selection:
            return
        vehicle = self.game.vehicles[int(selection[0])]
        count = self.game.save.inventory.get(str(vehicle.id), 0)
        self.card.show_vehicle(vehicle)
        self.detail.configure(
            text=(
                f"{vehicle.name}\n"
                f"{vehicle.country}, {vehicle.year}\n"
                f"{vehicle.rarity} | x{count}\n"
                f"Echter Preis: {format_real_price(vehicle.market_value)}\n"
                f"Verkaufswert: {self.game.vehicle_sell_value(vehicle)} Credits\n\n"
                f"{vehicle.description}"
            ).replace(",", ".")
        )
        self._show_vehicle_details(vehicle, "Sammlungsarchiv geöffnet.")


def run_app() -> None:
    app = SteelVaultApp()
    app.mainloop()
