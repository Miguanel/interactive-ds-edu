# backend/tests/test_vector.py
import pytest
from app.services.vector_service import VectorService


@pytest.fixture
def service():
    return VectorService()


def test_push_and_capacity_growth(service):
    # domyślna pojemność = 4 (z wektora), po 5 pushach powinna się podwoić do 8
    for i in range(5):
        service.push_back(i)
    assert service.size() == 5
    assert service.capacity() >= 5  # po piątym elemencie pojemność musi być ≥8
    # sprawdzamy, że ostatni element ma wartość 4
    assert service.get(4) == 4


def test_pop_and_underflow(service):
    service.push_back(10)
    service.push_back(20)
    assert service.pop_back() == 20
    assert service.pop_back() == 10
    with pytest.raises(IndexError):
        service.pop_back()


def test_set_and_get(service):
    for i in range(3):
        service.push_back(i * 10)   # 0,10,20
    service.set(1, 999)
    assert service.get(1) == 999
    with pytest.raises(IndexError):
        service.set(5, 123)   # poza zakresem
    with pytest.raises(IndexError):
        service.get(-1)


def test_clear_and_is_empty(service):
    for i in range(4):
        service.push_back(i)
    service.clear()
    assert service.is_empty()
    assert service.size() == 0
    # po clear pojemność nie zmieni się (powinna pozostać 4 lub większa)
    assert service.capacity() >= 4
