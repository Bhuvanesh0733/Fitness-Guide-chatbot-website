from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from simple_agent import fitness_agent, get_random_review
from emailer import generate_email_body, build_html_email
from google_auth import get_auth_url, exchange_code, creds_from_token, refresh_if_needed, get_user_info, get_fit_data, send_gmail
from groq import Groq
import urllib.request
import xml.etree.ElementTree as ET
import datetime
import os

os.environ["OAUTHLIB_INSECURE_TRANSPORT"]="1"

app=Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), "templates"))
app.secret_key=os.environ.get("FLASK_SECRET", "fitguide-dev-secret-change-me-32chars!")
app.config["SESSION_COOKIE_SAMESITE"]="Lax"
app.config["PERMANENT_SESSION_LIFETIME"]=datetime.timedelta(days=1)
client=Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT="""You are FitGuide AI, a knowledgeable and friendly fitness coach with memory of the current conversation. You also have access to the user's real fitness data from Google Fit when provided.

Rules:
- Be concise but helpful (2-4 sentences for simple questions, more if a plan is requested)
- Greet back naturally if the user says hi, introduce yourself briefly, ask what they need
- Reference earlier parts of the conversation when relevant
- When fitness data is provided, reference the actual numbers in your advice
- Give actionable advice: specific exercises, sets, reps, food items, durations
- If unrelated to fitness/health, politely redirect
- Never use markdown like ** or ## in your response
- Speak like a knowledgeable friend, not a formal report"""

def build_messages(history, user_message, fit_context=None):
    msgs=[{"role":"system","content":SYSTEM_PROMPT}]
    if fit_context:
        msgs.append({"role":"system","content":f"User's real Google Fit data today: {fit_context}"})
    for turn in history:
        msgs.append({"role":turn["role"],"content":turn["content"]})
    msgs.append({"role":"user","content":user_message})
    return msgs

def ask_groq(history, message, fit_context=None):
    resp=client.chat.completions.create(
        model="llama-3.1-8b-instant",
        max_tokens=400,
        messages=build_messages(history, message, fit_context)
    )
    return resp.choices[0].message.content

def get_creds():
    if "token" not in session:
        return None
    creds=creds_from_token(session["token"])
    creds=refresh_if_needed(creds)
    session["token"]["token"]=creds.token
    return creds

def fit_context_string(fit_data, user_info):
    name=user_info.get("name","User")
    return (f"{name}'s Google Fit stats today: {fit_data.get('steps',0)} steps, "
            f"{fit_data.get('calories_burned',0)} kcal burned, "
            f"{fit_data.get('active_minutes',0)} active minutes, "
            f"heart rate avg {fit_data.get('heart_rate_avg',0)} bpm.")

RSS_FEEDS=[
    "https://feeds.feedburner.com/WebMD_Health",
    "https://rss.nytimes.com/services/xml/rss/nyt/Health.xml",
    "https://www.menshealth.com/rss/all.xml",
    "https://www.medicalnewstoday.com/rss/wellness.xml",
    "https://healthline.com/rss/health-news",
    "https://feeds.webmd.com/rss/podcast/webmd-health-news"
]
FALLBACK_BLOGS=[
    {"title":"5 Best Compound Exercises for Full-Body Strength","link":"https://www.menshealth.com","source":"Men's Health"},
    {"title":"How Much Protein Do You Actually Need?","link":"https://www.healthline.com/nutrition/how-much-protein-per-day","source":"Healthline"},
    {"title":"The Science Behind Muscle Recovery","link":"https://www.webmd.com/fitness-exercise/features/sore-muscles","source":"WebMD"},
    {"title":"HIIT vs Steady-State Cardio: Which Burns More Fat?","link":"https://www.medicalnewstoday.com/articles/hiit-vs-cardio","source":"Medical News Today"},
    {"title":"10-Minute Morning Stretches to Start Your Day","link":"https://www.healthline.com/health/fitness-exercise/morning-stretches","source":"Healthline"},
    {"title":"What to Eat Before and After a Workout","link":"https://www.medicalnewstoday.com/articles/322919","source":"Medical News Today"},
]

FITNESS_KEYWORDS=["workout","exercise","fitness","muscle","weight","diet","nutrition","protein","cardio","strength","health","fat","calories","training","gym","sleep","recovery","running","yoga","mental health"]

def fetch_blogs():
    articles=[]
    for feed_url in RSS_FEEDS:
        try:
            req=urllib.request.Request(feed_url, headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=7) as r:
                root=ET.fromstring(r.read())
            ns={"atom":"http://www.w3.org/2005/Atom"}
            items=root.findall(".//item") or root.findall(".//atom:entry",ns)
            source=feed_url.split("/")[2].replace("www.","").replace("feeds.feedburner.com/","").split(".")[0].title()
            for item in items:
                title=item.findtext("title") or item.findtext("atom:title",namespaces=ns) or ""
                link=item.findtext("link") or item.findtext("atom:link",namespaces=ns) or ""
                if not title or not link:
                    continue
                if not any(k in title.lower() for k in FITNESS_KEYWORDS):
                    continue
                if len(articles)<6:
                    articles.append({"title":title.strip(),"link":link.strip(),"source":source})
        except Exception:
            continue
    return articles if len(articles)>=3 else FALLBACK_BLOGS

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login")
def login():
    auth_url, _=get_auth_url()
    session.permanent=True
    return redirect(auth_url)

@app.route("/oauth2callback")
def oauth2callback():
    code=request.args.get("code")
    if not code:
        return redirect(url_for("home"))
    token_dict=exchange_code(code)
    creds=creds_from_token(token_dict)
    user_info=get_user_info(creds)
    session.permanent=True
    session["token"]=token_dict
    session["user"]={"name":user_info.get("name",""),"email":user_info.get("email",""),"picture":user_info.get("picture","")}
    return redirect(url_for("home"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/me")
def me():
    if "user" not in session:
        return jsonify({"logged_in":False})
    return jsonify({"logged_in":True,"user":session["user"]})

@app.route("/fitdata")
def fitdata():
    creds=get_creds()
    if not creds:
        return jsonify({"error":"not_connected"}), 401
    try:
        data=get_fit_data(creds)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error":str(e)}), 500

@app.route("/ask", methods=["POST"])
def ask():
    data=request.json
    user_message=data.get("message","").strip()
    history=data.get("history",[])
    if not user_message:
        return jsonify({"error":"No message provided"}), 400
    fit_context=None
    creds=get_creds()
    if creds:
        try:
            fd=get_fit_data(creds)
            fit_context=fit_context_string(fd, session.get("user",{}))
        except Exception:
            pass
    rule_answer, category=fitness_agent(user_message)
    review=get_random_review(category)
    llm_answer=ask_groq(history, user_message, fit_context)
    return jsonify({"response":llm_answer,"rule_tip":rule_answer if category else None,"review":review,"category":category})

@app.route("/quick", methods=["POST"])
def quick():
    data=request.json
    user_message=data.get("message","").strip()
    history=data.get("history",[])
    if not user_message:
        return jsonify({"error":"No message provided"}), 400
    fit_context=None
    creds=get_creds()
    if creds:
        try:
            fd=get_fit_data(creds)
            fit_context=fit_context_string(fd, session.get("user",{}))
        except Exception:
            pass
    answer, category=fitness_agent(user_message)
    review=get_random_review(category)
    if category is None:
        answer=ask_groq(history, user_message, fit_context)
    return jsonify({"response":answer,"review":review,"category":category})

@app.route("/blogs")
def blogs():
    return jsonify(fetch_blogs())

@app.route("/send-reminder", methods=["POST"])
def send_reminder():
    creds=get_creds()
    if not creds:
        return jsonify({"success":False,"message":"Not connected to Google. Please sign in first."}), 401
    user=session.get("user",{})
    goal=request.json.get("goal","improve overall fitness")
    try:
        fd=get_fit_data(creds)
        plain=generate_email_body(user.get("name","there"), fd, goal)
        html=build_html_email(user.get("name","there"), plain, fd)
        send_gmail(creds, user.get("email",""), "Your Daily FitGuide Report", html, plain)
        return jsonify({"success":True,"message":f"Report sent to {user.get('email','')}!"})
    except Exception as e:
        return jsonify({"success":False,"message":str(e)}), 500

if __name__=="__main__":
    app.run(debug=True)
