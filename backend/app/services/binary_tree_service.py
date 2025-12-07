# backend/app/services/binary_tree_service.py
"""
Warstwa pośrednicząca – zapewnia jedną instancję BinarySearchTree w całym serwerze.
Zwraca proste wyniki (int, bool, list) gotowe do serializacji przez Pydantic.
"""

from typing import List, Dict, Any, Optional
from app.ds.binary_tree import BinarySearchTree


class BinaryTreeService:
    def __init__(self) -> None:
        self._tree = BinarySearchTree()

    # -------------------------------------------------
    #  PODSTAWOWE OPERACJE
    # -------------------------------------------------
    def insert(self, key: int) -> int:
        return self._tree.insert(key)

    def delete(self, key: int) -> bool:
        return self._tree.delete(key)

    def search(self, key: int) -> Optional[int]:
        return self._tree.search(key)

    # -------------------------------------------------
    #  TRAVERSALS
    # -------------------------------------------------
    def inorder(self) -> List[int]:
        return self._tree.inorder()

    def preorder(self) -> List[int]:
        return self._tree.preorder()

    def postorder(self) -> List[int]:
        return self._tree.postorder()

    # -------------------------------------------------
    #  METRYKI
    # -------------------------------------------------
    def size(self) -> int:
        return self._tree.size()

    def height(self) -> int:
        return self._tree.height()

    def approx_memory(self) -> int:
        return self._tree.approx_memory()

    # -------------------------------------------------
    #  CLEAR
    # -------------------------------------------------
    def clear(self) -> None:
        self._tree.clear()

    # -------------------------------------------------
    #  STATE – do wizualizacji
    # -------------------------------------------------
    def get_state(self) -> Dict[str, Any]:
        return self._tree.get_state()
