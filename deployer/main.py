import os
import re
import subprocess
import sys
import time
import json
import shutil
import click
from pathlib import Path

from parser import analyze_repo, parse_prompt

ROOT = Path(__file__).resolve().parent.parent
TERRAFORM_DIR = ROOT / "deployer" / "terraform" / "ec2"   # <— where main.tf lives
STATE_DIR = ROOT / ".state"
STATE_DIR.mkdir(exist_ok=True)

# Resolve terraform binary once (allow override via env)
TERRAFORM_BIN = os.environ.get("TERRAFORM_BIN") or shutil.which("terraform") or "/opt/homebrew/bin/terraform"

def _ensure_terraform_exists():
    if not shutil.which(TERRAFORM_BIN) and not Path(TERRAFORM_BIN).exists():
        print(f"Terraform not found at '{TERRAFORM_BIN}'. Set TERRAFORM_BIN or add terraform to PATH.")
        sys.exit(127)

def run(cmd, cwd=None, env=None):
    # if we were asked to run "terraform", replace with absolute path
    if cmd and cmd[0] == "terraform":
        cmd[0] = TERRAFORM_BIN
    print(f"$ {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=cwd, env=env or os.environ, text=True)
    if proc.returncode != 0:
        sys.exit(proc.returncode)

def terraform_apply(vars_dict):
    _ensure_terraform_exists()
    # write tfvars into the terraform working dir
    tfvars_path = TERRAFORM_DIR / "autodeploy.auto.tfvars.json"
    with open(tfvars_path, "w") as f:
        json.dump(vars_dict, f, indent=2)

    run(["terraform", "init", "-upgrade"], cwd=TERRAFORM_DIR)
    run(["terraform", "apply", "-auto-approve"], cwd=TERRAFORM_DIR)

def terraform_output():
    _ensure_terraform_exists()
    out = subprocess.check_output([TERRAFORM_BIN, "output", "-json"], cwd=TERRAFORM_DIR, text=True)
    j = json.loads(out)
    return {k: v.get("value") for k, v in j.items()}

def terraform_destroy():
    _ensure_terraform_exists()
    run([TERRAFORM_BIN, "destroy", "-auto-approve"], cwd=TERRAFORM_DIR)

@click.group()
def cli():
    pass

@cli.command()
@click.option("--prompt", required=True, help="Natural language instruction, e.g. 'deploy this flask app on aws'")
@click.option("--repo", required=True, help="Git repository URL or local path")
@click.option("--region", default=os.getenv("AWS_DEFAULT_REGION", "us-east-1"), show_default=True)
@click.option("--instance_type", default="t3.micro", show_default=True)
@click.option("--key_name", default="", help="Optional EC2 key pair name (for SSH)")
def deploy(prompt, repo, region, instance_type, key_name):
    intent = parse_prompt(prompt)
    print(f"[intent] {intent}")

    repo_meta = analyze_repo(repo)
    print(f"[repo] {repo_meta}")

    # Decide runtime
    app_type = repo_meta.get("app_type", intent.get("app_type", "python"))
    start_hint = repo_meta.get("start_command", "")
    env_file = repo_meta.get("env_file", "")

    vars_dict = {
        "aws_region": region,
        "instance_type": instance_type,
        "key_name": key_name,
        "repo_url": repo,
        "app_type": app_type,
        "start_hint": start_hint,
        "env_file": env_file,
        "http_port": 80,
    }
    terraform_apply(vars_dict)

    outputs = terraform_output()
    ip = outputs.get("public_ip")
    print(f"\n✅ Deployed! Public IP: http://{ip}\n")

@cli.command()
def destroy():
    terraform_destroy()
    print("✅ Destroyed infrastructure.")

if __name__ == "__main__":
    cli()
