import datetime
from collections import defaultdict
from typing import Dict

class MetricsCollector:
    """
    Bardzo prosty licznik operacji oraz przybliżone szacowanie pamięci
    (opiera się na metodach `approx_memory` struktur danych).
    """

    def __init__(self) -> None:
        self._op_counts: defaultdict[str, int] = defaultdict(int)
        self._last_update: datetime.datetime = datetime.datetime.utcnow()
        self._estimated_memory: int = 0  # w bajtach

    # -----------------------------------------------------------------
    #  Operacje
    # -----------------------------------------------------------------
    def record_operation(self, op_name: str) -> None:
        self._op_counts[op_name] += 1
        self._last_update = datetime.datetime.utcnow()

    def set_memory_estimate(self, bytes_cnt: int) -> None:
        self._estimated_memory = bytes_cnt
        self._last_update = datetime.datetime.utcnow()

    # -----------------------------------------------------------------
    #  Export
    # -----------------------------------------------------------------
    def export(self) -> Dict:
        return {
            "operation_counts": dict(self._op_counts),
            "estimated_memory_bytes": self._estimated_memory,
            "last_updated": self._last_update.isoformat() + "Z",
        }
