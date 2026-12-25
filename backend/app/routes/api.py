import os, json
from pathlib import Path
from fastapi import APIRouter, Request
from ..services.copilot import Brief, Question, changes, extract, explain
from ..services.requirement_parser import contracts
from ..services.agnes_service import model
from ..services.rtl_generator import generate
from ..services.ai_debugger import repair
from ..services.report_generator import summary
from ..schemas.design import Proposal, Design
from ..models.project import Project
from ..database.projects import projects
from ..utils.worker import verify

api = APIRouter(prefix="/api")


@api.get("/catalog")
def catalog():
    return dict(
        circuits=contracts(), online=bool(os.getenv("AGNES_API_KEY")), model=model
    )


@api.post("/verify")
def check(item: Design, request: Request):
    if request.state.preview:
        circuit = contracts().get(item.name)
        if not circuit or item.code not in (circuit["code"], circuit["faulty"]):
            from fastapi import HTTPException
            raise HTTPException(403, "Preview supports only Reset or Load bug designs.")

    result = verify(item.name, item.code)
    result["checks"] = summary(result["rows"])
    return result


@api.post("/agnes")
def ai(item: Proposal):
    output = repair(item) if item.code else generate(item)
    return dict(**output, diff=changes(item.code or item.previous, output["code"]))


@api.post("/extract")
def analyze(item: Brief):
    return extract(item)


@api.post("/assistant")
def assist(item: Question):
    return explain(item)


@api.get("/projects")
def listing(request: Request):
    return projects(request.state.owner)


@api.post("/projects")
def save(item: Project, request: Request):
    if item.name not in contracts():
        raise ValueError("Unknown circuit")
    return projects(request.state.owner, item)


@api.get("/benchmark")
def benchmark():
    folder = Path(os.getenv("RESULTS", "benchmarks/results"))
    live = folder / "live.json"
    local = folder / "phase7.json"
    if not local.exists():
        local = Path("benchmarks/results/phase7.json")
    return dict(
        local=json.loads(local.read_text()),
        live=json.loads(live.read_text()) if live.exists() else [],
    )
