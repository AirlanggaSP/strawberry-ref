#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Handler debounce sisi server (pendamping timer 5 detik di frontend).

Frontend mengirim permintaan preview setelah 5 detik idle; modul ini
memastikan permintaan dengan input yang sama dalam jendela debounce tidak
menghitung ulang motor (cache TTL). Sesuai flowchart: "Reset timer 5 detik".
"""
import time


class DebounceCache:
    """Cache TTL sederhana berbasis kunci input (tavg, air, npk, mode)."""

    def __init__(self, ttl_detik=5.0):
        self.ttl = float(ttl_detik)
        self._store = {}  # key -> (timestamp, payload)

    def _live(self, key):
        item = self._store.get(key)
        if item is None:
            return None
        ts, payload = item
        if time.monotonic() - ts > self.ttl:
            del self._store[key]
            return None
        return payload

    def get(self, key):
        """Payload cache bila masih segar, selain itu None."""
        return self._live(key)

    def put(self, key, payload):
        self._store[key] = (time.monotonic(), payload)

    def invalidate(self):
        self._store.clear()

    @staticmethod
    def kunci(tavg, air, npk, mode):
        """Kunci cache dari input yang sudah dibulatkan (anti float noise)."""
        return (mode, round(tavg, 2), round(air, 2), round(npk, 2))
