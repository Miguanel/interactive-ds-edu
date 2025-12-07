# backend/app/ds/queue.py
"""
Kolejka (FIFO) – prosta implementacja oparta na węzłach połączonych
poprzez wskaźnik `next`. Każda operacja jest O(1).
"""

from __future__ import annotations
from typing import Optional, List, Dict


class QueueNode:
    """Węzeł kolejki – przechowuje wartość i wskaźnik do kolejnego elementu."""
    __slots__ = ("node_id", "value", "next")
    _id_counter: int = 0

    def __init__(self, value: int):
        self.node_id: int = QueueNode._id_counter
        QueueNode._id_counter += 1
        self.value: int = value
        self.next: Optional[QueueNode] = None


class Queue:
    """Kolejka FIFO z metodami enqueue, dequeue, peek, size, clear."""
    def __init__(self) -> None:
        self._head: Optional[QueueNode] = None   # element do odczytu (front)
        self._tail: Optional[QueueNode] = None   # element do wstawiania (rear)
        self._nodes: Dict[int, QueueNode] = {}

    # -----------------------------------------------------------------
    #  PODSTAWOWE OPERACJE
    # -----------------------------------------------------------------
    def enqueue(self, value: int) -> int:
        """Dodaje element na koniec kolejki, zwraca jego node_id."""
        node = QueueNode(value)
        self._nodes[node.node_id] = node

        if self._tail is None:          # kolejka była pusta
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        return node.node_id

    def dequeue(self) -> int:
        """Usuwa element z początku kolejki i zwraca jego wartość."""
        if self._head is None:
            raise ValueError("Dequeue from empty queue")

        node = self._head
        self._head = node.next
        if self._head is None:          # kolejka stała się pusta
            self._tail = None

        del self._nodes[node.node_id]
        return node.value

    def peek(self) -> int:
        """Zwraca wartość elementu z początku kolejki (bez usuwania)."""
        if self._head is None:
            raise ValueError("Peek from empty queue")
        return self._head.value

    # -----------------------------------------------------------------
    #  METRYKI / INFO
    # -----------------------------------------------------------------
    def size(self) -> int:
        """Liczba elementów w kolejce."""
        return len(self._nodes)

    def is_empty(self) -> bool:
        return self._head is None

    def clear(self) -> None:
        """Usuwa wszystkie elementy."""
        self._head = self._tail = None
        self._nodes.clear()

    # -----------------------------------------------------------------
    #  STATE – potrzeba przy wizualizacji (front → rear)
    # -----------------------------------------------------------------
    def get_state(self) -> List[Dict[str, int | None]]:
        """
        Zwraca listę węzłów od frontu do tyłu:
        [
            {"node_id": 3, "value": 42, "next_id": 5},
            {"node_id": 5, "value": 17, "next_id": None},
            ...
        ]
        """
        state: List[Dict[str, int | None]] = []
        cur = self._head
        while cur:
            state.append(
                {
                    "node_id": cur.node_id,
                    "value": cur.value,
                    "next_id": cur.next.node_id if cur.next else None,
                }
            )
            cur = cur.next
        return state

    # -----------------------------------------------------------------
    #  PRZYBLIŻONE ZAJĘCIE PAMIĘCI (do MetricsCollector)
    # -----------------------------------------------------------------
    def approx_memory(self) -> int:
        """
        Szacujemy: node_id (8 B) + value (8 B) + next-pointer (8 B) = 24 B/element
        """
        return self.size() * 24
