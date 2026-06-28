from groq import Groq
import os

_client=Groq(api_key=os.environ.get("GROQ_API_KEY"))

def generate_email_body(user_name, fit_data, user_goal):
    prompt=f"""Write a short friendly daily fitness reminder email for {user_name}.

Their stats today:
- Steps: {fit_data.get('steps',0)} (goal: 10,000)
- Calories burned: {fit_data.get('calories_burned',0)} kcal
- Active minutes: {fit_data.get('active_minutes',0)}
- Heart rate avg: {fit_data.get('heart_rate_avg',0)} bpm
- Sleep: {fit_data.get('sleep_hours',0)} hours
- Water: {fit_data.get('water_glasses',0)} glasses
- Goal: {user_goal}

Write as a motivating fitness coach. 3-4 short paragraphs. Point out what they did well, what needs improvement, and give one specific action for tomorrow. No markdown, no bullet points, plain text only. Sign off as FitGuide AI."""
    resp=_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        max_tokens=400,
        messages=[{"role":"user","content":prompt}]
    )
    return resp.choices[0].message.content

def build_html_email(name, plain_body, fit_data):
    steps_pct=min(100,round(fit_data.get("steps",0)/10000*100))
    cal_pct=min(100,round(fit_data.get("calories_burned",0)/700*100))
    sleep_pct=min(100,round(fit_data.get("sleep_hours",0)/8*100))
    water_pct=min(100,round(fit_data.get("water_glasses",0)/8*100))
    body_html=plain_body.replace("\n\n","</p><p>").replace("\n","<br>")
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
body{{font-family:Inter,system-ui,sans-serif;background:#f0f4f8;margin:0;padding:20px}}
.wrap{{max-width:560px;margin:0 auto;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,.08)}}
.hdr{{background:#7c3aed;padding:26px 30px;text-align:center}}
.hdr h1{{color:#fff;margin:0;font-size:20px}}
.hdr p{{color:rgba(255,255,255,.8);margin:5px 0 0;font-size:12px}}
.body{{padding:26px 30px}}
.body p{{color:#374151;font-size:13.5px;line-height:1.7;margin:0 0 12px}}
.stats{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:18px 0}}
.stat{{background:#f8fafc;border-radius:9px;padding:11px 13px;border:1px solid #e2e8f0}}
.slbl{{font-size:10px;color:#64748b;font-weight:700;text-transform:uppercase;letter-spacing:.05em}}
.sval{{font-size:19px;font-weight:700;color:#7c3aed;margin:3px 0 5px}}
.bw{{background:#e2e8f0;border-radius:4px;height:4px}}
.bf{{border-radius:4px;height:4px}}
.ft{{background:#f8fafc;padding:14px 30px;text-align:center;font-size:10.5px;color:#94a3b8;border-top:1px solid #e2e8f0}}
</style></head><body>
<div class="wrap">
<div class="hdr"><h1>Your Daily FitGuide Report</h1><p>Good morning, {name}!</p></div>
<div class="body">
<div class="stats">
<div class="stat"><div class="slbl">Steps</div><div class="sval">{fit_data.get('steps',0):,}</div><div class="bw"><div class="bf" style="width:{steps_pct}%;background:#7c3aed"></div></div></div>
<div class="stat"><div class="slbl">Calories</div><div class="sval">{fit_data.get('calories_burned',0)}</div><div class="bw"><div class="bf" style="width:{cal_pct}%;background:#f59e0b"></div></div></div>
<div class="stat"><div class="slbl">Sleep</div><div class="sval">{fit_data.get('sleep_hours',0)}h</div><div class="bw"><div class="bf" style="width:{sleep_pct}%;background:#10b981"></div></div></div>
<div class="stat"><div class="slbl">Water</div><div class="sval">{fit_data.get('water_glasses',0)}/8</div><div class="bw"><div class="bf" style="width:{water_pct}%;background:#3b82f6"></div></div></div>
</div>
<p>{body_html}</p>
</div>
<div class="ft">FitGuide AI - Your personal fitness coach</div>
</div></body></html>"""
