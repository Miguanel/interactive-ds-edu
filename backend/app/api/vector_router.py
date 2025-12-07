# backend/app/api/vector_router.py
"""
REST‑API dla wektora (dynamicznej tablicy).

Endpointy:
    POST   /vector/push   { "value": int }                → indeks nowego elementu
    POST   /vector/pop    – usuwa i zwraca ostatni element
    GET    /vector/get/{idx}
    PUT    /vector/set    { "idx": int, "value": int }    → modyfikuje pozycję
    GET    /vector/size
    GET    /vector/capacity
    POST   /vector/clear
    GET    /vector/state   – pełny opis tablicy (do Bokeh)
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from pydantic import BaseModel, Field

# -------------------- Schematy --------------------
class PushRequest(BaseModel):
    value: int = Field(..., description="Wartość do dodania na koniec")

class PushResponse(BaseModel):
    idx: int
    message: str = Field(default="Value pushed")

class PopResponse(BaseModel):
    value: int
    message: str = Field(default="Value popped")

class SetRequest(BaseModel):
    idx: int = Field(..., description="Indeks (0‑based) do zmiany")
    value: int = Field(..., description="Nowa wartość")

class GetResponse(BaseModel):
    idx: int
    value: int

class SizeResponse(BaseModel):
    size: int
    message: str = Field(default="Current size")

class CapacityResponse(BaseModel):
    capacity: int
    message: str = Field(default="Current capacity")

class ClearResponse(BaseModel):
    message: str = Field(default="Vector cleared")

class SlotDTO(BaseModel):
    idx: int
    value: Optional[int] = None
    used: bool

class StateResponse(BaseModel):
    slots: List[SlotDTO]

# -------------------- Importy aplikacji --------------------
from app.services.vector_service import VectorService
from app.metrics.collector import MetricsCollector

router = APIRouter(
    prefix="/vector",
    tags=["vector"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Nie znaleziono"}},
)

# -------------------- Dependency Injection --------------------
_vector_service = VectorService()          # singleton globalny

def get_vector_service() -> VectorService:
    return _vector_service

def get_metrics() -> MetricsCollector:
    return MetricsCollector()

# -------------------- ENDPOINTY --------------------
@router.post(
    "/push",
    response_model=PushResponse,
    status_code=status.HTTP_201_CREATED,
)
def push(
    payload: PushRequest,
    service: VectorService = Depends(get_vector_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    idx = service.push_back(payload.value)
    metrics.record_operation("vector_push")
    return PushResponse(idx=idx)


@router.post(
    "/pop",
    response_model=PopResponse,
    status_code=status.HTTP_200_OK,
)
def pop(
    service: VectorService = Depends(get_vector_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    try:
        value = service.pop_back()
    except IndexError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    metrics.record_operation("vector_pop")
    return PopResponse(value=value)


@router.put(
    "/set",
    response_model=ClearResponse,   # używamy tego modelu tylko po to, że ma `message`
    status_code=status.HTTP_200_OK,
)
def set_value(
    payload: SetRequest,
    service: VectorService = Depends(get_vector_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    try:
        service.set(payload.idx, payload.value)
    except IndexError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    metrics.record_operation("vector_set")
    return ClearResponse(message=f"Value at idx {payload.idx} set")


@router.get(
    "/get/{idx}",
    response_model=GetResponse,
    status_code=status.HTTP_200_OK,
)
def get_value(
    idx: int,
    service: VectorService = Depends(get_vector_service),
):
    try:
        value = service.get(idx)
    except IndexError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return GetResponse(idx=idx, value=value)


@router.get("/size", response_model=SizeResponse, status_code=status.HTTP_200_OK)
def size(service: VectorService = Depends(get_vector_service)):
    return SizeResponse(size=service.size())


@router.get(
    "/capacity",
    response_model=CapacityResponse,
    status_code=status.HTTP_200_OK,
)
def capacity(service: VectorService = Depends(get_vector_service)):
    return CapacityResponse(capacity=service.capacity())


@router.post(
    "/clear",
    response_model=ClearResponse,
    status_code=status.HTTP_200_OK,
)
def clear(
    service: VectorService = Depends(get_vector_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    service.clear()
    metrics.record_operation("vector_clear")
    return ClearResponse()


@router.get(
    "/state",
    response_model=StateResponse,
    status_code=status.HTTP_200_OK,
)
def state(service: VectorService = Depends(get_vector_service)):
    """Zwraca pełny opis tablicy (każdy slot, czy jest używany, jaka wartość)."""
    return StateResponse(slots=service.get_state())
