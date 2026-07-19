"""
models.py
---------
Lightweight dataclasses used for passing structured data between layers
(AI modules, dashboards, API). These are intentionally simple - the source
of truth for persisted data is always the SQLite tables in database.py.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: Optional[int]
    username: str
    role: str
    full_name: str = ""
    language: str = "English"


@dataclass
class ChatMessage:
    role: str  # "user" or "assistant"
    content: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class CrowdReading:
    zone: str
    people_count: int
    density: float          # people per square-meter-equivalent, normalized 0-1 scale also stored
    risk_level: str          # low / medium / high / critical
    capacity_pct: float = 0.0


@dataclass
class Alert:
    alert_type: str          # security / medical / weather / crowd / general
    severity: str             # low / medium / high / critical
    message: str
    zone: str = ""


@dataclass
class RiskAssessment:
    risk_level: str
    summary: str
    recommended_actions: list
    staff_deployment: str
    emergency_suggestion: str


@dataclass
class RouteRequest:
    start: str
    end: str
    wheelchair_accessible: bool = False


@dataclass
class ParkingLot:
    lot_name: str
    total_slots: int
    occupied_slots: int
    lat: float
    lon: float

    @property
    def available(self) -> int:
        return max(self.total_slots - self.occupied_slots, 0)

    @property
    def occupancy_pct(self) -> float:
        return round(100 * self.occupied_slots / self.total_slots, 1) if self.total_slots else 0.0
