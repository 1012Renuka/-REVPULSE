# ⚡ RevPulse / RecovAI - AI Payment Recovery Agent

**Autonomous multi-agent system that recovers failed payments using AI-driven decision-making, intelligent retry scheduling, and real Razorpay integration.**

## 🎯 Problem
Merchants lose significant revenue daily when payments fail due to fixable issues (insufficient funds, bank timeouts, authentication failures). Without intelligent follow-up, that money is abandoned.

## 🚀 Solution
RevPulse is an end-to-end "detect → diagnose → decide → act → track" system that:
- **Detects** payment failures via transaction data.
- **Diagnoses** root cause using AI analysis.
- **Decides** optimal recovery strategy with probability scoring.
- **Acts** by generating real Razorpay payment links.
- **Tracks** every decision in an immutable audit log.

## 🧠 Multi-Agent Architecture

| Agent | Role |
|-------|------|
| **Orchestrator** | Coordinates the complete workflow |
| **Failure Diagnosis** | Identifies root cause and severity |
| **Decision Intelligence** | Evaluates recovery probability and selects strategy |
| **Recovery Execution** | Generates Razorpay payment links |
| **Customer Communication** | Drafts personalized recovery messages |
| **Learning Agent** | Records outcomes for future tuning |
| **Human Escalation** | Routes high-risk cases for manual review |

## ✨ Key Features

### 📊 Dashboard
- Real-time KPIs: Total Revenue, Revenue at Risk, AI Recovery Score, Recovery Rate
- Interactive AI Decision Network graph
- Recovered vs At-Risk split
- Failure reason breakdown

### 🔄 Intelligent Retry Engine
- Schedules retries at optimal times per failure reason
- Enforces configurable retry limits
- Blocks duplicate retries (transaction-risk protection)
- Live countdown for scheduled retries

### 👤 Customer Intelligence
- Per-customer reliability scoring (High/Medium/Low)
- Historical transaction analysis
- Personalized recovery recommendations
- Most common failure reason detection

### 🔮 Revenue Forecasting
- AI-powered expected-value calculations
- Honest separation: Predicted (model) vs Confirmed (actual)
- Forecast snapshots with trend visualization
- Transparency-first design (no fabricated numbers)

### 🛡️ Security & Trust
- **Hash-chained audit log** — tamper-evident decision history
- **Webhook signature verification** — HMAC-SHA256 validation
- **Idempotency protection** — prevents duplicate event processing
- Secure API credential management via `.env`

## 🛠️ Tech Stack

- **Backend:** Python 3.12
- **Dashboard:** Streamlit
- **Database:** SQLite
- **Payment Gateway:** Razorpay API (test mode)
- **Visualizations:** Plotly
- **AI:** Rule-based decision engine with probability scoring

## 📦 Installation

```bash
git clone https://github.com/1012Renuka/-REVPULSE.git
cd -REVPULSE
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# Create .env file with:
# RZP_KEY_ID=rzp_test_XXXXXXXXXXXX
# RZP_KEY_SECRET=YYYYYYYYYYYYYYYY
streamlit run app.py