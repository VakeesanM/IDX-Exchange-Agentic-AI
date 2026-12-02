from dataclasses import dataclass, asdict, fields
from pathlib import Path
import json

BASE_DIR = Path(__file__).resolve().parent
SESSION_FILE = BASE_DIR / "memory/memory.json"


@dataclass
class UserSession:
    city: str | None = None
    maxPrice: int | None = None
    beds: int | None = None
    baths: int | None = None
    type: str | None = None
    pool: str | None = None
    lastResults: str | None = None
    query: str | None = None
    asked_perf: bool | False = False



def reset_memory(memory: UserSession) -> UserSession:
    return UserSession()


def update_memormy(memory, field, value):
    setattr(memory, field, value)
    return memory

def save_session(mem: UserSession, path: str = SESSION_FILE) -> None:
    with open(path, "w") as f:
        json.dump(asdict(mem), f, indent=2)


def load_session(path: str = SESSION_FILE) -> UserSession:
    try:
        with open(path) as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return UserSession()
    valid = {f.name for f in fields(UserSession)}
    return UserSession(**{k: v for k, v in data.items() if k in valid})


