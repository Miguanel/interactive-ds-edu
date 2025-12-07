# backend/app/api/stack_router.py
"""
FastAPI router udostępniający pełny zestaw operacji na stosie.
Endpointy są analogiczne do tych, które już istnieją dla listy,
co ułatwia budowanie jednolitego UI.
"""

from fastapi import APIRouter, HTTPException, Depends, status, Query
from typing import List, Optional
from pydantic import BaseModel, Field

# ---------- Schematy (DTO) ----------
class StackPushRequest(BaseModel):
    value: int = Field(..., description="Wartość, którą ma przyjąć stos (push)")


class StackPushResponse(BaseModel):
    node_id: int
    message: str = Field(default="Value pushed")


class StackPopResponse(BaseModel):
    value: int
    message: str = Field(default="Value popped")


class StackPeekResponse(BaseModel):
    value: int
    message: str = Field(default="Top value")


class StackSizeResponse(BaseModel):
    size: int
    message: str = Field(default="Stack size")


class StackClearResponse(BaseModel):
    message: str = Field(default="Stack cleared")


class StackNodeDTO(BaseModel):
    node_id: int
    value: int
    prev_id: Optional[int] = None


class StackStateResponse(BaseModel):
    nodes: List[StackNodeDTO]


# ---------- Importy aplikacji ----------
from app.services.stack_service import StackService
from app.metrics.collector import MetricsCollector


router = APIRouter(
    prefix="/stack",
    tags=["stack"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Nie znaleziono"}},
)


# ---------- Zależności (DI) ----------
def get_service() -> StackService:
    """Zwraca jedną instancję StackService (singleton)."""
    return StackService()


def get_metrics() -> MetricsCollector:
    return MetricsCollector()


# ---------- ENDPOINTY ----------
@router.post(
    "/push",
    response_model=StackPushResponse,
    status_code=status.HTTP_201_CREATED,
)
def push(
    payload: StackPushRequest,
    service: StackService = Depends(get_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Push – wstawia nową wartość na szczyt stosu.
    """
    node_id = service.push(payload.value)
    metrics.record_operation("stack_push")
    return StackPushResponse(node_id=node_id)


@router.post(
    "/pop",
    response_model=StackPopResponse,
    status_code=status.HTTP_200_OK,
)
def pop(
    service: StackService = Depends(get_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Pop – usuwa i zwraca wartość ze szczytu stosu.
    """
    try:
        value = service.pop()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    metrics.record_operation("stack_pop")
    return StackPopResponse(value=value)


@router.get(
    "/peek",
    response_model=StackPeekResponse,
    status_code=status.HTTP_200_OK,
)
def peek(
    service: StackService = Depends(get_service),
):
    """
    Peek – zwraca wartość ze szczytu bez usuwania.
    """
    try:
        value = service.peek()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return StackPeekResponse(value=value)


@router.get(
    "/size",
    response_model=StackSizeResponse,
    status_code=status.HTTP_200_OK,
)
def size(
    service: StackService = Depends(get_service),
):
    """Zwraca liczbę elementów na stosie."""
    return StackSizeResponse(size=service.size())


@router.post(
    "/clear",
    response_model=StackClearResponse,
    status_code=status.HTTP_200_OK,
)
def clear(
    service: StackService = Depends(get_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """Usuwa wszystkie elementy ze stosu."""
    service.clear()
    metrics.record_operation("stack_clear")
    return StackClearResponse()


@router.get(
    "/state",
    response_model=StackStateResponse,
    status_code=status.HTTP_200_OK,
)
def state(
    service: StackService = Depends(get_service),
):
    """Zwraca pełny stan stosu – przydatny przy wizualizacji w przeglądarce."""
    return StackStateResponse(nodes=service.get_state())
