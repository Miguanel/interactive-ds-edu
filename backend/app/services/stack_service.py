# backend/app/services/stack_service.py
"""
Warstwa pośrednicząca między routerem a faktyczną implementacją stosu.
Utrzymuje jedną instancję klasy Stack i udostępnia proste metody.
"""

from typing import List, Dict, Any, Optional

from app.ds.stack import Stack


class StackService:
    """Singleton‑style – w praktyce jedna instancja na cały serwer."""

    def __init__(self) -> None:
        self._stack = Stack()

    # -------------------------------------------------
    #  PODSTAWOWE OPERACJE
    # -------------------------------------------------
    def push(self, value: int) -> int:
        return self._stack.push(value)

    def pop(self) -> int:
        return self._stack.pop()

    def peek(self) -> int:
        return self._stack.peek()

    # -------------------------------------------------
    #  METRYKI / INFO
    # -------------------------------------------------
    def size(self) -> int:
        return self._stack.size()

    def is_empty(self) -> bool:
        return self._stack.is_empty()

    def clear(self) -> None:
        self._stack.clear()

    # -------------------------------------------------
    #  STATE – zwracamy listę węzłów (przyjazne dla UI)
    # -------------------------------------------------
    def get_state(self) -> List[Dict[str, Any]]:
        """
        Zwraca listę słowników w formacie:
        [
            {"node_id": 0, "value": 42, "prev_id": None},
            {"node_id": 1, "value": 7, "prev_id": 0},
            ...
        ]
        """
        return self._stack.get_state()

    # -------------------------------------------------
    #  PRZYBLIŻONE ZAJĘCIE PAMIĘCI (do MetricsCollector)
    # -------------------------------------------------
    def approx_memory(self) -> int:
        return self._stack.approx_memory()
