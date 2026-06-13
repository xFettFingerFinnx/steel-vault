import random
import tkinter as tk

from .config import CLASS_ICONS, RARITY_COLORS
from .models import Vehicle


class PixelVehicleCard(tk.Canvas):
    def __init__(self, master, width=380, height=240, **kwargs):
        super().__init__(
            master,
            width=width,
            height=height,
            bg="#11171d",
            highlightthickness=1,
            highlightbackground="#354655",
            **kwargs,
        )
        self.width = width
        self.height = height
        self.vehicle: Vehicle | None = None
        self.scan_line = 0
        self.after_id = None

    def show_vehicle(self, vehicle: Vehicle) -> None:
        self.vehicle = vehicle
        self._draw_card(vehicle, reveal=1.0)

    def animate_reveal(self, vehicle: Vehicle, done=None) -> None:
        self.vehicle = vehicle
        frames = 18

        def step(frame: int) -> None:
            reveal = frame / frames
            self._draw_card(vehicle, reveal)
            if frame < frames:
                self.after_id = self.after(28, lambda: step(frame + 1))
            elif done:
                done()

        step(0)

    def draw_idle(self) -> None:
        self.delete("all")
        self.create_rectangle(8, 8, self.width - 8, self.height - 8, outline="#354655", fill="#141c23")
        self.create_text(self.width // 2, 86, text="STEEL VAULT", fill="#d6e1ea", font=("Consolas", 24, "bold"))
        self.create_text(self.width // 2, 122, text="CRATE TERMINAL READY", fill="#7f8c95", font=("Consolas", 11))
        for x in range(42, self.width - 42, 18):
            shade = "#26323d" if x % 36 else "#40505e"
            self.create_rectangle(x, 164, x + 10, 176, fill=shade, outline="")

    def _draw_card(self, vehicle: Vehicle, reveal: float) -> None:
        self.delete("all")
        rarity_color = RARITY_COLORS[vehicle.rarity]
        jitter = int((1.0 - reveal) * 10)
        ox = random.randint(-jitter, jitter) if jitter else 0

        self.create_rectangle(8, 8, self.width - 8, self.height - 8, outline=rarity_color, fill="#131b22", width=2)
        self.create_rectangle(18, 18, self.width - 18, 58, fill="#1e2a33", outline="")
        self.create_text(30, 30, anchor="w", text=vehicle.name.upper(), fill="#f4f7fb", font=("Consolas", 15, "bold"))
        self.create_text(self.width - 28, 31, anchor="e", text=vehicle.rarity, fill=rarity_color, font=("Consolas", 12, "bold"))

        self._draw_vehicle_shape(vehicle, 54 + ox, 78, rarity_color)

        visible_h = int((self.height - 154) * reveal)
        self.create_rectangle(18, 158, self.width - 18, 158 + visible_h, fill="#18222a", outline="")
        if reveal > 0.35:
            self.create_text(30, 172, anchor="w", text=f"{vehicle.country} | {vehicle.year} | {vehicle.vehicle_class}", fill="#aeb9c3", font=("Consolas", 10))
        if reveal > 0.55:
            self._bar(30, 194, "FIRE", vehicle.firepower, "#ff6b61")
            self._bar(150, 194, "ARM", vehicle.armor, "#62a9ff")
            self._bar(270, 194, "SPD", vehicle.speed, "#66d18f")

        self.scan_line = (self.scan_line + 8) % self.height
        self.create_rectangle(10, self.scan_line, self.width - 10, self.scan_line + 2, fill="#ffffff", outline="", stipple="gray75")

    def _draw_vehicle_shape(self, vehicle: Vehicle, x: int, y: int, color: str) -> None:
        icon = CLASS_ICONS.get(vehicle.vehicle_class, "MIL")
        if vehicle.vehicle_class in {"Kampfjets", "Bomber"}:
            self._draw_aircraft(x, y, color, bomber=vehicle.vehicle_class == "Bomber")
        elif vehicle.vehicle_class == "Hubschrauber":
            self._draw_helicopter(x, y, color)
        elif vehicle.vehicle_class in {"Kriegsschiffe", "U-Boote"}:
            self._draw_ship(x, y, color, submarine=vehicle.vehicle_class == "U-Boote")
        else:
            self._draw_armor(x, y, color, artillery=vehicle.vehicle_class == "Artillerie")
        self.create_text(self.width - 44, 120, text=icon, fill=color, font=("Consolas", 19, "bold"))

    def _draw_armor(self, x: int, y: int, color: str, artillery=False) -> None:
        self.create_rectangle(x + 18, y + 58, x + 220, y + 86, fill="#2d3a43", outline=color, width=2)
        for i in range(7):
            self.create_rectangle(x + 30 + i * 26, y + 66, x + 45 + i * 26, y + 80, fill="#10161b", outline="#61707d")
        self.create_rectangle(x + 68, y + 30, x + 138, y + 62, fill="#51616c", outline=color, width=2)
        barrel = 112 if artillery else 88
        self.create_rectangle(x + 136, y + 41, x + 136 + barrel, y + 49, fill=color, outline="")
        self.create_rectangle(x + 28, y + 50, x + 82, y + 63, fill="#43515a", outline="")

    def _draw_aircraft(self, x: int, y: int, color: str, bomber=False) -> None:
        body_len = 230 if bomber else 190
        self.create_rectangle(x + 30, y + 58, x + body_len, y + 72, fill="#b7c2c9", outline=color, width=2)
        self.create_polygon(x + body_len, y + 58, x + body_len + 34, y + 65, x + body_len, y + 72, fill=color, outline="")
        self.create_polygon(x + 92, y + 54, x + 150, y + 18, x + 170, y + 58, fill="#586975", outline=color)
        self.create_polygon(x + 92, y + 76, x + 150, y + 114, x + 170, y + 72, fill="#42505a", outline=color)
        self.create_polygon(x + 40, y + 58, x + 18, y + 36, x + 64, y + 58, fill="#586975", outline=color)

    def _draw_helicopter(self, x: int, y: int, color: str) -> None:
        self.create_rectangle(x + 66, y + 22, x + 168, y + 27, fill=color, outline="")
        self.create_rectangle(x + 114, y + 16, x + 120, y + 43, fill=color, outline="")
        self.create_oval(x + 58, y + 50, x + 156, y + 88, fill="#566774", outline=color, width=2)
        self.create_rectangle(x + 146, y + 63, x + 232, y + 72, fill="#566774", outline=color)
        self.create_rectangle(x + 226, y + 48, x + 232, y + 88, fill=color, outline="")
        self.create_line(x + 80, y + 94, x + 160, y + 94, fill="#9aa4ad", width=3)

    def _draw_ship(self, x: int, y: int, color: str, submarine=False) -> None:
        if submarine:
            self.create_oval(x + 35, y + 56, x + 245, y + 96, fill="#2f3c46", outline=color, width=2)
            self.create_rectangle(x + 122, y + 34, x + 150, y + 60, fill="#5a6872", outline=color)
        else:
            self.create_polygon(x + 28, y + 78, x + 238, y + 78, x + 208, y + 112, x + 62, y + 112, fill="#2f3c46", outline=color)
            self.create_rectangle(x + 96, y + 46, x + 158, y + 78, fill="#5a6872", outline=color)
            self.create_rectangle(x + 168, y + 58, x + 224, y + 64, fill=color, outline="")

    def _bar(self, x: int, y: int, label: str, value: int, color: str) -> None:
        self.create_text(x, y, anchor="w", text=label, fill="#8e9aa4", font=("Consolas", 8, "bold"))
        self.create_rectangle(x, y + 12, x + 86, y + 20, fill="#0e1318", outline="#303c46")
        self.create_rectangle(x, y + 12, x + int(86 * value / 100), y + 20, fill=color, outline="")

