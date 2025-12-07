import pytest
from app.services.list_service import ListService

@pytest.fixture
def service():
    return ListService()

def test_insert_head(service):
    node_id = service.insert(value=10, after_id=None)
    state = service.get_state()
    assert len(state) == 1
    assert state[0]["node_id"] == node_id
    assert state[0]["value"] == 10
    assert state[0]["next_id"] is None

def test_insert_after(service):
    head = service.insert(value=1)
    second = service.insert(value=2, after_id=head)
    third = service.insert(value=3, after_id=second)

    state = service.get_state()
    ids = [node["node_id"] for node in state]
    values = [node["value"] for node in state]
    nexts = [node["next_id"] for node in state]

    assert values == [1, 2, 3]
    assert nexts == [ids[1], ids[2], None]

def test_delete_middle(service):
    head = service.insert(value=1)
    second = service.insert(value=2, after_id=head)
    third = service.insert(value=3, after_id=second)

    service.delete(second)
    state = service.get_state()
    assert len(state) == 2
    assert state[0]["value"] == 1
    assert state[0]["next_id"] == state[1]["node_id"]
    assert state[1]["value"] == 3
    assert state[1]["next_id"] is None
