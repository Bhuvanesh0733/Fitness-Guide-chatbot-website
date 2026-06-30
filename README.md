# FitGuide AI

A fitness chatbot web app built with Flask, a rule-based keyword agent, Groq's free LLM API (Llama 3.1), Google Fit integration, and Gmail reminders written by the AI itself. Ask it about workouts, nutrition, recovery, or just say "hi" and it figures out what you need.

**Live demo:** [fitness-guide-chatbot-website.onrender.com](https://fitness-guide-chatbot-website.onrender.com)

The Google Sign-In, Fit data, and Gmail reminder features are currently in Google's testing phase, so they only work for approved test accounts while verification is pending. Everything else, the AI chat, the macro calculator, the blog feed, works for anyone. Happy to add you as a test user if you want to try the full flow, just reach out.

---

## What it actually does

There are two response modes running under the hood. When you ask something like "best leg exercises," the keyword agent catches it instantly and fires back a rule-based answer, no API call needed. When you type something vaguer, say "I've been feeling sluggish lately," the keyword router misses it and hands it off to Llama 3.1 via Groq, which handles the nuance. That split keeps things fast for common questions and smart for everything else.

Once you sign in with Google, the AI also reads your real fitness data from Google Fit and works it into its answers. Ask "how did I do today?" and it'll reference your actual step count, calories burned, and active minutes rather than giving generic advice. The same data powers the daily email report, which the AI writes from scratch based on your numbers and sends straight to your Gmail.

The frontend has a three-column layout: a left sidebar with your live Fit stats, session tracking, and quick-topic chips; the main chat in the middle; and a right sidebar with the Gmail reminder trigger, live fitness blog articles, and a daily coaching tip.

---

## Project structure

```
├── main.py               # Flask app, routing, Groq calls, OAuth session handling
├── simple_agent.py       # Keyword-based rule router + food calorie suggester
├── google_auth.py        # Google OAuth2 flow, Fit API, Gmail API
├── emailer.py            # AI-written email body + HTML email builder
├── vector.py             # ChromaDB vector store setup (optional RAG)
├── fitness_reviews.csv   # User fitness reviews with ratings
├── requirements.txt
└── templates/
    └── index.html        # Full frontend, dark mode, Google sign-in, live Fit tiles
```

---

## Setup

**Prerequisites:** Python 3.10+, a free Groq account at [console.groq.com](https://console.groq.com), a Google Cloud project with Fitness API, Gmail API, and People API enabled.

**1. Clone the repo and create a virtual environment:**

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

**2. Install dependencies:**

```bash
pip install -r requirements.txt
```

**3. Set up Google OAuth:**

- Go to [console.cloud.google.com](https://console.cloud.google.com)
- Create a project, enable Fitness API, Gmail API, and People API
- OAuth consent screen: External, add yourself as a test user
- Credentials: create an OAuth 2.0 Client ID (Web application)
- Authorized redirect URI: `http://localhost:5000/oauth2callback`
- Download the JSON, rename it `client_secrets.json`, place it in the project root
- Never commit this file. It is already in `.gitignore`.

**4. Set your Groq API key:**

Windows PowerShell:
```powershell
$env:GROQ_API_KEY="gsk_your-key-here"
```

Mac/Linux:
```bash
export GROQ_API_KEY="gsk_your-key-here"
```

**5. Run:**

```bash
python main.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Features

**AI chat with session memory** — the bot remembers what you said earlier in the conversation and references it. Ask a follow-up question without repeating context and it keeps up.

**Google Fit integration** — sign in once with Google and your real steps, calories burned, heart rate, and active minutes load into the sidebar automatically and refresh every two minutes.

**Gmail reminders** — click "Send My Daily Report" and the AI writes a personalised coaching email based on your actual Fit data and sends it to your Gmail. No password needed, everything goes through Google's own OAuth.

**BMI and macro calculator** — input your age, height, weight, goal, and activity level. Get your BMI category, daily calorie target, and a protein, carb, and fat split calculated from the Mifflin-St Jeor formula.

**Live fitness blog feed** — pulls recent articles from fitness RSS feeds on page load. Falls back to curated static links if the feeds are unavailable.

**Dark mode** — toggle in the chat header, persists for the session.

---

## Response modes

| Mode | How it works |
|------|-------------|
| Quick Mode | Keyword router handles known topics instantly. Falls back to Groq if no keyword matches. |
| AI Mode | Every message goes through Groq for a fuller, more conversational answer. |

---

## Why Groq

Groq runs Llama 3.1 for free, no credit card, 14,400 requests per day on the free tier. Response times are genuinely fast, often under a second. The original version used Ollama with a locally running model, which works fine if you have the hardware, but requires pulling multi-gigabyte model files and keeping a background process running. Groq sidesteps all of that.

---

## Known limits

The keyword agent is simple pattern matching, so phrasing matters more than it should. "How do I fix my squat form" catches the leg category fine, but "my knees cave inward" won't match anything and goes straight to Groq. That's acceptable behavior, not really a bug, though a smarter intent classifier would be a reasonable next step.

Google Fit data depends on what the user actually has synced. If they don't use Google Fit or a connected device, the tiles show zeros. The AI still works fine without it, it just won't have real numbers to reference.

The free Groq tier has rate limits. For a personal project or demo this is nowhere near a problem, but running it for many concurrent users simultaneously could hit them.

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
gunicorn
```
