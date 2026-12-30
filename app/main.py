from datetime import datetime, timezone
from typing import Literal
from fastapi import Depends, Header, HTTPException, status
from pydantic import BaseModel
from app.db import sb_delete, sb_get, sb_insert, sb_patch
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
import os
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import httpx

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")
REDIRECT_URL = os.getenv("REDIRECT_URL", "http://localhost:8501")

app = FastAPI(title="YT Pilot API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        REDIRECT_URL,
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if os.path.isdir("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "sprint": "2.1",
        "supabase_configured": bool(SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY),
    }


@app.get("/auth/config")
def auth_config():
    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Supabase environment variables are missing.",
        )
    return {
        "supabase_url": SUPABASE_URL,
        "publishable_key": SUPABASE_PUBLISHABLE_KEY,
        "redirect_url": REDIRECT_URL,
    }


async def get_current_user(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Bearer token.",
        )
    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Supabase environment variables are missing.",
        )

    token = authorization.removeprefix("Bearer ").strip()
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            f"{SUPABASE_URL}/auth/v1/user",
            headers={
                "Authorization": f"Bearer {token}",
                "apikey": SUPABASE_PUBLISHABLE_KEY,
            },
        )

    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token verification failed.",
        )
    return resp.json()


@app.get("/me")
async def read_me(user=Depends(get_current_user)):
    return {
        "id": user.get("id"),
        "email": user.get("email"),
        "user_metadata": user.get("user_metadata", {}),
    }
class ProjectCreate(BaseModel):
    title: str
    topic: str | None = None


class ProjectUpdate(BaseModel):
    title: str | None = None
    topic: str | None = None
    status: Literal["draft", "generating", "completed", "failed"] | None = None


class VideoJobCreate(BaseModel):
    project_id: str


class VideoJobUpdate(BaseModel):
    status: Literal["queued", "running", "completed", "failed"] | None = None
    progress: int | None = None
    output_url: str | None = None
    error_message: str | None = None


def _extract_token(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Bearer token.")
    return authorization.split(" ", 1)[1].strip()


@app.get("/projects")
async def list_projects(user=Depends(get_current_user), authorization: str | None = Header(default=None)):
    token = _extract_token(authorization)
    return await sb_get("projects", token, {"user_id": f"eq.{user['id']}", "order": "created_at.desc"})


@app.post("/projects", status_code=status.HTTP_201_CREATED)
async def create_project(body: ProjectCreate, user=Depends(get_current_user), authorization: str | None = Header(default=None)):
    token = _extract_token(authorization)
    rows = await sb_insert("projects", token, {
        "user_id": user["id"],
        "title": body.title,
        "topic": body.topic,
        "status": "draft",
    })
    return rows[0]


@app.patch("/projects/{project_id}")
async def update_project(project_id: str, body: ProjectUpdate, user=Depends(get_current_user), authorization: str | None = Header(default=None)):
    token = _extract_token(authorization)
    payload = body.model_dump(exclude_none=True)
    payload["updated_at"] = datetime.now(timezone.utc).isoformat()
    rows = await sb_patch("projects", token, {"id": f"eq.{project_id}", "user_id": f"eq.{user['id']}"}, payload)
    if not rows:
        raise HTTPException(status_code=404, detail="Project not found.")
    return rows[0]


@app.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: str, user=Depends(get_current_user), authorization: str | None = Header(default=None)):
    token = _extract_token(authorization)
    await sb_delete("projects", token, {"id": f"eq.{project_id}", "user_id": f"eq.{user['id']}"})


@app.get("/projects/{project_id}/jobs")
async def list_jobs(project_id: str, user=Depends(get_current_user), authorization: str | None = Header(default=None)):
    token = _extract_token(authorization)
    return await sb_get("video_jobs", token, {
        "project_id": f"eq.{project_id}",
        "user_id": f"eq.{user['id']}",
        "order": "created_at.desc",
    })


@app.post("/projects/{project_id}/jobs", status_code=status.HTTP_201_CREATED)
async def create_job(project_id: str, body: VideoJobCreate, user=Depends(get_current_user), authorization: str | None = Header(default=None)):
    token = _extract_token(authorization)
    rows = await sb_insert("video_jobs", token, {
        "project_id": project_id,
        "user_id": user["id"],
        "status": "queued",
        "progress": 0,
    })
    return rows[0]


@app.patch("/jobs/{job_id}")
async def update_job(job_id: str, body: VideoJobUpdate, user=Depends(get_current_user), authorization: str | None = Header(default=None)):
    token = _extract_token(authorization)
    payload = body.model_dump(exclude_none=True)
    payload["updated_at"] = datetime.now(timezone.utc).isoformat()
    rows = await sb_patch("video_jobs", token, {"id": f"eq.{job_id}", "user_id": f"eq.{user['id']}"}, payload)
    if not rows:
        raise HTTPException(status_code=404, detail="Job not found.")
    return rows[0]