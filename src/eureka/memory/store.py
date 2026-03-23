from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from ..models import MemoryRecord


class JsonMemoryStore:
    def __init__(self, path: str | Path = ".eureka-memory.json") -> None:
        self.path = Path(path)

    def load(self) -> list[dict]:
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    def append(self, record: MemoryRecord) -> None:
        data = self.load()
        data.append(asdict(record))
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

