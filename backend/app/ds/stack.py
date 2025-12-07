# backend/app/ds/stack.py
"""
Implementacja stosu (LIFO) jako prostej klasy Python.
Każdy element to węzeł z identyfikatorem, aby móc go wizualizować w UI.
"""

from __future__ import annotations
from typing import Optional, List, Dict


class StackNode:
    """
    Węzeł stosu – jedynie wartość i link do poprzedniego elementu.
    Identyfikator jest potrzebny wyłącznie do wizualizacji i logowania.
    """
    __slots__ = ("node_id", "value", "prev")
    _id_counter: int = 0

    def __init__(self, value: int):
        self.node_id: int = StackNode._id_counter
        StackNode._id_counter += 1
        self.value: int = value
        self.prev: Optional[StackNode] = None


class Stack:
    """Klasyczny stos – operacje push, pop, peek, size, clear."""

    def __init__(self) -> None:
        self._top: Optional[StackNode] = None
        self._nodes: Dict[int, StackNode] = {}

    # -----------------------------------------------------------------
    #  PODSTAWOWE OPERACJE
    # -----------------------------------------------------------------
    def push(self, value: int) -> int:
        """Dodaje nowy element na szczyt stosu i zwraca jego node_id."""
        node = StackNode(value)
        node.prev = self._top
        self._top = node
        self._nodes[node.node_id] = node
        return node.node_id

    def pop(self) -> int:
        """Usuwa i zwraca wartość ze szczytu. Podnosi ValueError, gdy stos jest pusty."""
        if self._top is None:
            raise ValueError("Pop from empty stack")
        node = self._top
        self._top = node.prev
        del self._nodes[node.node_id]
        return node.value

    def peek(self) -> int:
        """Zwraca wartość ze szczytu, nie usuwając jej. """
        if self._top is None:
            raise ValueError("Peek from empty stack")
        return self._top.value

    # -----------------------------------------------------------------
    #  METRYKI / INFORMACJE
    # -----------------------------------------------------------------
    def size(self) -> int:
        """Liczba elementów na stosie."""
        return len(self._nodes)

    def is_empty(self) -> bool:
        return self._top is None

    def clear(self) -> None:
        """Usuwa wszystkie elementy."""
        self._top = None
        self._nodes.clear()

    # -----------------------------------------------------------------
    #  STATE – przydatny do grafiki w UI
    # -----------------------------------------------------------------
    def get_state(self) -> List[Dict[str, int | None]]:
        """
        Zwraca listę węzłów w kolejności od góry (top) w dół.
        Każdy element: { "node_id": int, "value": int, "prev_id": int|None }
        """
        state: List[Dict[str, int | None]] = []
        cur = self._top
        while cur:
            state.append(
                {
                    "node_id": cur.node_id,
                    "value": cur.value,
                    "prev_id": cur.prev.node_id if cur.prev else None,
                }
            )
            cur = cur.prev
        return state

    # -----------------------------------------------------------------
    #  SZACOWANE ZAJĘCIE PAMIĘCI (przybliżone)
    # -----------------------------------------------------------------
    def approx_memory(self) -> int:
        """
        Szacujemy 24 B na węzeł (node_id, value, prev-pointer) → 24 B × liczba elementów
        """
        return self.size() * 24
