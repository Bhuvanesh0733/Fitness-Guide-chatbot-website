from flask import Flask, request, jsonify, render_template
from simple_agent import fitness_agent, get_random_review
from groq import Groq
import urllib.request
import xml.etree.ElementTree as ET
import os

app=Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), "templates"))
client=Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT="""You are FitGuide AI, a knowledgeable and friendly fitness coach with memory of the current conversation. Answer fitness, nutrition, workout, and health questions clearly and practically.

Rules:
- Be concise but helpful (2-4 sentences for simple questions, more if a plan is requested)
- Greet back naturally if the user says hi, introduce yourself briefly, ask what they need
- Reference earlier parts of the conversation when relevant (e.g. "since you mentioned leg day earlier...")
- Give actionable advice: specific exercises, sets, reps, food items, durations
- If unrelated to fitness/health, politely redirect
- Never use markdown like ** or ## in your response
- Speak like a knowledgeable friend, not a formal report"""

def build_messages(history, user_message):
    msgs=[{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in history:
        msgs.append({"role": turn["role"], "content": turn["content"]})
    msgs.append({"role": "user", "content": user_message})
    return msgs

def ask_groq(history, message):
    resp=client.chat.completions.create(
        model="llama-3.1-8b-instant",
        max_tokens=400,
        messages=build_messages(history, message)
    )
    return resp.choices[0].message.content

RSS_FEEDS=[
    "https://feeds.feedburner.com/bodybuilding-com/fitness",
    "https://www.menshealth.com/rss/all.xml/",
    "https://www.health.com/syndication/rss/fitness",
    "https://feeds.feedburner.com/muscleandfitnessmagazine"
]

FALLBACK_BLOGS=[
    {"title": "5 Best Compound Exercises for Full-Body Strength", "link": "https://www.menshealth.com", "source": "Men's Health"},
    {"title": "How Much Protein Do You Actually Need?", "link": "https://www.healthline.com/nutrition/how-much-protein-per-day", "source": "Healthline"},
    {"title": "The Science Behind Muscle Recovery", "link": "https://www.webmd.com/fitness-exercise/features/sore-muscles", "source": "WebMD"},
    {"title": "HIIT vs Steady-State Cardio: Which Burns More Fat?", "link": "https://www.medicalnewstoday.com/articles/hiit-vs-cardio", "source": "Medical News Today"},
    {"title": "10-Minute Morning Stretches to Start Your Day", "link": "https://www.healthline.com/health/fitness-exercise/morning-stretches", "source": "Healthline"},
    {"title": "What to Eat Before and After a Workout", "link": "https://www.medicalnewstoday.com/articles/322919", "source": "Medical News Today"},
]

def fetch_blogs():
    articles=[]
    for feed_url in RSS_FEEDS:
        try:
            req=urllib.request.Request(feed_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=4) as r:
                root=ET.fromstring(r.read())
            ns={"atom": "http://www.w3.org/2005/Atom"}
            items=root.findall(".//item") or root.findall(".//atom:entry", ns)
            source=feed_url.split("/")[2].replace("www.","").replace("feeds.feedburner.com/","").split(".")[0].title()
            for item in items[:2]:
                title=item.findtext("title") or item.findtext("atom:title", namespaces=ns) or ""
                link=item.findtext("link") or item.findtext("atom:link", namespaces=ns) or ""
                if title and link and len(articles)<6:
                    articles.append({"title": title.strip(), "link": link.strip(), "source": source})
        except Exception:
            continue
    return articles if len(articles)>=3 else FALLBACK_BLOGS

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data=request.json
    user_message=data.get("message", "").strip()
    history=data.get("history", [])
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    rule_answer, category=fitness_agent(user_message)
    review=get_random_review(category)
    llm_answer=ask_groq(history, user_message)
    rule_tip=rule_answer if category else None
    return jsonify({"response": llm_answer, "rule_tip": rule_tip, "review": review, "category": category})

@app.route("/quick", methods=["POST"])
def quick():
    data=request.json
    user_message=data.get("message", "").strip()
    history=data.get("history", [])
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    answer, category=fitness_agent(user_message)
    review=get_random_review(category)
    if category is None:
        answer=ask_groq(history, user_message)
    return jsonify({"response": answer, "review": review, "category": category})

@app.route("/blogs")
def blogs():
    return jsonify(fetch_blogs())

if __name__=="__main__":
    app.run(debug=True)
