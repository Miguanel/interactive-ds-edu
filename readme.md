# Interaktywny System Edukacji Algorytmów i Struktur Danych

## Co to jest?
Prototyp aplikacji umożliwiającej:
- wizualizację list jednokierunkowych, stosów i kolejek,
- podgląd statystyk (liczba operacji, szacowany rozmiar pamięci),
- prostą, ale rozbudowywalną architekturę (FastAPI, Bokeh, Pyodide).

## Technologia
| Warstwa | Technologia |
|--------|-------------|
| **Backend** | FastAPI, Pydantic, Python 3.12 |
| **Frontend** | HTML + JavaScript, BokehJS (rendering) |
| **Konteneryzacja** | Docker + docker‑compose |
| **Testy** | pytest |
| **Licencja** | MIT (kod otwarty) |

## API – kolejka (FIFO)

| Metoda | Ścieżka | Opis |
|--------|---------|------|
| **POST** | `/queue/enqueue` | Dodaje (`enqueue`) element do kolejki. Payload: `{ "value": int }` |
| **POST** | `/queue/dequeue` | Zdejmuje (`dequeue`) element z początku kolejki. |
| **GET**  | `/queue/peek`    | Zwraca wartość pierwszego elementu (bez usuwania). |
| **GET**  | `/queue/size`   | Liczba elementów w kolejce. |
| **POST** | `/queue/clear`  | Czyści kolejkę. |
| **GET**  | `/queue/state`  | Pełny stan – lista węzłów `{node_id, value, next_id}` (do wizualizacji). |

## API – Dynamiczny wektor (tablica)

| Metoda | Ścieżka | Opis |
|--------|----------|------|
| **POST** | `/vector/push` | Dodaje (`push_back`) element na koniec. Żądanie JSON: `{ "value": int }`. |
| **POST** | `/vector/pop` | Zdejmuje (`pop_back`) ostatni element i zwraca jego wartość. |
| **PUT**  | `/vector/set` | Zmienia wartość w wybranym indeksie – JSON: `{ "idx": int, "value": int }`. |
| **GET**  | `/vector/get/{idx}` | Pobiera wartość pod danym indeksem. |
| **GET**  | `/vector/size` | Zwraca aktualny rozmiar (liczbę *używanych* elementów). |
| **GET**  | `/vector/capacity` | Zwraca aktualną pojemność (liczbę alokowanych slotów). |
| **POST** | `/vector/clear` | Czyści wektor, pozostawiając pojemność niezmienioną. |
| **GET**  | `/vector/state` | Pełny opis tablicy (każdy slot – `idx`, `value`, `used`). |
## API – Drzewo binarne (BST)

| Metoda | Ścieżka | Opis |
|--------|----------|------|
| **POST** | `/tree/insert` | Wstawia klucz do BST, zwraca `node_id`. |
| **DELETE** | `/tree/{key}` | Usuwa węzeł o podanym kluczu. |
| **GET** | `/tree/search/{key}` | Szuka klucza, zwraca `found` oraz `node_id` (jeśli istnieje). |
| **GET** | `/tree/inorder` | Zwraca kolejność in‑order (posortowaną). |
| **GET** | `/tree/preorder` | Zwraca kolejność preorder. |
| **GET** | `/tree/postorder` | Zwraca kolejność postorder. |
| **GET** | `/tree/metrics` | Zwraca `size`, `height` i przybliżone zużycie pamięci. |
| **POST** | `/tree/clear` | Czyści całe drzewo. |
| **GET** | `/tree/state` | Pełny opis węzłów i krawędzi (do wizualizacji). |

## Szybki start (Docker)


```bash
git clone <repo-url>
cd interactive-ds-edu
docker compose up --build
