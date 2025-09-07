# Autodeployment Chat System (Starter)

A minimal CLI that takes **natural language + a repo URL/zip** and deploys to **AWS EC2** with **Terraform**.  

---

### High-level flow
1. Parse NL intent (very light rules) → target cloud: AWS, app type: Python/Node, basic options.
2. Clone or accept repo URL.
3. Generate Terraform vars and run `terraform apply` to provision a small EC2 instance.
4. Cloud-init (user-data) bootstraps the instance, installs runtime (Python/Node), pulls the repo, installs deps, and starts the app.
5. The CLI prints the instance public IP and writes logs.

> **Note:** This first version avoids Docker to keep bootstrap simple. You can switch the user-data to build/run a container later.

---

### Why do we need an AWS Key Pair?
When you launch an EC2 instance, AWS requires an **SSH key pair** to enable secure login.  
- The **public key** is stored in AWS and injected into the instance at boot.  
- The **private key (.pem file)** stays with you, and is required if you want to SSH into the instance for debugging, checking logs, or manual fixes.  
- Without a key pair, you cannot securely access your instance once it’s deployed.  

In this project, the `--key_name` flag ensures that your chosen AWS key pair is attached to the EC2 instance. This way, you can SSH in and check service logs if deployment fails or needs debugging.

---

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
python3 deployer/main.py deploy \
  --prompt "deploy this flask app on aws" \
  --repo "https://github.com/Arvo-AI/hello_world" \
  --key_name "autodeploy-key"

# 4) Destroy when done
python3 deployer/main.py destroy

# 5) Sources & Dependencies

- [Terraform (HashiCorp)](https://developer.hashicorp.com/terraform)  
- [AWS CLI](https://aws.amazon.com/cli/)  
- [Boto3 (AWS SDK for Python)](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)  
- [Click (Python CLI framework)](https://click.palletsprojects.com/)  
- [Flask (for sample apps)](https://flask.palletsprojects.com/)  
- [Gunicorn (Python WSGI server)](https://gunicorn.org/)  
- [Node.js + npm](https://nodejs.org/)  
- [Amazon Linux 2023 AMI](https://docs.aws.amazon.com/linux/al2023/)  
- GitHub repo example: [Arvo-AI/hello_world](https://github.com/Arvo-AI/hello_world)
