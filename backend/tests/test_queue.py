# backend/tests/test_queue.py
import pytest
from app.services.queue_service import QueueService

@pytest.fixture
def service():
    return QueueService()

def test_enqueue_and_peek(service):
    nid = service.enqueue(10)
    assert isinstance(nid, int)
    assert service.peek() == 10
    assert service.size() == 1

def test_multiple_enqueue_and_dequeue(service):
    service.enqueue(1)
    service.enqueue(2)
    service.enqueue(3)
    assert service.size() == 3
    assert service.dequeue() == 1   # FIFO
    assert service.dequeue() == 2
    assert service.size() == 1
    assert service.peek() == 3

def test_dequeue_empty_raises(service):
    with pytest.raises(ValueError):
        service.dequeue()

def test_clear(service):
    service.enqueue(5)
    service.enqueue(6)
    service.clear()
    assert service.is_empty()
    assert service.size() == 0
    with pytest.raises(ValueError):
        service.peek()
