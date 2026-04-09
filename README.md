# CareerCompass AI 🧭
### Production-Ready Career Advisor Chatbot — Powered by Google Gemini

A domain-specific, multi-turn conversational AI chatbot for career guidance, built with clean architecture, advanced prompt engineering, and deployed on AWS EC2.

---

## Architecture

```
User (Browser)
      │
      ▼
┌─────────────────────────────────────────────────────┐
│  Streamlit UI Layer  (app/main.py)                  │
│  - Chat interface, session display, sidebar         │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│  Session Manager  (modules/session_manager.py)      │
│  - Multi-turn memory, history, token tracking       │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│  Prompt Manager  (prompts/career_prompts.py)        │
│  - System prompts, role instructions, constraints   │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│  Gemini Client  (modules/gemini_client.py)          │
│  - API calls, error handling, fallbacks, logging    │
└──────────────────────┬──────────────────────────────┘
                       │
              Google Gemini API
              (gemini-1.5-flash)
```

---

## Project Structure

```
career-advisor-chatbot/
├── app/
│   ├── main.py                    # Streamlit UI
│   ├── config.py                  # Environment config
│   ├── requirements.txt
│   ├── .env.example               # Copy to .env
│   ├── modules/
│   │   ├── gemini_client.py       # Gemini API wrapper
│   │   ├── session_manager.py     # Conversation memory
│   │   └── logger.py              # Centralized logging
│   ├── prompts/
│   │   └── career_prompts.py      # Prompt engineering
│   └── assets/
│       └── styles.css             # Custom UI theme
│
├── infrastructure/
│   └── deploy_ec2.sh              # EC2 deployment script
│
├── tests/
│   └── test_app.py                # Unit tests (pytest)
│
└── README.md
```

---

## Quick Start (Local)

### Step 1 — Get Gemini API Key
1. Go to 👉 https://aistudio.google.com/app/apikey
2. Click **"Create API Key"**
3. Copy the key

### Step 2 — Clone & Install
```bash
git clone https://github.com/your-org/career-advisor-chatbot.git
cd career-advisor-chatbot/app
pip install -r requirements.txt
```

### Step 3 — Configure
```bash
cp .env.example .env
# Edit .env and paste your API key:
# GEMINI_API_KEY=AIza...your_key_here
```

### Step 4 — Run
```bash
streamlit run main.py
# Opens at → http://localhost:8501
```

---

## Deploy on AWS EC2

### Step 1 — Launch EC2 Instance
- AMI: Amazon Linux 2023 or Ubuntu 22.04
- Instance: t3.small or t3.medium
- Security Group: Open port **8501** (Custom TCP) and **22** (SSH)

### Step 2 — SSH Into Instance
```bash
ssh -i your-key.pem ec2-user@<your-ec2-ip>
```

### Step 3 — Upload App Files
```bash
# From your local machine:
scp -r ./career-advisor-chatbot ec2-user@<IP>:/opt/career-advisor/
```

### Step 4 — Run Deployment Script
```bash
chmod +x /opt/career-advisor/infrastructure/deploy_ec2.sh
sudo bash /opt/career-advisor/infrastructure/deploy_ec2.sh
```

### Step 5 — Set API Key
```bash
sudo nano /opt/career-advisor/app/.env
# Set: GEMINI_API_KEY=your_actual_key
sudo systemctl restart career-advisor
```

### Step 6 — Access the App
```
http://<your-ec2-public-ip>:8501
```

---

## Features

| Feature | Implementation |
|---|---|
| Multi-turn memory | `SessionManager` with Gemini-format history |
| Prompt engineering | 8 focus modes × 4 experience levels = 32 prompt variants |
| Secure API key | `.env` file + `python-dotenv`, never hardcoded |
| Error handling | Blocked prompts, API errors, fallback responses |
| Logging | File + console with daily rotation |
| Token optimization | `MAX_TOKENS=1024`, history trimming at 20 turns |
| EC2 deployment | Systemd service (auto-restart on crash/reboot) |

---

## Running Tests

```bash
cd career-advisor-chatbot
pip install pytest
pytest tests/ -v
```

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | ✅ Yes | — | Get from aistudio.google.com |
| `GEMINI_MODEL` | No | `gemini-1.5-flash` | Model to use |
| `MAX_TOKENS` | No | `1024` | Max response tokens |
| `LOG_LEVEL` | No | `INFO` | DEBUG/INFO/WARNING |

---

## EC2 Management Commands

```bash
# Check app status
systemctl status career-advisor

# View live logs
journalctl -u career-advisor -f

# Restart after config change
systemctl restart career-advisor

# Stop the app
systemctl stop career-advisor
```
