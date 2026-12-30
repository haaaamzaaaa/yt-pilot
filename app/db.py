load_dotenv()
import os
import httpx
from dotenv import load_dotenv
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")


def _headers(token: str, prefer: str = "return=representation") -> dict:
    return {
        "apikey": SUPABASE_PUBLISHABLE_KEY,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": prefer,
    }


async def sb_get(table: str, token: str, params: dict):
    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.get(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers(token), params=params)
        r.raise_for_status()
        return r.json()


async def sb_insert(table: str, token: str, payload: dict):
    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.post(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers(token), json=payload)
        r.raise_for_status()
        return r.json()


async def sb_patch(table: str, token: str, params: dict, payload: dict):
    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.patch(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers(token), params=params, json=payload)
        r.raise_for_status()
        return r.json()


async def sb_delete(table: str, token: str, params: dict):
    async with httpx.AsyncClient(timeout=15.0) as client:
        r = await client.delete(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers(token, "return=minimal"), params=params)
        r.raise_for_status()