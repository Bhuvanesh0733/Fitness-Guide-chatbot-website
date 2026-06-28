# FitGuide AI

A full-stack personal fitness coach web app. It connects to your real Google Fit data, lets an AI write and send you personalised daily reports to your Gmail, and answers fitness questions using a hybrid of rule-based routing and Llama 3.1 via Groq — all free to run.

---

## What this actually is

Most fitness chatbots are just a thin wrapper around a language model. This one has a few more layers working together.

When you sign in with Google, the app pulls your actual steps, calories burned, active minutes, and heart rate from Google Fit. That data feeds directly into every AI response, so when you ask "how did I do today?" you get an answer based on real numbers, not generic advice. When you click "Send My Daily Report," the AI reads your Fit data, writes a personalised coaching email, and sends it to your Gmail inbox through the Gmail API — no third-party email service, no password sharing.

The chat itself uses session memory, meaning the AI remembers what you said earlier in the conversation and references it naturally. Ask about your squat form, then ask a follow-up — it knows what you were talking about.

On top of that, a rule-based keyword agent handles common fitness topics instantly without hitting the API, which keeps things fast. Groq only gets called when the question needs genuine reasoning. The right sidebar pulls live fitness blog articles from RSS feeds and rotates a different evidence-backed tip every day.

---

## Features

**Google Fit Integration**
Real-time steps, calories burned, active minutes, and heart rate pulled directly from your Google account. Displayed as live tiles with progress bars. Refreshes every two minutes automatically.

**AI-Written Gmail Reports**
One click sends a personalised daily fitness report to your inbox. Llama 3.1 writes the email using your actual Fit stats — what you did well, what needs work, one specific action for tomorrow. Arrives as a styled HTML email with stat cards and progress bars.

**Personalised AI Fitness Coach**
Powered by Llama 3.1 via Groq. Knows your real fitness data, remembers the conversation, gives advice based on your actual numbers. Asks follow-up questions. Speaks like a coach, not a chatbot.

**Hybrid Response System**
A keyword rule router catches common topics (core, arms, legs, cardio, diet, recovery) and responds instantly with no API call. Ambiguous or complex questions go to Groq. This keeps latency low for 80% of messages.

**BMI and Macro Calculator**
Input age, gender, height, weight, goal, and activity level. Get daily calorie target, protein, carb, and fat breakdown using the Mifflin-St Jeor BMR formula. BMI calculated with a colour-coded category badge.

**Live Fitness Blog Feed**
Pulls recent articles from Men's Health, Healthline, WebMD, and Medical News Today via RSS. Falls back to curated links if feeds are unavailable.

**Dark Mode, Session Stats, Topic Tracker**
Full dark mode toggle. Sidebar tracks messages sent, questions asked, and top topic by frequency. Quick-topic chips fire preset questions directly.

---

## Architecture

```
User (browser)
    |
    |-- Google OAuth2 login (one click)
    |       |
    |       |-- Google Fit API  -->  steps, calories, heart rate, active minutes
    |       |-- Gmail API       -->  send AI-written daily report
    |       |-- User Info API   -->  name, email, profile picture
    |
    |-- Chat message
    |       |
    |       |-- simple_agent.py (keyword router)
    |       |       |-- matched  -->  instant rule-based answer
    |       |       |-- no match -->  Groq API (Llama 3.1)
    |       |                           + session history (last 20 turns)
    |       |                           + real Fit data context
    |       |
    |       |-- fitness_reviews.csv  -->  random relevant review surfaced per response
    |
    |-- /blogs  -->  RSS feed fetch  -->  live fitness articles
    |-- /send-reminder  -->  Groq writes email  -->  Gmail API sends it
```

---

## Project structure

```
fitness-advanced/
├── main.py               # Flask app, all routes, OAuth session handling
├── google_auth.py        # Google OAuth2 flow, Fit API fetch, Gmail API send
├── simple_agent.py       # Keyword rule router, food calorie suggester
├── emailer.py            # AI email body generation, HTML email builder
├── vector.py             # ChromaDB vector store (optional RAG layer)
├── fitness_reviews.csv   # User reviews dataset with ratings
├── requirements.txt
└── templates/
    └── index.html        # Full frontend, single file, no build step
```

---

## Setup

### Prerequisites

- Python 3.10 or higher
- A free Groq account at [console.groq.com](https://console.groq.com)
- A Google Cloud project with OAuth credentials (instructions below)

### 1. Create a virtual environment

```bash
python -m venv venv
```

Windows:
```powershell
venv\Scripts\activate
```

Mac/Linux:
```bash
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Groq API key

Windows PowerShell:
```powershell
$env:GROQ_API_KEY="gsk_your-key-here"
```

Mac/Linux:
```bash
export GROQ_API_KEY="gsk_your-key-here"
```

### 4. Set up Google OAuth (10 minutes, free)

This is what enables Google Fit and Gmail. You only do this once.

1. Go to [console.cloud.google.com](https://console.cloud.google.com) and create a new project named `FitGuide`
2. Go to **APIs and Services > Enable APIs** and enable these three:
   - Fitness API
   - Gmail API
   - Google People API
3. Go to **OAuth consent screen > External**, fill in app name `FitGuide` and your email, then add yourself as a **Test User**
4. Go to **Credentials > Create Credentials > OAuth 2.0 Client ID**
   - Application type: Web application
   - Authorised redirect URI: `http://localhost:5000/oauth2callback`
5. Download the JSON file, rename it `client_secrets.json`, and place it in the project root

### 5. Run

```powershell
$env:GROQ_API_KEY="gsk_your-key-here"
python main.py
```

Open `http://127.0.0.1:5000` in your browser, click **Sign in with Google**, approve the permissions, and the app is fully connected.

---

## Response modes

| Mode | Behaviour |
|------|-----------|
| Quick Mode | Keyword router handles known fitness topics instantly. Falls back to Groq when no keyword matches. |
| AI Mode | Every message goes through Groq with your Fit data and full conversation history attached. |

Switch between them with the toggle in the chat header.

---

## Gmail report

The daily report email is written entirely by the AI. It reads your real Google Fit stats for the day, identifies what went well and what needs attention, and gives one specific action for tomorrow. The email arrives as styled HTML with stat cards and progress bars. No email password required — it sends through your own Gmail account via the Gmail API using the OAuth token you already approved.

Click **Send My Daily Report** in the right sidebar at any time to trigger it manually.

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| Backend | Flask (Python) |
| AI / LLM | Llama 3.1 8B via Groq API (free tier) |
| Google integration | Google Fit API, Gmail API, OAuth2 via `google-auth-oauthlib` |
| Rule engine | Custom keyword router in `simple_agent.py` |
| Review data | Pandas, local CSV |
| Frontend | Vanilla HTML/CSS/JS, no framework, no build step |

---

## Requirements

```
flask
groq
pandas
google-auth
google-auth-oauthlib
google-auth-httplib2
google-api-python-client
```

---

## Known limits

Google OAuth in development mode only allows users you manually add as Test Users in the Cloud Console. That is fine for personal use. Publishing it publicly requires Google's app verification process, which takes a few weeks and needs a privacy policy.

The Groq free tier allows 14,400 requests per day. For personal use this is nowhere near a constraint. The keyword router also reduces API calls significantly since common questions never reach Groq at all.

Google Fit only returns data that was actually synced to your account. If your phone or watch did not sync recently, the numbers may be zero or stale. The app displays whatever the API returns.
