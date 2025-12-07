from typing import List, Dict, Any, Optional
from app.ds.linked_list import SinglyLinkedList

class ListService:
    """
    Warstwa usługowa – oddziela logikę aplikacji od danych i od endpointów.
    """

    def __init__(self) -> None:
        self._list = SinglyLinkedList()

    def insert(self, value: int, after_id: int | None = None) -> int:
        """
        Wstaw węzeł i zwróć jego identyfikator.
        """
        return self._list.insert(value, after_id)

    def delete(self, node_id: int) -> None:
        self._list.delete(node_id)

    def get_state(self) -> List[Dict[str, Any]]:
        """
        Zwraca stan listy w formie listy słowników, które można bezpośrednio
        przekształcić w DTO (Data Transfer Object).
        """
        return self._list.get_state()

    def approx_memory(self) -> int:
        return self._list.approx_memory()

    def length(self) -> int:
        return self._list.length()

    def clear(self) -> None:
        self._list.clear()

    def reverse(self) -> None:
        self._list.reverse()

    def find_by_value(self, value: int) -> Optional[int]:
        return self._list.find_by_value(value)