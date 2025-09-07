import os
import json
import re
import tempfile
from pathlib import Path
from git import Repo

def parse_prompt(prompt: str) -> dict:
    p = prompt.lower()
    out = {"cloud": "aws", "app_type": "python"}
    if "node" in p or "next.js" in p or "express" in p or "npm" in p:
        out["app_type"] = "node"
    if "django" in p:
        out["app_type"] = "python"
        out["framework"] = "django"
    if "flask" in p:
        out["app_type"] = "python"
        out["framework"] = "flask"
    m = re.search(r"us-(\w+)-\d", p)
    if m:
        out["region"] = f"us-{m.group(1)}-1"
    return out

def _safe_clone(repo_url: str) -> Path:
    work = Path(tempfile.mkdtemp(prefix="repo_"))
    if os.path.isdir(repo_url) and Path(repo_url, ".git").exists():
        Repo.clone_from(repo_url, work)
    else:
        Repo.clone_from(repo_url, work)
    return work

def analyze_repo(repo_url: str) -> dict:
    path = _safe_clone(repo_url)
    meta = {"path": str(path), "app_type": "python", "start_command": "", "env_file": ""}

    req = path / "requirements.txt"
    pkg = path / "package.json"
    if pkg.exists():
        meta["app_type"] = "node"
        try:
            j = json.loads(pkg.read_text())
            if "scripts" in j and "start" in j["scripts"]:
                meta["start_command"] = "npm run start"
            elif (path / "server.js").exists():
                meta["start_command"] = "node server.js"
            elif (path / "app.js").exists():
                meta["start_command"] = "node app.js"
        except Exception:
            pass

    if req.exists():
        meta["app_type"] = "python"
        # Basic heuristics
        txt = req.read_text().lower()
        if "gunicorn" in txt:
            # We will let user_data pick the module
            meta["start_command"] = "gunicorn"
        elif (path / "manage.py").exists():
            meta["start_command"] = "django"
        elif (path / "app.py").exists():
            meta["start_command"] = "python app.py"
        else:
            meta["start_command"] = ""

    # env file hint
    for name in [".env", ".env.example", "env.example"]:
        if (path / name).exists():
            meta["env_file"] = name
            break

    return meta
