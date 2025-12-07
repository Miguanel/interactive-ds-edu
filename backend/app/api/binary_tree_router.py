# backend/app/api/binary_tree_router.py
"""
REST‑API dla drzewa binarnego (BST).
Zgodne z dotychczasową konwencją: wszystkie modele Pydantic,
wszystkie operacje aktualizują `MetricsCollector`.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# ------------------- Schematy -------------------
class InsertRequest(BaseModel):
    key: int = Field(..., description="Klucz do wstawienia")

class InsertResponse(BaseModel):
    node_id: int
    message: str = Field(default="Node inserted")

class DeleteResponse(BaseModel):
    deleted: bool
    message: str = Field(default="Delete operation performed")

class SearchResponse(BaseModel):
    found: bool
    node_id: Optional[int] = None
    message: str = Field(default="Search completed")

class TraversalResponse(BaseModel):
    order: List[int]
    message: str = Field(default="Traversal result")

class MetricsResponse(BaseModel):
    size: int
    height: int
    estimated_memory_bytes: int

class ClearResponse(BaseModel):
    message: str = Field(default="Tree cleared")

class NodeDTO(BaseModel):
    node_id: int
    key: int
    x: int
    y: int

class EdgeDTO(BaseModel):
    start_id: int
    end_id: int

class TreeStateResponse(BaseModel):
    nodes: List[NodeDTO]
    edges: List[EdgeDTO]

# ------------------- Importy aplikacji -------------------
from app.services.binary_tree_service import BinaryTreeService
from app.metrics.collector import MetricsCollector

router = APIRouter(
    prefix="/tree",
    tags=["tree"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Nie znaleziono"}},
)

# ------------------- DI -------------------
_tree_service = BinaryTreeService()   # singleton

def get_tree_service() -> BinaryTreeService:
    return _tree_service

def get_metrics() -> MetricsCollector:
    return MetricsCollector()

# ------------------- ENDPOINTY -------------------
@router.post(
    "/insert",
    response_model=InsertResponse,
    status_code=status.HTTP_201_CREATED,
)
def insert(
    payload: InsertRequest,
    service: BinaryTreeService = Depends(get_tree_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    node_id = service.insert(payload.key)
    metrics.record_operation("tree_insert")
    return InsertResponse(node_id=node_id)


@router.delete(
    "/{key}",
    response_model=DeleteResponse,
    status_code=status.HTTP_200_OK,
)
def delete(
    key: int,
    service: BinaryTreeService = Depends(get_tree_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    deleted = service.delete(key)
    if not deleted:
        raise HTTPException(status_code=404, detail="Key not found in tree")
    metrics.record_operation("tree_delete")
    return DeleteResponse(deleted=True)


@router.get(
    "/search/{key}",
    response_model=SearchResponse,
    status_code=status.HTTP_200_OK,
)
def search(
    key: int,
    service: BinaryTreeService = Depends(get_tree_service),
):
    node_id = service.search(key)
    if node_id is None:
        return SearchResponse(found=False, message="Key not present")
    return SearchResponse(found=True, node_id=node_id)


@router.get(
    "/inorder",
    response_model=TraversalResponse,
    status_code=status.HTTP_200_OK,
)
def inorder(service: BinaryTreeService = Depends(get_tree_service)):
    return TraversalResponse(order=service.inorder())


@router.get(
    "/preorder",
    response_model=TraversalResponse,
    status_code=status.HTTP_200_OK,
)
def preorder(service: BinaryTreeService = Depends(get_tree_service)):
    return TraversalResponse(order=service.preorder())


@router.get(
    "/postorder",
    response_model=TraversalResponse,
    status_code=status.HTTP_200_OK,
)
def postorder(service: BinaryTreeService = Depends(get_tree_service)):
    return TraversalResponse(order=service.postorder())


@router.get(
    "/metrics",
    response_model=MetricsResponse,
    status_code=status.HTTP_200_OK,
)
def metrics_endpoint(service: BinaryTreeService = Depends(get_tree_service)):
    return MetricsResponse(
        size=service.size(),
        height=service.height(),
        estimated_memory_bytes=service.approx_memory(),
    )


@router.post(
    "/clear",
    response_model=ClearResponse,
    status_code=status.HTTP_200_OK,
)
def clear(
    service: BinaryTreeService = Depends(get_tree_service),
    metrics: MetricsCollector = Depends(get_metrics),
):
    service.clear()
    metrics.record_operation("tree_clear")
    return ClearResponse()


@router.get(
    "/state",
    response_model=TreeStateResponse,
    status_code=status.HTTP_200_OK,
)
def state(service: BinaryTreeService = Depends(get_tree_service)):
    raw = service.get_state()
    # konwersja na DTO (Bokeh lepiej przyjmuje proste typy)
    nodes = [
        NodeDTO(
            node_id=n["node_id"],
            key=n["key"],
            x=n["x"],
            y=n["y"]
        )
        for n in raw["nodes"]
    ]
    edges = [
        EdgeDTO(start_id=e["start_id"], end_id=e["end_id"])
        for e in raw["edges"]
    ]
    return TreeStateResponse(nodes=nodes, edges=edges)
