from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import (
    ListInsertRequest,
    ListInsertResponse,
    ListStateResponse,
    MetricsResponse,
)
from app.services.list_service import ListService
from app.metrics.collector import MetricsCollector
from app.api.list_router import router as list_router
from app.api.stack_router import router as stack_router
from app.api.queue_router import router as queue_router
from app.api.vector_router import router as vector_router
from app.api.binary_tree_router import router as tree_router

app = FastAPI(
    title="Interactive DS Edu – API",
    description="REST API wspierające wizualizacje i analizę struktur danych",
    version="0.1.0",
)

# --- CORS – pozwalamy na dostęp z dowolnej domeny (do późniejszej zamknięcia) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # w prod. ograniczyć do domeny front‑endu
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# **Rejestracja routera**
app.include_router(list_router)
app.include_router(stack_router)
app.include_router(queue_router)
app.include_router(vector_router)
app.include_router(tree_router)
# ---------- Inicjalizacja singletonów ----------
list_service = ListService()
metrics = MetricsCollector()



# -------------------------------------------------
#  LIST – operacje CRUD + wizualizacja (JSON)
# -------------------------------------------------
@app.post("/list/insert", response_model=ListInsertResponse)
def list_insert(payload: ListInsertRequest):
    """
    Wstawia nowy węzeł do listy jednokierunkowej.
    """
    try:
        node_id = list_service.insert(
            value=payload.value,
            after_id=payload.after_id,
        )
        # aktualizacja metryk
        metrics.record_operation("list_insert")
        return ListInsertResponse(node_id=node_id, message="Node inserted")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/list/state", response_model=ListStateResponse)
def list_state():
    """
    Zwraca pełny stan listy (kolejność węzłów, ich identyfikatory i wartości).
    """
    state = list_service.get_state()
    return ListStateResponse(nodes=state)


@app.get("/metrics", response_model=MetricsResponse)
def get_metrics():
    """
    Dostarcza zebrane statystyki (liczba operacji, szacowany rozmiar pamięci, itp.).
    """
    return metrics.export()
