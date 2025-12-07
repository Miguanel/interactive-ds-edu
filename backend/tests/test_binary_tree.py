# backend/tests/test_binary_tree.py
import pytest
from app.services.binary_tree_service import BinaryTreeService


@pytest.fixture
def service():
    return BinaryTreeService()


def test_insert_and_search(service):
    node_id = service.insert(15)
    assert isinstance(node_id, int)
    assert service.search(15) == node_id
    assert service.search(99) is None


def test_duplicate_insert_returns_same_id(service):
    id1 = service.insert(10)
    id2 = service.insert(10)          # duplikat – nie tworzy nowego węzła
    assert id1 == id2


def test_delete(service):
    service.insert(5)
    service.insert(3)
    service.insert(7)
    assert service.delete(3) is True
    assert service.search(3) is None
    # usuwamy nieistniejący klucz
    assert service.delete(999) is False


def test_traversals(service):
    for v in [20, 10, 30, 5, 15, 25, 35]:
        service.insert(v)

    # inorder powinno zwrócić posortowaną listę
    assert service.inorder() == [5, 10, 15, 20, 25, 30, 35]
    # preorder – kolejność wstawiania w BST
    assert service.preorder() == [20, 10, 5, 15, 30, 25, 35]
    # postorder – root na końcu
    assert service.postorder() == [5, 15, 10, 25, 35, 30, 20]


def test_height_and_size(service):
    assert service.height() == -1          # puste drzewo
    service.insert(50)
    assert service.height() == 0
    service.insert(30)
    service.insert(70)
    service.insert(20)
    service.insert(40)
    assert service.height() == 2
    assert service.size() == 5


def test_clear(service):
    for v in [1, 2, 3]:
        service.insert(v)
    service.clear()
    assert service.size() == 0
    assert service.height() == -1
    assert service.inorder() == []
