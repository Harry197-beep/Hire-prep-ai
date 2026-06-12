# 🎯 HirePrep AI — AI Interview Simulator
> Built for Algonova · Powered by Groq LLaMA3-70B

Simulate real job interviews with AI. Get scored on Clarity, Technical Depth, and Confidence — plus a full report with strengths, improvements, AI risk score, and a 30-day roadmap.

---

## 🚀 Setup (5 minutes)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get your FREE Groq API key
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up (free)
3. Create an API key

### 3. Set your API key

**Option A — Environment variable (recommended):**
```bash
# Windows
set GROQ_API_KEY=your_key_here

# Mac/Linux
export GROQ_API_KEY=your_key_here
```

**Option B — Streamlit secrets:**
Create `.streamlit/secrets.toml`:
```toml
GROQ_API_KEY = "your_key_here"
```
Then update `interview_engine.py` line with:
```python
api_key=st.secrets["GROQ_API_KEY"]
```

### 4. Run the app
```bash
streamlit run app.py
```

Opens at: `http://localhost:8501`

---

## 🧠 How It Works

```
User selects role + difficulty
        ↓
AI generates 5 tailored interview questions
        ↓
User answers each question
        ↓
LLM scores: Clarity | Technical Depth | Confidence
        ↓
Final report: Overall score + Verdict + Strengths
             + Improvements + AI Risk Score + Roadmap
```

---

## 🎯 Roles Supported
| Role | Focus |
|------|-------|
| 💻 Software Engineer | Algorithms, system design, debugging |
| 📦 Product Manager | Prioritization, roadmapping, stakeholders |
| 🎨 UI/UX Designer | Research, prototyping, design systems |
| 📣 Marketing | Campaigns, analytics, brand strategy |
| 📊 Data Analyst | SQL, Python, visualization, insights |

---

## 📁 Project Structure
```
hireprep_ai/
├── app.py              ← Streamlit UI (all 3 stages)
├── interview_engine.py ← Core logic + Groq API calls
├── config.py           ← Roles, prompts, constants
├── requirements.txt
└── README.md
```

---

## 🏆 Tech Stack
- **Python** + **Streamlit** — UI framework
- **Groq API** (LLaMA3-70B) — AI backbone
- **OOP** — InterviewSession class
- **JSON** — Structured scoring output

---

*Made for Algonova 2026 · AI Automation Track*