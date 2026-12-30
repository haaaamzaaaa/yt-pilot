import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse

load_dotenv()
URL = os.environ["SUPABASE_URL"].rstrip("/")
KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]  # public key, safe for the browser
PAGE = Path(__file__).parent.parent / "static" / "index.html"

app = FastAPI(title="FYP Video Agent")


@app.get("/")
def home():
    return FileResponse(PAGE)


@app.get("/config")
def config():
    return {"url": URL, "key": KEY}


@app.get("/api/me")
async def me(authorization: str = Header(default="")):
    """Protected route: Supabase checks the login token before we return data."""
    headers = {"apikey": KEY, "Authorization": authorization}
    async with httpx.AsyncClient() as client:
        user = await client.get(f"{URL}/auth/v1/user", headers=headers)
        if user.status_code != 200:
            raise HTTPException(401, "Please sign in again.")
        rows = await client.get(f"{URL}/rest/v1/profiles?select=*", headers=headers)
        if rows.status_code != 200 or not rows.json():
            raise HTTPException(404, "Profile not found. Did you run schema.sql?")
    return rows.json()[0]
