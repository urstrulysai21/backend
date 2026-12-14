import os
import io
import zipfile
import logging
from pathlib import Path
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from orchestrator import orchestrator, AppPromptRequest, ChallengeVerifyRequest
from presets import PRESETS

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("LunorAppStudioAPI")

app = FastAPI(
    title="Lunor App Studio - AI Mobile Engineering Engine",
    description="Backend engine powering the 6-stage cognitive paradigm: Prompt -> Understand -> Plan -> Build -> Explain -> Learn",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/", response_class=HTMLResponse)
def root_page():
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return HTMLResponse("<h2>Lunor App Studio Engine is Active</h2><p>Visit <a href='/docs'>/docs</a> for the API.</p>")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Lunor App Studio Engine",
        "engine_version": "1.0.0",
        "paradigms": ["Prompt", "Understand", "Plan", "Build", "Explain", "Learn"]
    }

@app.get("/api/presets")
def get_presets():
    return {"status": "success", "presets": orchestrator.list_presets()}

@app.get("/api/preset/{preset_id}")
def get_single_preset(preset_id: str):
    preset = orchestrator.get_preset(preset_id)
    if not preset:
        raise HTTPException(status_code=404, detail="Preset not found")
    return {"status": "success", "preset": preset}

@app.post("/api/understand")
async def api_understand(req: AppPromptRequest):
    return await orchestrator.execute_understand(req)

@app.post("/api/plan")
async def api_plan(req: AppPromptRequest, payload: Dict[str, Any] = Body(default={})):
    understand_data = payload.get("understand", {})
    return await orchestrator.execute_plan(req, understand_data)

@app.post("/api/build")
async def api_build(req: AppPromptRequest, payload: Dict[str, Any] = Body(default={})):
    plan_data = payload.get("plan", {})
    return await orchestrator.execute_build(req, plan_data)

@app.post("/api/explain")
async def api_explain(req: AppPromptRequest, payload: Dict[str, Any] = Body(default={})):
    build_data = payload.get("build", {})
    return await orchestrator.execute_explain(req, build_data)

@app.post("/api/learn")
async def api_learn(req: AppPromptRequest, payload: Dict[str, Any] = Body(default={})):
    build_data = payload.get("build", {})
    return await orchestrator.execute_learn(req, build_data)

@app.post("/api/pipeline")
async def api_pipeline(req: AppPromptRequest):
    return await orchestrator.run_full_pipeline(req)

@app.post("/api/verify-challenge")
def api_verify_challenge(req: ChallengeVerifyRequest):
    return orchestrator.verify_challenge(req)

@app.get("/api/export/{app_id}")
def export_project_zip(app_id: str):
    """Packages the generated multi-file mobile app into a downloadable ZIP archive."""
    preset = PRESETS.get(app_id)
    files = {}
    if preset and "build" in preset and "files" in preset["build"]:
        files = preset["build"]["files"]
    else:
        files = {
            "App.js": "// Lunor App Studio Generated Code\nimport React from 'react';\nimport { View, Text } from 'react-native';\nexport default function App() { return <View><Text>Hello Lunor</Text></View>; }\n",
            "package.json": '{"name": "lunor-mobile-app", "version": "1.0.0"}'
        }

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, content in files.items():
            zf.writestr(filename, content)
        readme = f"# {app_id.upper()} - Built with Lunor App Studio\n\nAI-Engineered Mobile Application following the cognitive paradigm:\nPrompt -> Understand -> Plan -> Build -> Explain -> Learn.\n\n## Quick Start\n```bash\nnpm install\nnpx expo start\n```\n"
        zf.writestr("README.md", readme)

    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={app_id}-project.zip"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8080, reload=True)
