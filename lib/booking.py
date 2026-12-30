from dataclasses import dataclass
from datetime import date

@dataclass
class Booking:
    id: int | None
    space_id: int
    user_id: int
    check_in: date
    check_out: date
    guests: int = 1
    status: str = "pending"
