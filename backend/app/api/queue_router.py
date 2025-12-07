# backend/app/api/queue_router.py
"""
Router expose kolejkę w formie REST API.
Zgodny ze stylem innych routerów (list_router, stack_router).
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from pydantic import BaseModel, Field

# --------------------- Schematy ---------------------
class QueueEnqueueRequest(BaseModel):
    value: int = Field(..., description="Wartość, którą ma przyjąć kolejka (enqueue)")


class QueueEnqueueResponse(BaseModel):
    node_id: int
    message: str = Field(default="Value enqueued")


class QueueDequeueResponse(BaseModel):
    value: int
    message: str = Field(default="Value dequeued")


class QueuePeekResponse(BaseModel):
    value: int
    message: str = Field(default="Front value")


class QueueSizeResponse(BaseModel):
    size: int
    message: str = Field(default="Queue size")


class QueueClearResponse(BaseModel):
    message: str = Field(default="Queue cleared")


class QueueNodeDTO(BaseModel):
    node_id: int
    value: int
    next_id: Optional[int] = None


class QueueStateResponse(BaseModel):
    nodes: List[QueueNodeDTO]


# --------------------- Importy aplikacji ---------------------
from app.services.queue_service import QueueService
from app.metrics.collector import MetricsCollector


router = APIRouter(
    prefix="/queue",
    tags=["queue"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Nie znaleziono"}},
)


# --------------------- Dependency Injection ---------------------
# Tworzymy jedną globalną instancję – dzięki temu kolejka zachowuje swój stan
_queue_service = QueueService()


def get_queue_service() -> QueueService:
    return _queue_service


def get_metrics() -> MetricsCollector:
    return MetricsCollector()


# --------------------- ENDPOINTY ---------------------
@router.post(
    "/enqueue",
    response_model=QueueEnqueueResponse,
    status_code=status.HTTP_201_CREATED,
)
def enqueue(
    payload: QueueEnqueueRequest,
    service: QueueService = Depends(get_queue_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Enqueue – wstawia nową wartość na koniec kolejki.
    """
    node_id = service.enqueue(payload.value)
    metrics.record_operation("queue_enqueue")
    return QueueEnqueueResponse(node_id=node_id)


@router.post(
    "/dequeue",
    response_model=QueueDequeueResponse,
    status_code=status.HTTP_200_OK,
)
def dequeue(
    service: QueueService = Depends(get_queue_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Dequeue – usuwa i zwraca wartość z początku kolejki.
    """
    try:
        value = service.dequeue()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    metrics.record_operation("queue_dequeue")
    return QueueDequeueResponse(value=value)


@router.get(
    "/peek",
    response_model=QueuePeekResponse,
    status_code=status.HTTP_200_OK,
)
def peek(
    service: QueueService = Depends(get_queue_service),
):
    """
    Peek – podgląd wartości na początku kolejki (bez usuwania).
    """
    try:
        value = service.peek()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return QueuePeekResponse(value=value)


@router.get(
    "/size",
    response_model=QueueSizeResponse,
    status_code=status.HTTP_200_OK,
)
def size(
    service: QueueService = Depends(get_queue_service),
):
    """Zwraca liczbę elementów w kolejce."""
    return QueueSizeResponse(size=service.size())


@router.post(
    "/clear",
    response_model=QueueClearResponse,
    status_code=status.HTTP_200_OK,
)
def clear(
    service: QueueService = Depends(get_queue_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """Usuwa wszystkie elementy z kolejki."""
    service.clear()
    metrics.record_operation("queue_clear")
    return QueueClearResponse()


@router.get(
    "/state",
    response_model=QueueStateResponse,
    status_code=status.HTTP_200_OK,
)
def state(
    service: QueueService = Depends(get_queue_service),
):
    """
    Zwraca pełny stan kolejki (do wizualizacji w UI).
    """
    return QueueStateResponse(nodes=service.get_state())
