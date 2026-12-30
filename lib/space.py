from dataclasses import dataclass
from datetime import date

@dataclass
class Space:
    id: int | None
    name: str
    location: str
    description: str
    price: float
    user_id: int
    available_from: date
    available_to: date
    capacity: int = 2
    image_url: str = ""
