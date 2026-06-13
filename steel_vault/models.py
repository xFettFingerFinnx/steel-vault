from dataclasses import dataclass


@dataclass(frozen=True)
class Vehicle:
    id: int
    name: str
    country: str
    year: int
    vehicle_class: str
    rarity: str
    market_value: int
    description: str
    firepower: int
    armor: int
    speed: int


@dataclass(frozen=True)
class Crate:
    id: int
    name: str
    cost: int
    unlock_level: int
    description: str
    filters: str
    weights: dict

