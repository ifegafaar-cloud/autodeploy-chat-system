# Autodeployment Chat System (Starter)

A minimal CLI that takes **natural language + a repo URL/zip** and deploys to **AWS EC2** with **Terraform**.
This is a time-boxed, interview-ready scaffold: opinionated, simple, and extensible.

### High-level flow
1. Parse NL intent (very light rules) → target cloud: AWS, app type: Python/Node, basic options.
2. Clone or accept repo URL.
3. Generate Terraform vars and run `terraform apply` to provision a small EC2 instance.
4. Cloud-init (user-data) bootstraps the instance, installs runtime (Python/Node), pulls the repo, installs deps, and starts the app.
5. The CLI prints the instance public IP and writes logs.

> Note: This first version avoids Docker to keep bootstrap simple. You can switch the user-data to build/run a container later.

### Quickstart
```bash
# 1) Install deps
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2) Export AWS credentials (or use a profile)
export AWS_ACCESS_KEY_ID=...
export AWS_SECRET_ACCESS_KEY=...
export AWS_DEFAULT_REGION=us-east-2

# 3) Deploy
python3 deployer/main.py deploy --prompt "deploy this flask app on aws" --repo "https://github.com/Arvo-AI/hello_world" --key_name "autodeploy-key"

# 4) Destroy when done
python deployer/main.py --destroy
```

### What it supports right now
- Detect **Python** (Flask/Django) via `requirements.txt`, and **Node** via `package.json`.
- Basic start command heuristics:
  - Python: tries `gunicorn` if present, else `python app.py` (looking for `app.py`), else `flask run`.
  - Django: tries `gunicorn <project>.wsgi:application` if it can detect the module; falls back to `python manage.py runserver 0.0.0.0:80`.
  - Node: uses `npm run start` if present, else `node server.js` or `node app.js`.
- Opens ports **80** and **22**. (Feel free to add HTTPS with ACM/ALB later.)

### Extending quickly
- Swap EC2 for **ECS Fargate** or **Elastic Beanstalk** by adding another Terraform module and a simple rule in `deployer/parser.py`.
- Add **Docker** path in `user_data.sh` (commented hooks already present).
- Add inputs like `--instance_type`, `--key_name`, or domain + HTTPS via Route53 + ALB/ACM.

### Deliverables for interview
- This repo
- 1‑minute Loom of: run CLI → see public IP → open app
- Short README note on limitations + next steps
