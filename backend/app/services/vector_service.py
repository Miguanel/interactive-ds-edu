# backend/app/services/vector_service.py
"""
Warstwa pośrednicząca – umożliwia kontrolerom (routerom) dostęp do jednego
globalnego wektora. Dzięki temu wektor zachowuje swój stan pomiędzy wywołaniami.
"""

from typing import List, Dict, Any
from app.ds.vector import Vector


class VectorService:
    """Singleton – jeden wektor w całej aplikacji."""
    def __init__(self) -> None:
        self._vector = Vector()

    # -------------------------------------------------
    #  PODSTAWOWE OPERACJE
    # -------------------------------------------------
    def push_back(self, value: int) -> int:
        return self._vector.push_back(value)

    def pop_back(self) -> int:
        return self._vector.pop_back()

    def get(self, idx: int) -> int:
        return self._vector.get(idx)

    def set(self, idx: int, value: int) -> None:
        self._vector.set(idx, value)

    def clear(self) -> None:
        self._vector.clear()

    # -------------------------------------------------
    #  INFO / METRYKI
    # -------------------------------------------------
    def size(self) -> int:
        return self._vector.size()

    def capacity(self) -> int:
        return self._vector.capacity()

    def is_empty(self) -> bool:
        return self._vector.is_empty()

    def approx_memory(self) -> int:
        return self._vector.approx_memory()

    # -------------------------------------------------
    #  STATE – do wizualizacji
    # -------------------------------------------------
    def get_state(self) -> List[Dict[str, Any]]:
        return self._vector.get_state()
