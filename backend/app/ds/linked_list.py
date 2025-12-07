from __future__ import annotations
from typing import Optional, Dict, List

class ListNode:
    __slots__ = ("node_id", "value", "next")
    _id_counter = 0

    def __init__(self, value: int):
        self.node_id: int = ListNode._id_counter
        ListNode._id_counter += 1
        self.value: int = value
        self.next: Optional[ListNode] = None


class SinglyLinkedList:
    """
    Minimalna implementacja listy jednokierunkowej z metodami
    insert (after_id) oraz delete (by node_id) oraz pobieraniem stanu.
    """

    def __init__(self) -> None:
        self.head: Optional[ListNode] = None
        self._nodes: Dict[int, ListNode] = {}

    # -----------------------------------------------------------------
    #  INSERT
    # -----------------------------------------------------------------
    def insert(self, value: int, after_id: Optional[int] = None) -> int:
        new_node = ListNode(value)
        self._nodes[new_node.node_id] = new_node

        if after_id is None:
            # wstaw na początek
            new_node.next = self.head
            self.head = new_node
            return new_node.node_id

        # szukamy węzła po którym wstawiamy
        after_node = self._nodes.get(after_id)
        if after_node is None:
            raise ValueError(f"Node with id {after_id} not found")
        new_node.next = after_node.next
        after_node.next = new_node
        return new_node.node_id

    # -----------------------------------------------------------------
    #  DELETE
    # -----------------------------------------------------------------
    def delete(self, node_id: int) -> None:
        if not self._nodes:
            raise ValueError("List is empty")

        # specjalny przypadek: usuwamy głowę
        if self.head and self.head.node_id == node_id:
            self.head = self.head.next
            del self._nodes[node_id]
            return

        # przeszukujemy, aby znaleźć poprzednika
        prev = self.head
        while prev and prev.next:
            if prev.next.node_id == node_id:
                to_remove = prev.next
                prev.next = to_remove.next
                del self._nodes[node_id]
                return
            prev = prev.next

        raise ValueError(f"Node with id {node_id} not found")

    # -----------------------------------------------------------------
    #  STATE
    # -----------------------------------------------------------------
    def get_state(self) -> List[Dict[str, int | None]]:
        """
        Zwraca listę słowników reprezentujących węzły w kolejności od head.
        """
        state = []
        node = self.head
        while node:
            state.append(
                {
                    "node_id": node.node_id,
                    "value": node.value,
                    "next_id": node.next.node_id if node.next else None,
                }
            )
            node = node.next
        return state

    # -----------------------------------------------------------------
    #  METRICS (przybliżone)
    # -----------------------------------------------------------------
    def approx_memory(self) -> int:
        """
        Szacujemy zużycie pamięci: każde pole (int, pointer) = 8 bajtów (na 64‑bit).
        Węzeł = node_id (8) + value (8) + next (8) = 24 B.
        """
        return len(self._nodes) * 24
    # -------------------------------------------------
    #  DODATKOWE METODY
    # -------------------------------------------------
    def length(self) -> int:
        """Zwraca liczbę węzłów w liście."""
        return len(self._nodes)

    def clear(self) -> None:
        """Usuwa wszystkie węzły – lista == pusta."""
        self.head = None
        self._nodes.clear()

    def reverse(self) -> None:
        """Odwraca kolejność węzłów (in‑place)."""
        prev = None
        current = self.head
        while current:
            nxt = current.next
            current.next = prev
            prev = current
            current = nxt
        self.head = prev

    def find_by_value(self, value: int) -> Optional[int]:
        """Zwraca `node_id` pierwszego węzła o danej wartości lub None."""
        node = self.head
        while node:
            if node.value == value:
                return node.node_id
            node = node.next
        return None