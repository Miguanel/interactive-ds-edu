// --- Konfiguracja ---
const API_ROOT = "http://localhost:8000";   // zmień przy wdrożeniu produkcyjnym

// --- UI helpers ---
function showMessage(msg) {
    alert(msg);
}

// ---------------------------------------------------
// 1️⃣  Insert handler
// ---------------------------------------------------
document.getElementById("btn-insert").addEventListener("click", async () => {
    const value = Number(document.getElementById("value").value);
    const afterRaw = document.getElementById("after").value;
    const afterId = afterRaw ? Number(afterRaw) : null;

    if (isNaN(value)) {
        showMessage("Podaj prawidłową wartość liczbową");
        return;
    }

    const payload = {
        value: value,
        after_id: afterId,
    };

    try {
        const resp = await fetch(`${API_ROOT}/list/insert`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || "Błąd API");
        console.log("Insert response:", data);
        await refreshVisualization();
        await loadMetrics();
    } catch (e) {
        showMessage(`Błąd: ${e.message}`);
    }
});

// ---------------------------------------------------
// 2️⃣  Refresh visualization
// ---------------------------------------------------
document.getElementById("btn-refresh").addEventListener("click", async () => {
    await refreshVisualization();
    await loadMetrics();
});

async function refreshVisualization() {
    const resp = await fetch(`${API_ROOT}/list/state`);
    const data = await resp.json();
    const nodes = data.nodes; // [{node_id, value, next_id}, ...]

    // Przygotowujemy dane dla Bokeh
    const ids = nodes.map(n => n.node_id);
    const values = nodes.map(n => n.value);
    const nextIds = nodes.map(n => n.next_id !== null ? n.next_id : -1);

    // Tworzymy wykres typu "graph"
    const { GraphRenderer, StaticLayoutProvider, Circle, LabelSet, ColumnDataSource } = Bokeh;

    const nodeSource = new ColumnDataSource({
        data: { index: ids, value: values }
    });

    const edgeStart = [];
    const edgeEnd = [];

    nodes.forEach(n => {
        if (n.next_id !== null) {
            edgeStart.push(n.node_id);
            edgeEnd.push(n.next_id);
        }
    });

    const edgeSource = new ColumnDataSource({
        data: { start: edgeStart, end: edgeEnd }
    });

    const graph = new GraphRenderer({
        node_renderer: new Bokeh.NodeRenderer({
            data_source: nodeSource,
            view: new Bokeh.CDSView(),
            glyph: new Circle({ size: 30, fill_color: "#6FA8DC" })
        }),
        edge_renderer: new Bokeh.EdgeRenderer({
            data_source: edgeSource,
            view: new Bokeh.CDSView(),
            glyph: new Bokeh.MultiLine({ line_color: "#444444", line_width: 2 })
        })
    });

    // Układ: proste rozmieszczenie w poziomie
    const layout = {};
    const spacing = 120;
    ids.forEach((nodeId, idx) => {
        layout[nodeId] = [spacing * idx, 0];
    });
    graph.layout_provider = new StaticLayoutProvider({ graph_layout: layout });

    const label = new LabelSet({
        x: { field: "x" },
        y: { field: "y" },
        text: { field: "value" },
        source: new ColumnDataSource({ data: {
            x: ids.map((_, i) => spacing * i),
            y: Array(ids.length).fill(0),
            value: values.map(v => v.toString())
        } }),
        text_align: "center",
        text_baseline: "middle",
        text_font_size: "12px",
        text_color: "white"
    });

    const plot = Bokeh.Plotting.figure({
        title: "Singly linked list",
        x_range: [ -spacing, spacing * (ids.length + 1) ],
        y_range: [ -80, 80 ],
        tools: "",
        toolbar_location: null,
        width: Math.max(800, spacing * (ids.length + 2)),
        height: 300,
    });
    plot.add_layout(label);
    plot.renderers.push(graph);
    Bokeh.Plotting.show(plot, document.getElementById("visualization"));
}

// ---------------------------------------------------
// 3️⃣  Metrics
// ---------------------------------------------------
async function loadMetrics() {
    const resp = await fetch(`${API_ROOT}/metrics`);
    const data = await resp.json();
    document.getElementById("metrics-output").textContent = JSON.stringify(data, null, 2);
}

// Automatyczne odświeżenie przy starcie
window.addEventListener("load", async () => {
    await refreshVisualization();
    await loadMetrics();
});

// ---------- K O L E J K A ----------
// Helper – pobranie elementów UI
const qValueInp = document.getElementById("queue-value");
const qEnqueueBtn = document.getElementById("queue-enqueue");
const qDequeueBtn = document.getElementById("queue-dequeue");
const qPeekBtn = document.getElementById("queue-peek");
const qClearBtn = document.getElementById("queue-clear");
const qRefreshBtn = document.getElementById("queue-refresh");
const qVizDiv = document.getElementById("queue-visualization");
const qMetricsOut = document.getElementById("queue-metrics-output");

// Enqueue
qEnqueueBtn.addEventListener("click", async () => {
    const val = Number(qValueInp.value);
    if (isNaN(val)) return alert("Podaj liczbę");
    const payload = { value: val };
    try {
        const r = await fetch(`${API_ROOT}/queue/enqueue`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        console.log("Enqueue:", data);
        await refreshQueueViz();
        await loadMetrics();
    } catch (e) {
        alert(`Enqueue error: ${e.message}`);
    }
});

// Dequeue
qDequeueBtn.addEventListener("click", async () => {
    try {
        const r = await fetch(`${API_ROOT}/queue/dequeue`, { method: "POST" });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(`Dequeued value: ${data.value}`);
        await refreshQueueViz();
        await loadMetrics();
    } catch (e) {
        alert(`Dequeue error: ${e.message}`);
    }
});

// Peek
qPeekBtn.addEventListener("click", async () => {
    try {
        const r = await fetch(`${API_ROOT}/queue/peek`);
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(`Front value: ${data.value}`);
    } catch (e) {
        alert(`Peek error: ${e.message}`);
    }
});

// Clear
qClearBtn.addEventListener("click", async () => {
    try {
        await fetch(`${API_ROOT}/queue/clear`, { method: "POST" });
        await refreshQueueViz();
        await loadMetrics();
    } catch (e) {
        alert(`Clear error: ${e.message}`);
    }
});

// Refresh (state)
qRefreshBtn.addEventListener("click", async () => {
    await refreshQueueViz();
    await loadMetrics();
});

// ---------------------------------------------------
//  Render kolejki w Bokeh (graf)
// ---------------------------------------------------
async function refreshQueueViz() {
    const resp = await fetch(`${API_ROOT}/queue/state`);
    const data = await resp.json();

    const nodes = data.nodes; // [{node_id, value, next_id}, …]

    // Przygotowanie danych do Bokeh
    const ids = nodes.map(n => n.node_id);
    const values = nodes.map(n => n.value);
    const nextIds = nodes.map(n => n.next_id !== null ? n.next_id : -1);

    const { GraphRenderer, StaticLayoutProvider, Circle, MultiLine, ColumnDataSource, LabelSet } = Bokeh;

    const nodeSource = new ColumnDataSource({
        data: { index: ids, value: values }
    });

    const edgeStart = [];
    const edgeEnd = [];

    nodes.forEach(n => {
        if (n.next_id !== null) {
            edgeStart.push(n.node_id);
            edgeEnd.push(n.next_id);
        }
    });

    const edgeSource = new ColumnDataSource({
        data: { start: edgeStart, end: edgeEnd }
    });

    const graph = new GraphRenderer({
        node_renderer: new Bokeh.NodeRenderer({
            data_source: nodeSource,
            glyph: new Circle({ size: 30, fill_color: "#FF7F0E" })
        }),
        edge_renderer: new Bokeh.EdgeRenderer({
            data_source: edgeSource,
            glyph: new MultiLine({ line_color: "#333", line_width: 3 })
        })
    });

    // Rozmieszczenie – w poziomie od frontu (lewy) do tyłu (prawy)
    const spacing = 120;
    const layout = {};
    ids.forEach((id, i) => {
        layout[id] = [spacing * i, 0];
    });
    graph.layout_provider = new StaticLayoutProvider({ graph_layout: layout });

    // Etykiety z wartością
    const labelSource = new ColumnDataSource({
        data: {
            x: ids.map((_, i) => spacing * i),
            y: Array(ids.length).fill(0),
            value: values.map(v => v.toString())
        }
    });

    const labels = new LabelSet({
        x: { field: "x" },
        y: { field: "y" },
        text: { field: "value" },
        source: labelSource,
        text_align: "center",
        text_baseline: "middle",
        text_color: "white",
        text_font_size: "12px"
    });

    const plot = Bokeh.Plotting.figure({
        title: "Kolejka (FIFO)",
        x_range: [-spacing, spacing * (ids.length + 2)],
        y_range: [-80, 80],
        width: Math.max(800, spacing * (ids.length + 2)),
        height: 250,
        tools: "",
        toolbar_location: null
    });
    plot.add_layout(labels);
    plot.renderers.push(graph);

    // Usuń poprzedni wykres (jeśli istnieje) i wstaw nowy
    qVizDiv.innerHTML = "";
    Bokeh.Plotting.show(plot, qVizDiv);
}

// ---------------------------------------------------
//  Metrics (globalne) – już istnieje w app.js
// ---------------------------------------------------
// w funkcji loadMetrics() po prostu odczytujemy /metrics, więc kolejna struktura
// będzie automatycznie wyświetlona w sekcji „Metrics” (globalnej). Jeśli chcesz
// wydzielić osobno dla kolejki, powielisz podobnie jak przy liście / stosie.

/* -------------------------------------------------
   V E C T O R   –  UI i wizualizacja
   ------------------------------------------------- */
const vValueInp   = document.getElementById("vector-value");
const vIdxInp     = document.getElementById("vector-idx");
const vIdxValInp  = document.getElementById("vector-idx-value");

const vPushBtn    = document.getElementById("vector-push");
const vPopBtn     = document.getElementById("vector-pop");
const vSetBtn     = document.getElementById("vector-set");
const vGetBtn     = document.getElementById("vector-get");
const vClearBtn   = document.getElementById("vector-clear");
const vRefreshBtn = document.getElementById("vector-refresh");
const vVizDiv     = document.getElementById("vector-visualization");
const vMetricsOut = document.getElementById("vector-metrics-output");

// ----- push -----
vPushBtn.addEventListener("click", async () => {
    const val = Number(vValueInp.value);
    if (isNaN(val)) return alert("Podaj liczbę do push");
    const payload = { value: val };
    try {
        const r = await fetch(`${API_ROOT}/vector/push`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        console.log("Push:", data);
        await refreshVectorViz();
        await loadMetrics();   // globalne metryki
    } catch (e) {
        alert(`Push error: ${e.message}`);
    }
});

// ----- pop -----
vPopBtn.addEventListener("click", async () => {
    try {
        const r = await fetch(`${API_ROOT}/vector/pop`, { method: "POST" });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(`Popped value: ${data.value}`);
        await refreshVectorViz();
        await loadMetrics();
    } catch (e) {
        alert(`Pop error: ${e.message}`);
    }
});

// ----- set (by index) -----
vSetBtn.addEventListener("click", async () => {
    const idx = Number(vIdxInp.value);
    const val = Number(vIdxValInp.value);
    if (isNaN(idx) || isNaN(val)) return alert("Podaj prawidłowy idx i wartość");
    const payload = { idx, value: val };
    try {
        const r = await fetch(`${API_ROOT}/vector/set`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(data.message);
        await refreshVectorViz();
        await loadMetrics();
    } catch (e) {
        alert(`Set error: ${e.message}`);
    }
});

// ----- get (by index) -----
vGetBtn.addEventListener("click", async () => {
    const idx = Number(vIdxInp.value);
    if (isNaN(idx)) return alert("Podaj prawidłowy idx");
    try {
        const r = await fetch(`${API_ROOT}/vector/get/${idx}`);
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(`Value at idx ${idx}: ${data.value}`);
    } catch (e) {
        alert(`Get error: ${e.message}`);
    }
});

// ----- clear -----
vClearBtn.addEventListener("click", async () => {
    try {
        await fetch(`${API_ROOT}/vector/clear`, { method: "POST" });
        await refreshVectorViz();
        await loadMetrics();
    } catch (e) {
        alert(`Clear error: ${e.message}`);
    }
});

// ----- refresh (state) -----
vRefreshBtn.addEventListener("click", async () => {
    await refreshVectorViz();
    await loadMetrics();
});

/* -------------------------------------------------
   Render wektora w Bokeh (prostokąty w rzędzie)
   ------------------------------------------------- */
async function refreshVectorViz() {
    const resp = await fetch(`${API_ROOT}/vector/state`);
    const data = await resp.json();

    const slots = data.slots;   // [{idx, value, used}, ...]

    const { ColumnDataSource, Rect, Text, Plot } = Bokeh;

    const idxs    = slots.map(s => s.idx);
    const values  = slots.map(s => s.used ? s.value : null);
    const colors  = slots.map(s => s.used ? "#2CA02C" : "#d3d3d3");
    const texts   = slots.map(s => s.used ? s.value.toString() : "");

    const source = new ColumnDataSource({
        data: {
            x: idxs.map(i => i + 0.5),   // центры prostokątów
            y: Array(idxs.length).fill(0.5),
            width: 1,
            height: 1,
            fill_color: colors,
            text: texts,
        }
    });

    const plot = Bokeh.Plotting.figure({
        title: "Dynamiczny wektor (tablica)",
        x_range: [-0.5, Math.max(10, slots.length) - 0.5],
        y_range: [-0.5, 1.5],
        width: Math.max(800, slots.length * 30 + 100),
        height: 200,
        toolbar_location: null,
    });

    // prostokąty (każdy slot)
    plot.rect({
        source: source,
        x: "x",
        y: "y",
        width: "width",
        height: "height",
        fill_color: "fill_color",
        line_color: "black"
    });

    // napisy (wartości)
    plot.text({
        source: source,
        x: "x",
        y: "y",
        text: "text",
        text_align: "center",
        text_baseline: "middle",
        text_color: "white",
        text_font_size: "12px"
    });

    // dodatkowy wskaźnik pojemności – podkreślamy obszar alokacji
    const cap = await fetch(`${API_ROOT}/vector/capacity`);
    const capData = await cap.json();
    const capVal = capData.capacity;

    if (capVal > slots.length) {
        // rysujemy dodatkowy prostokąt szary nad aktualnym stanem
        const capSource = new ColumnDataSource({
            data: {
                x: [(capVal - 1) / 2],
                y: [0.5],
                width: [capVal],
                height: [1],
                fill_color: ["#e0e0e0"]
            }
        });
        plot.rect({
            source: capSource,
            x: "x",
            y: "y",
            width: "width",
            height: "height",
            fill_color: "fill_color",
            line_color: "gray",
            line_dash: "dashed",
            fill_alpha: 0.3
        });
    }

    vVizDiv.innerHTML = "";
    Bokeh.Plotting.show(plot, vVizDiv);
}
/* -------------------------------------------------
   T R E E   –  UI i wizualizacja
   ------------------------------------------------- */
const tKeyInp      = document.getElementById("tree-key");

const tInsertBtn   = document.getElementById("tree-insert");
const tDeleteBtn   = document.getElementById("tree-delete");
const tSearchBtn   = document.getElementById("tree-search");
const tInorderBtn  = document.getElementById("tree-inorder");
const tPreorderBtn = document.getElementById("tree-preorder");
const tPostorderBtn= document.getElementById("tree-postorder");
const tClearBtn    = document.getElementById("tree-clear");
const tRefreshBtn  = document.getElementById("tree-refresh");

const tVizDiv   = document.getElementById("tree-visualization");
const tMetricsOut = document.getElementById("tree-metrics-output");

// ---------- INSERT ----------
tInsertBtn.addEventListener("click", async () => {
    const key = Number(tKeyInp.value);
    if (isNaN(key)) return alert("Podaj liczbę (klucz)");
    try {
        const r = await fetch(`${API_ROOT}/tree/insert`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ key })
        });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(`Inserted node id: ${data.node_id}`);
        await refreshTreeViz();
        await loadTreeMetrics();
    } catch (e) {
        alert(`Insert error: ${e.message}`);
    }
});

// ---------- DELETE ----------
tDeleteBtn.addEventListener("click", async () => {
    const key = Number(tKeyInp.value);
    if (isNaN(key)) return alert("Podaj klucz do usunięcia");
    try {
        const r = await fetch(`${API_ROOT}/tree/${key}`, { method: "DELETE" });
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(`Deleted: ${data.deleted}`);
        await refreshTreeViz();
        await loadTreeMetrics();
    } catch (e) {
        alert(`Delete error: ${e.message}`);
    }
});

// ---------- SEARCH ----------
tSearchBtn.addEventListener("click", async () => {
    const key = Number(tKeyInp.value);
    if (isNaN(key)) return alert("Podaj klucz do wyszukania");
    try {
        const r = await fetch(`${API_ROOT}/tree/search/${key}`);
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        if (data.found) {
            alert(`Key found – node_id = ${data.node_id}`);
        } else {
            alert(`Key not present`);
        }
    } catch (e) {
        alert(`Search error: ${e.message}`);
    }
});

// ---------- TRAVERSALS ----------
async function showTraversal(endpoint, name) {
    try {
        const r = await fetch(`${API_ROOT}/tree/${endpoint}`);
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail || "Błąd");
        alert(`${name}: ${data.order.join(", ")}`);
    } catch (e) {
        alert(`${name} error: ${e.message}`);
    }
}
tInorderBtn.addEventListener("click", () => showTraversal("inorder", "Inorder"));
tPreorderBtn.addEventListener("click", () => showTraversal("preorder", "Preorder"));
tPostorderBtn.addEventListener("click", () => showTraversal("postorder", "Postorder"));

// ---------- CLEAR ----------
tClearBtn.addEventListener("click", async () => {
    try {
        await fetch(`${API_ROOT}/tree/clear`, { method: "POST" });
        await refreshTreeViz();
        await loadTreeMetrics();
    } catch (e) {
        alert(`Clear error: ${e.message}`);
    }
});

// ---------- REFRESH ----------
tRefreshBtn.addEventListener("click", async () => {
    await refreshTreeViz();
    await loadTreeMetrics();
});

// -------------------------------------------------
//  METRYKI (globalne) – nie musimy nic zmieniać,
//  ale zapewniamy oddzielną funkcję dla przejrzystości
// -------------------------------------------------
async function loadTreeMetrics() {
    try {
        const r = await fetch(`${API_ROOT}/tree/metrics`);
        const data = await r.json();
        tMetricsOut.textContent = JSON.stringify(data, null, 2);
    } catch (e) {
        tMetricsOut.textContent = `Error: ${e.message}`;
    }
}

/* -------------------------------------------------
   Render drzewa w Bokeh (graf z kołami i krawędziami)
   ------------------------------------------------- */
async function refreshTreeViz() {
    const resp = await fetch(`${API_ROOT}/tree/state`);
    const data = await resp.json();

    const nodes = data.nodes;   // [{node_id, key, x, y}]
    const edges = data.edges;   // [{start_id, end_id}]

    // ----------------- przygotowanie datasource -----------------
    const { ColumnDataSource, Circle, MultiLine, Text, GraphRenderer, StaticLayoutProvider, Plot } = Bokeh;

    const nodeSource = new ColumnDataSource({
        data: {
            index: nodes.map(n => n.node_id),
            key:   nodes.map(n => n.key),
            x:     nodes.map(n => n.x),
            y:     nodes.map(n => n.y)
        }
    });

    const edgeSource = new ColumnDataSource({
        data: {
            start: edges.map(e => e.start_id),
            end:   edges.map(e => e.end_id)
        }
    });

    // ----------------- graph renderer -----------------
    const graph = new GraphRenderer({
        node_renderer: new Bokeh.NodeRenderer({
            data_source: nodeSource,
            glyph: new Circle({ size: 30, fill_color: "#1F78B4" })
        }),
        edge_renderer: new Bokeh.EdgeRenderer({
            data_source: edgeSource,
            glyph: new MultiLine({ line_color: "#444444", line_width: 2 })
        })
    });

    // layout – pozycje (x, y) podane przez backend
    const layout = {};
    nodes.forEach(n => {
        layout[n.node_id] = [n.x, n.y];
    });
    graph.layout_provider = new StaticLayoutProvider({ graph_layout: layout });

    // etykiety – wyświetlamy klucz w środku koła
    const labelSource = new ColumnDataSource({
        data: {
            x: nodes.map(n => n.x),
            y: nodes.map(n => n.y),
            text: nodes.map(n => n.key.toString())
        }
    });
    const labels = new Bokeh.LabelSet({
        x: { field: "x" },
        y: { field: "y" },
        text: { field: "text" },
        source: labelSource,
        text_align: "center",
        text_baseline: "middle",
        text_color: "white",
        text_font_size: "12px"
    });

    // ----------------- plot -----------------
    const plot = Bokeh.Plotting.figure({
        title: "Drzewo binarne (BST)",
        x_range: [-50, Math.max(...nodes.map(n => n.x)) + 50],
        y_range: [-50, Math.max(...nodes.map(n => n.y)) + 50],
        width: Math.max(800, (nodes.length * 80) + 200),
        height: Math.max(600, (nodes.length * 80) + 200),
        toolbar_location: null
    });
    plot.add_layout(labels);
    plot.renderers.push(graph);

    // usuń poprzedni wykres i wstaw nowy
    tVizDiv.innerHTML = "";
    Bokeh.Plotting.show(plot, tVizDiv);
}
