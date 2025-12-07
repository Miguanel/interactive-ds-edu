from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# ---------- List ----------
class ListInsertRequest(BaseModel):
    value: int = Field(..., description="Wartość wstawianego elementu")
    after_id: Optional[int] = Field(
        None,
        description="Id węzła po którym ma nastąpić wstawienie; None => wstaw na początek"
    )


class ListInsertResponse(BaseModel):
    node_id: int
    message: str


class ListNodeDTO(BaseModel):
    node_id: int
    value: int
    next_id: Optional[int] = None


class ListStateResponse(BaseModel):
    nodes: List[ListNodeDTO]


# ---------- Metrics ----------
class MetricsResponse(BaseModel):
    operation_counts: Dict[str, int] = Field(
        default_factory=dict,
        description="Ile razy wywołano poszczególne operacje (list_insert, stack_push, ...)",
    )
    estimated_memory_bytes: int = Field(
        0,
        description="Szacowany rozmiar pamięci zajmowanej przez wszystkie struktury (przybliżenie)",
    )
    last_updated: str = Field(..., description="Timestamp ostatniej aktualizacji")
