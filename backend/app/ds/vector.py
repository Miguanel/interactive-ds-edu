# backend/app/ds/vector.py
"""
Dynamiczny wektor (tablica) – zachowuje się jak std::vector w C++.
* Początkowa pojemność = 4 (dowolnie, można zmienić)
* Przy przekroczeniu pojemności pojemność podwajana (koszt amortyzowany O(1))
* Dostęp losowy w O(1)
* Metody approx_memory() zwracają przybliżone zużycie pamięci:
      data (int) 8 B × capacity  +  overhead (3 × 8 B) ≈ 24 B × capacity
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional


class Vector:
    """
    Implementacja wektora (dynamicznej tablicy) w czystym Pythonie.
    Dzięki `__slots__` ograniczamy liczbę atrybutów instancji,
    a licznik identyfikatorów jest przechowywany jako zmienna klasowa.
    """
    __slots__ = ("_data", "_size", "_capacity", "_vector_id")

    # Zmienna klasowa – liczy ile wektorów zostało już utworzonych
    _vector_counter: int = 0

    def __init__(self, initial_capacity: int = 4):
        if initial_capacity <= 0:
            raise ValueError("initial_capacity must be > 0")
        self._capacity = initial_capacity
        self._size = 0
        # Zainicjalizuj pamięć – wszystkie sloty początkowo None
        self._data: List[Optional[int]] = [None] * self._capacity

        # Unikalny identyfikator wektora (przydatny przy logowaniu)
        self._vector_id = Vector._vector_counter
        Vector._vector_counter += 1

    # -----------------------------------------------------------------
    #  PODSTAWOWE OPERACJE
    # -----------------------------------------------------------------
    def _resize(self, new_capacity: int) -> None:
        """Rozszerza wektor do `new_capacity` (wartość musi być > aktualna pojemność)."""
        if new_capacity <= self._capacity:
            return
        new_data: List[Optional[int]] = [None] * new_capacity
        for i in range(self._size):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity

    def push_back(self, value: int) -> int:
        """Dodaje element na koniec. Zwraca indeks nowego elementu."""
        if self._size == self._capacity:               # potrzeba powiększyć tablicę
            self._resize(self._capacity * 2)           # podwajamy pojemność
        self._data[self._size] = value
        self._size += 1
        return self._size - 1                           # indeks nowego elementu

    def pop_back(self) -> int:
        """Usuwa ostatni element i zwraca jego wartość."""
        if self._size == 0:
            raise IndexError("pop_back from empty vector")
        self._size -= 1
        value = self._data[self._size]
        self._data[self._size] = None                    # zwolnienie slotu (logic)
        return value  # type: ignore[return-value]

    def get(self, index: int) -> int:
        """Zwraca wartość pod danym indeksem (0‑based)."""
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        return self._data[index]  # type: ignore[arg-type]

    def set(self, index: int, value: int) -> None:
        """Ustawia wartość pod danym indeksem."""
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        self._data[index] = value

    def clear(self) -> None:
        """Usuwa wszystkie elementy, zachowując aktualną pojemność."""
        self._size = 0
        self._data = [None] * self._capacity

    # -----------------------------------------------------------------
    #  INFORMACJE / METRYKI
    # -----------------------------------------------------------------
    def size(self) -> int:
        return self._size

    def capacity(self) -> int:
        return self._capacity

    def is_empty(self) -> bool:
        return self._size == 0

    def approx_memory(self) -> int:
        """
        Szacowane zużycie pamięci:
            - każdy slot (int albo None) → 8 B
            - dodatkowo 3 pola wektora (size, capacity, vector_id) → 24 B
        """
        return self._capacity * 8 + 24

    # -----------------------------------------------------------------
    #  STATE – do wizualizacji w UI (opis wszystkich slotów)
    # -----------------------------------------------------------------
    def get_state(self) -> List[Dict[str, Any]]:
        """
        Zwraca listę słowników opisujących każdy slot w tablicy:
        [
            {"idx": 0, "value": 42, "used": true},
            {"idx": 1, "value": null, "used": false},
            ...
        ]
        """
        state: List[Dict[str, Any]] = []
        for i in range(self._capacity):
            used = i < self._size
            state.append(
                {
                    "idx": i,
                    "value": self._data[i] if used else None,
                    "used": used,
                }
            )
        return state
