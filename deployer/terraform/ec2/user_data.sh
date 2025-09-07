#!/bin/bash
set -euxo pipefail

echo "==== Autodeploy bootstrap starting ====" | tee /var/log/autodeploy.log

# Amazon Linux 2023 uses dnf; fall back to yum if needed
if command -v dnf >/dev/null 2>&1; then
  dnf -y update || true
  dnf -y install git python3 python3-pip || true
else
  yum -y update || true
  yum -y install git python3-pip || true
fi

# Clone the repository into /opt/app (once)
mkdir -p /opt
cd /opt
if [ ! -d /opt/app ]; then
  git clone ${repo_url} app
fi

# Nested repo support (hello_world has /app folder)
APP_DIR="/opt/app"
if [ -d "/opt/app/app" ]; then
  APP_DIR="/opt/app/app"
  echo "[bootstrap] Using nested app directory: $APP_DIR" | tee -a /var/log/autodeploy.log
fi
cd "$APP_DIR"

# Python deps (fallback to Flask if no requirements.txt)
if [ -f requirements.txt ]; then
  pip3 install -r requirements.txt
else
  pip3 install flask || true
fi

# Make Flask listen on 0.0.0.0:80 and fix hardcoded localhost in the demo
if [ -f app.py ]; then
  sed -i 's/host=["\x27]127\.0\.0\.1["\x27]/host="0.0.0.0"/g' app.py || true
  sed -i 's/port=\s*[0-9]\+/port=80/g' app.py || true
fi
if [ -f templates/index.html ]; then
  sed -i 's|http://localhost:5000/api/message|/api/message|g' templates/index.html || true
fi

# Choose start command (honor start_hint if provided)
START="${start_hint}"
if [ -z "$START" ]; then
  if [ -f app.py ]; then
    START="python3 app.py"
  else
    START="python3 -m http.server ${http_port}"
  fi
fi
echo "[bootstrap] Using start: $START" | tee -a /var/log/autodeploy.log

# systemd service
cat >/etc/systemd/system/app.service <<EOF
[Unit]
Description=Flask App
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$APP_DIR
ExecStart=/bin/bash -lc '$START'
Restart=always
Environment=PORT=${http_port}
StandardOutput=append:/var/log/app.log
StandardError=append:/var/log/app.err

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable app
systemctl start app

echo "==== Autodeploy bootstrap complete ====" | tee -a /var/log/autodeploy.log
