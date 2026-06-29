# FitGuide AI

A fitness chatbot web app built with Flask, a rule-based keyword agent, and Groq's free LLM API (Llama 3.1). Ask it about workouts, nutrition, recovery, or just type "hi" and it'll figure out what you need.

---

## What it actually does

There are two response modes running under the hood. When you ask something like "best leg exercises," the keyword agent catches it instantly and fires back a rule-based answer, no API call needed. When you type something vaguer, say "I've been feeling sluggish lately," the keyword router misses it and hands it off to Llama 3.1 via Groq, which handles the nuance. That split keeps things fast for common questions and smart for everything else.

The frontend has a sidebar that tracks your session stats, quick-topic chips so you don't have to think too hard about what to ask, a dark mode toggle, and structured response cards that show the AI answer, a quick tip, and a real user review pulled from the CSV, each rendered separately.

---

## Project structure

```
fitness-advanced/
├── main.py               # Flask app, Groq API calls, routing logic
├── simple_agent.py       # Keyword-based rule router + food suggester
├── vector.py             # ChromaDB vector store setup (optional RAG)
├── fitness_reviews.csv   # 50 user fitness reviews with ratings
├── requirements.txt
└── templates/
    └── index.html        # Full frontend, dark mode, sidebar stats
```

---

## Setup

**Prerequisites:** Python 3.10+, a free Groq account at [console.groq.com](https://console.groq.com)

**1. Clone or extract the project folder, then create a virtual environment:**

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

**3. Set your Groq API key:**

Windows PowerShell:
```powershell
$env:GROQ_API_KEY="gsk_your-key-here"
```

Mac/Linux:
```bash
export GROQ_API_KEY="gsk_your-key-here"
```

Or drop a `.env` file in the project root:
```
GROQ_API_KEY=gsk_your-key-here
```

Then install `python-dotenv` and add `from dotenv import load_dotenv` + `load_dotenv()` at the top of `main.py`.

**4. Run:**

```bash
python main.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Why Groq

Groq runs Llama 3.1 for free, no credit card, 14,400 requests per day on the free tier. Response times are genuinely fast, often under a second. The original version of this project used Ollama with a locally running model, which works fine if you have the hardware, but requires pulling multi-gigabyte model files and keeping a background process alive. Groq sidesteps all of that.

---

## Response modes

| Mode | How it works |
|------|-------------|
| Quick Mode | Keyword router handles known topics instantly. Falls back to Groq if no match. |
| AI Mode | Every message goes through Groq for a fuller, more conversational answer. |

Toggle between them using the button in the chat header.

---

## Customising the reviews

`fitness_reviews.csv` has three columns: `review_id`, `review`, `rating`. Add your own rows and the agent will start pulling from them immediately. The vector store in `vector.py` uses ChromaDB to embed these reviews for semantic retrieval, though the Groq-only setup works without it.

---

## Known limits

The keyword agent is simple pattern matching, so phrasing matters more than it should. "How do I fix my squat form" catches the leg category fine, but "my knees cave inward" won't match anything and goes straight to Groq. That's acceptable behavior, not really a bug, though a smarter intent classifier would be a reasonable next step.

The free Groq tier has rate limits. For a personal project or demo this is nowhere near a problem, but if you're running this for a group of people simultaneously, you might hit them.

---

## Requirements

```
flask
groq
pandas
```
