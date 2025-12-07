# backend/app/services/queue_service.py
"""
Warstwa pośrednicząca – pozwala routerowi na czyste wywołania.
Utrzymujemy **jedną** instancję kolejki w całym serwerze.
"""

from typing import List, Dict, Any

from app.ds.queue import Queue


class QueueService:
    """Singleton‑style – pojedynczy obiekt kolejki na całym serwerze."""
    def __init__(self) -> None:
        self._queue = Queue()

    # -----------------------------------------------------------------
    #  PODSTAWOWE OPERACJE
    # -----------------------------------------------------------------
    def enqueue(self, value: int) -> int:
        return self._queue.enqueue(value)

    def dequeue(self) -> int:
        return self._queue.dequeue()

    def peek(self) -> int:
        return self._queue.peek()

    # -----------------------------------------------------------------
    #  METRYKI / INFO
    # -----------------------------------------------------------------
    def size(self) -> int:
        return self._queue.size()

    def is_empty(self) -> bool:
        return self._queue.is_empty()

    def clear(self) -> None:
        self._queue.clear()

    # -----------------------------------------------------------------
    #  STATE – do wizualizacji w frontendzie
    # -----------------------------------------------------------------
    def get_state(self) -> List[Dict[str, Any]]:
        """Zwraca listę węzłów w kolejności od frontu do tyłu."""
        return self._queue.get_state()

    # -----------------------------------------------------------------
    #  PRZYBLIŻONE ZAJĘCIE PAMIĘCI
    # -----------------------------------------------------------------
    def approx_memory(self) -> int:
        return self._queue.approx_memory()
