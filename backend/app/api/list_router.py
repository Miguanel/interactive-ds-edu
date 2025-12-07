"""
backend/app/api/list_router.py

Moduł FastAPI zawierający wszystkie endpointy dotyczące listy jednokierunkowej.
Umożliwia:

* wstawianie nowego węzła (na początek lub po podanym id)
* usuwanie węzła po jego id
* wyszukiwanie węzła po wartości
* odwracanie kolejności całej listy
* czyszczenie listy
* pobranie liczby elementów
* pobranie pełnego stanu (do wizualizacji na froncie)

Każda operacja aktualizuje prosty licznik w `MetricsCollector`,
co później może być wykorzystane w adaptacyjnym feedbacku.
"""

from fastapi import APIRouter, HTTPException, Depends, Query, status
from typing import List, Optional

# -------------------------------------------------
#  Schematy (Pydantic) – definiujemy je lokalnie,
#  aby plik był w pełni autonomiczny.
# -------------------------------------------------
from pydantic import BaseModel, Field


class ListInsertRequest(BaseModel):
    """
    Żądanie wstawienia nowego węzła.
    """
    value: int = Field(..., description="Wartość wstawianego elementu")
    after_id: Optional[int] = Field(
        None,
        description=(
            "Id węzła po którym zostanie wstawiony nowy element; "
            "None – wstaw na początek listy"
        ),
    )


class ListInsertResponse(BaseModel):
    node_id: int
    message: str = Field(default="Node inserted")


class ListDeleteResponse(BaseModel):
    deleted_id: int
    message: str = Field(default="Node deleted")


class ListSearchResponse(BaseModel):
    """
    Zwrot po zapytaniu GET /list/search?value=…
    """
    found: bool
    node_id: Optional[int] = None
    value: Optional[int] = None
    message: str = Field(default="Search completed")


class ListLengthResponse(BaseModel):
    length: int
    message: str = Field(default="Length computed")


class ListReverseResponse(BaseModel):
    message: str = Field(default="List reversed")


class ListClearResponse(BaseModel):
    message: str = Field(default="List cleared")


class ListNodeDTO(BaseModel):
    """Pojedynczy węzeł – wykorzystywany we‑florcie JSON."""
    node_id: int
    value: int
    next_id: Optional[int] = None


class ListStateResponse(BaseModel):
    """Pełny stan listy – lista węzłów w kolejności od head."""
    nodes: List[ListNodeDTO]


# -------------------------------------------------
#  Importy własnych warstw aplikacji
# -------------------------------------------------
from app.services.list_service import ListService
from app.metrics.collector import MetricsCollector


router = APIRouter(
    prefix="/list",
    tags=["list"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Nie znaleziono"}},
)


# -------------------------------------------------
#  Zależności (DI) – jednorazowe obiekty
# -------------------------------------------------
def get_service() -> ListService:
    """Tworzy (lub zwraca) jedną instancję ListService."""
    return ListService()


def get_metrics() -> MetricsCollector:
    return MetricsCollector()


# -------------------------------------------------
#  ENDPOINTY
# -------------------------------------------------

@router.post(
    "/insert",
    response_model=ListInsertResponse,
    status_code=status.HTTP_201_CREATED,
)
def insert_node(
    payload: ListInsertRequest,
    service: ListService = Depends(get_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Wstawia nowy węzeł do listy.
    """
    try:
        node_id = service.insert(value=payload.value, after_id=payload.after_id)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    metrics.record_operation("list_insert")
    return ListInsertResponse(node_id=node_id)


@router.delete(
    "/{node_id}",
    response_model=ListDeleteResponse,
    status_code=status.HTTP_200_OK,
)
def delete_node(
    node_id: int,
    service: ListService = Depends(get_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Usuwa węzeł o podanym `node_id`.
    """
    try:
        service.delete(node_id=node_id)
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    metrics.record_operation("list_delete")
    return ListDeleteResponse(deleted_id=node_id)


@router.get(
    "/search",
    response_model=ListSearchResponse,
    status_code=status.HTTP_200_OK,
)
def search_node(
    value: int = Query(..., description="Wartość, której szukamy"),
    service: ListService = Depends(get_service),
):
    """
    Szuka pierwszego węzła o podanej wartości.
    Zwraca `found = True` oraz `node_id`, jeżeli zostanie znaleziony,
    w przeciwnym razie `found = False`.
    """
    node_id = service.find_by_value(value)
    if node_id is None:
        return ListSearchResponse(found=False, message="Value not present")
    return ListSearchResponse(found=True, node_id=node_id, value=value)


@router.get(
    "/length",
    response_model=ListLengthResponse,
    status_code=status.HTTP_200_OK,
)
def length(
    service: ListService = Depends(get_service),
):
    """
    Zwraca aktualną liczbę elementów w liście.
    """
    return ListLengthResponse(length=service.length())


@router.post(
    "/reverse",
    response_model=ListReverseResponse,
    status_code=status.HTTP_200_OK,
)
def reverse(
    service: ListService = Depends(get_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Odwraca kolejność węzłów w liście (head ↔ tail).
    """
    service.reverse()
    metrics.record_operation("list_reverse")
    return ListReverseResponse()


@router.post(
    "/clear",
    response_model=ListClearResponse,
    status_code=status.HTTP_200_OK,
)
def clear(
    service: ListService = Depends(get_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    """
    Usuwa wszystkie węzły – lista staje się pusta.
    """
    service.clear()
    metrics.record_operation("list_clear")
    return ListClearResponse()


@router.get(
    "/state",
    response_model=ListStateResponse,
    status_code=status.HTTP_200_OK,
)
def state(
    service: ListService = Depends(get_service),
):
    """
    Zwraca pełny stan listy (do wizualizacji po stronie front‑endu).
    """
    return ListStateResponse(nodes=service.get_state())
