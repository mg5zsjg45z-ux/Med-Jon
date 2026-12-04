"""Limitador de taxa em memória (janela deslizante), por cliente.

Adequado a uma única instância local; não substitui um limitador de borda.
"""
import os
import time
from collections import defaultdict, deque
from fastapi import HTTPException, Request

_hits = defaultdict(deque)

def reset():
    _hits.clear()

def limit_per_minute():
    try:
        return max(1, int(os.getenv("MEDJON_RATE_LIMIT_PER_MINUTE", "30")))
    except ValueError:
        return 30

def rate_limit(request: Request):
    client = request.client.host if request.client else "desconhecido"
    now = time.monotonic()
    window = _hits[client]
    while window and now - window[0] >= 60:
        window.popleft()
    if len(window) >= limit_per_minute():
        raise HTTPException(429, "Limite de requisições excedido", headers={"Retry-After": "60"})
    window.append(now)
