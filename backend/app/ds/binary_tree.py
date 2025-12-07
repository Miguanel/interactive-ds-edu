# backend/app/ds/binary_tree.py
"""
Binary Search Tree (BST)

* Każdy węzeł zawiera: klucz (int), lewy i prawy wskaźnik.
* Obsługuje: insert, delete, search, inorder/preorder/postorder traversals,
  height, clear oraz przybliżone zużycie pamięci.
* Metoda `get_state()` przygotowuje dane do wizualizacji w Bokeh:
  lista węzłów z ich pozycjami (x, y) oraz połączeniami (parent → child).
"""

from __future__ import annotations
from typing import Optional, List, Dict, Any, Tuple


class TreeNode:
    __slots__ = ("node_id", "key", "left", "right", "parent")
    _id_counter: int = 0

    def __init__(self, key: int, parent: Optional["TreeNode"] = None):
        self.node_id: int = TreeNode._id_counter
        TreeNode._id_counter += 1
        self.key: int = key
        self.left: Optional["TreeNode"] = None
        self.right: Optional["TreeNode"] = None
        self.parent: Optional["TreeNode"] = parent


class BinarySearchTree:
    """
    Minimalny BST – operacje w O(log n) w średnim przypadku,
    O(n) w najgorszym (gdy drzewo jest łańcuchem).
    """

    def __init__(self) -> None:
        self.root: Optional[TreeNode] = None
        self._nodes: Dict[int, TreeNode] = {}   # mapowanie node_id → obiekt (do UI)

    # -------------------------------------------------
    # INSERT
    # -------------------------------------------------
    def insert(self, key: int) -> int:
        """Wstawia nowy klucz i zwraca `node_id` utworzonego węzła."""
        if self.root is None:
            new_node = TreeNode(key)
            self.root = new_node
            self._nodes[new_node.node_id] = new_node
            return new_node.node_id

        cur = self.root
        parent: Optional[TreeNode] = None
        while cur:
            parent = cur
            if key < cur.key:
                cur = cur.left
            elif key > cur.key:
                cur = cur.right
            else:
                # klucz już istnieje – nie dodajemy duplikatu
                return cur.node_id

        new_node = TreeNode(key, parent=parent)
        if key < parent.key:          # type: ignore[union-attr]
            parent.left = new_node
        else:
            parent.right = new_node
        self._nodes[new_node.node_id] = new_node
        return new_node.node_id

    # -------------------------------------------------
    # SEARCH
    # -------------------------------------------------
    def _find_node(self, key: int) -> Optional[TreeNode]:
        cur = self.root
        while cur:
            if key == cur.key:
                return cur
            cur = cur.left if key < cur.key else cur.right
        return None

    def search(self, key: int) -> Optional[int]:
        """Zwraca `node_id` znalezionego węzła lub None."""
        node = self._find_node(key)
        return node.node_id if node else None

    # -------------------------------------------------
    # DELETE
    # -------------------------------------------------
    def delete(self, key: int) -> bool:
        """Usuwa węzeł o danym kluczu. Zwraca True, jeżeli usunięto."""
        node = self._find_node(key)
        if node is None:
            return False

        # 3 przypadki: 0, 1 lub 2 dzieci
        if node.left is None and node.right is None:          # leaf
            self._replace_node_in_parent(node, None)
        elif node.left is None:                               # tylko prawy
            self._replace_node_in_parent(node, node.right)
        elif node.right is None:                              # tylko lewy
            self._replace_node_in_parent(node, node.left)
        else:                                                 # dwa dzieci
            # znajdź następnika (najmniejszy w prawej poddrzewie)
            successor = self._minimum_node(node.right)
            # zamień klucz (zachowujemy ten sam node_id w UI)
            node.key = successor.key
            # usuwamy następnika (ma co najwyżej prawe dziecko)
            self._replace_node_in_parent(successor, successor.right)

        # usuwamy ze słownika
        del self._nodes[node.node_id]
        return True

    def _replace_node_in_parent(self, node: TreeNode, new_child: Optional[TreeNode]) -> None:
        """Podmienia `node` w jego rodzicu na `new_child`."""
        if node.parent is None:
            self.root = new_child
        elif node.parent.left is node:
            node.parent.left = new_child
        else:
            node.parent.right = new_child
        if new_child:
            new_child.parent = node.parent

    def _minimum_node(self, start: TreeNode) -> TreeNode:
        cur = start
        while cur.left:
            cur = cur.left
        return cur

    # -------------------------------------------------
    # TRAVERSALS – zwracają listę kluczy
    # -------------------------------------------------
    def inorder(self) -> List[int]:
        out: List[int] = []
        self._inorder(self.root, out)
        return out

    def _inorder(self, node: Optional[TreeNode], out: List[int]) -> None:
        if node:
            self._inorder(node.left, out)
            out.append(node.key)
            self._inorder(node.right, out)

    def preorder(self) -> List[int]:
        out: List[int] = []
        self._preorder(self.root, out)
        return out

    def _preorder(self, node: Optional[TreeNode], out: List[int]) -> None:
        if node:
            out.append(node.key)
            self._preorder(node.left, out)
            self._preorder(node.right, out)

    def postorder(self) -> List[int]:
        out: List[int] = []
        self._postorder(self.root, out)
        return out

    def _postorder(self, node: Optional[TreeNode], out: List[int]) -> None:
        if node:
            self._postorder(node.left, out)
            self._postorder(node.right, out)
            out.append(node.key)

    # -------------------------------------------------
    # METRYKI
    # -------------------------------------------------
    def height(self) -> int:
        """Zwraca wysokość drzewa (liczba krawędzi od root do najgłębszego liścia)."""
        return self._height(self.root)

    def _height(self, node: Optional[TreeNode]) -> int:
        if node is None:
            return -1           # wysokość pustego drzewa = -1 (zgodnie z definicją)
        return 1 + max(self._height(node.left), self._height(node.right))

    def size(self) -> int:
        return len(self._nodes)

    def approx_memory(self) -> int:
        """
        Szacujemy:
            - każdy węzeł: node_id (8), key (8), left (8), right (8), parent (8) = 40 B
        """
        return self.size() * 40

    # -------------------------------------------------
    # CLEAR
    # -------------------------------------------------
    def clear(self) -> None:
        self.root = None
        self._nodes.clear()

    # -------------------------------------------------
    # STATE – przygotowanie danych do Bokeh
    # -------------------------------------------------
    def get_state(self) -> Dict[str, Any]:
        """
        Zwraca słownik:
        {
            "nodes": [{ "node_id":…, "key":…, "x":…, "y":… }],
            "edges": [{ "start_id":…, "end_id":… }, …]   # od rodzica do dziecka
        }
        Pozycje (x, y) wyznaczane są prostą rekurencyjną metodą layoutu,
        dzięki czemu w UI drzewo jest wyświetlane ładnie.
        """
        nodes: List[Dict[str, Any]] = []
        edges: List[Dict[str, int]] = []
        if self.root is None:
            return {"nodes": nodes, "edges": edges}

        # layout: poziomy odległość 100 px, pionowy krok 80 px
        def dfs(node: TreeNode, depth: int, x_offset: int) -> int:
            """Zwraca x‑koordynat środka poddrzewa oraz wypełnia listy nodes/edges."""
            # najpierw obliczamy pozycje lewej i prawej poddrzewa
            left_x = x_offset
            if node.left:
                left_x = dfs(node.left, depth + 1, x_offset)

            # odległość pomiędzy węzłami w jednym poziomie
            gap = 80

            # pozycja prawej poddrzewa – zaczynamy po lewej + szerokość poddrzewa + gap
            right_x = left_x + gap
            if node.right:
                right_x = dfs(node.right, depth + 1, left_x + gap)

            # współrzędna x naszego węzła – środek między lewą i prawą poddrzewą
            cur_x = (left_x + right_x) // 2

            nodes.append(
                {
                    "node_id": node.node_id,
                    "key": node.key,
                    "x": cur_x,
                    "y": depth * 100,          # wysokość poziomu
                }
            )
            if node.parent:
                edges.append(
                    {"start_id": node.parent.node_id, "end_id": node.node_id}
                )
            return cur_x

        dfs(self.root, depth=0, x_offset=0)
        return {"nodes": nodes, "edges": edges}
