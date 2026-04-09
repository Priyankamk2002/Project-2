#!/bin/bash
# ═══════════════════════════════════════════════════════════════
# CareerCompass AI — EC2 Deployment Script
# Run this on a fresh Amazon Linux 2023 / Ubuntu 22.04 EC2 instance
# ═══════════════════════════════════════════════════════════════

set -euo pipefail
exec > >(tee /var/log/deploy.log) 2>&1

echo "═══════════════════════════════════════"
echo "  CareerCompass AI — Deployment Start"
echo "═══════════════════════════════════════"

# ── Detect OS ─────────────────────────────────────────────────────
if command -v dnf &>/dev/null; then
    PKG_MGR="dnf"
    dnf update -y
    dnf install -y python3.11 python3.11-pip git
else
    PKG_MGR="apt"
    apt-get update -y
    apt-get install -y python3.11 python3.11-pip python3.11-venv git
fi

# ── App Setup ──────────────────────────────────────────────────────
APP_DIR="/opt/career-advisor"
APP_USER="appuser"

useradd -r -s /bin/false "$APP_USER" 2>/dev/null || true
mkdir -p "$APP_DIR"

# Copy application files (or clone from your repo)
# git clone https://github.com/your-org/career-advisor-chatbot.git "$APP_DIR"
# For manual deploy: scp -r ./app ec2-user@<IP>:/opt/career-advisor/

# ── Python Environment ─────────────────────────────────────────────
python3.11 -m venv "$APP_DIR/venv"
source "$APP_DIR/venv/bin/activate"
pip install --upgrade pip
pip install -r "$APP_DIR/app/requirements.txt"

# ── Environment Variables ──────────────────────────────────────────
# Set your actual Gemini API key here
cat > "$APP_DIR/app/.env" << 'EOF'
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
GEMINI_MODEL=gemini-1.5-flash
MAX_TOKENS=1024
LOG_LEVEL=INFO
EOF

chmod 600 "$APP_DIR/app/.env"

# ── Streamlit Config ───────────────────────────────────────────────
mkdir -p "$APP_DIR/app/.streamlit"
cat > "$APP_DIR/app/.streamlit/config.toml" << 'EOF'
[server]
port = 8501
headless = true
enableCORS = false
enableXsrfProtection = true
address = "0.0.0.0"

[browser]
gatherUsageStats = false

[theme]
base = "dark"
primaryColor = "#10b981"
backgroundColor = "#0a0f1e"
secondaryBackgroundColor = "#0d1426"
textColor = "#d4dce8"
EOF

chown -R "$APP_USER:$APP_USER" "$APP_DIR"

# ── Systemd Service ────────────────────────────────────────────────
cat > /etc/systemd/system/career-advisor.service << EOF
[Unit]
Description=CareerCompass AI Chatbot (Streamlit)
After=network.target

[Service]
Type=simple
User=$APP_USER
WorkingDirectory=$APP_DIR/app
EnvironmentFile=$APP_DIR/app/.env
ExecStart=$APP_DIR/venv/bin/streamlit run main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable career-advisor
systemctl start career-advisor

# ── Verify ────────────────────────────────────────────────────────
sleep 5
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo "check-your-ec2-console")

echo ""
echo "═══════════════════════════════════════"
echo "  ✅ Deployment Complete!"
echo "═══════════════════════════════════════"
echo ""
echo "  App URL: http://$PUBLIC_IP:8501"
echo ""
echo "  Check status: systemctl status career-advisor"
echo "  View logs:    journalctl -u career-advisor -f"
echo "  Edit API key: nano $APP_DIR/app/.env"
echo ""
