from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import json

SCOPES=[
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/fitness.activity.read",
    "https://www.googleapis.com/auth/fitness.sleep.read",
    "https://www.googleapis.com/auth/fitness.heart_rate.read",
    "https://www.googleapis.com/auth/gmail.send"
]
CLIENT_SECRETS_FILE=os.path.join(os.path.dirname(os.path.abspath(__file__)), "client_secrets.json")
REDIRECT_URI="http://localhost:5000/oauth2callback"

def make_flow(state=None, code_verifier=None):
    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        state=state,
        redirect_uri=REDIRECT_URI,
        autogenerate_code_verifier=True
    )

    if code_verifier:
        flow.code_verifier = code_verifier

    return flow

def creds_from_token(token_dict):
    return Credentials(
        token=token_dict.get("token"),
        refresh_token=token_dict.get("refresh_token"),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=token_dict.get("client_id"),
        client_secret=token_dict.get("client_secret"),
        scopes=SCOPES
    )

def refresh_if_needed(creds):
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return creds

def get_user_info(creds):
    svc=build("oauth2","v2",credentials=creds)
    return svc.userinfo().get().execute()

def get_fit_data(creds):
    import time as _time
    svc=build("fitness","v1",credentials=creds)
    now_ms=int(_time.time()*1000)
    start_ms=now_ms - 86400000
    body={
        "aggregateBy":[
            {"dataTypeName":"com.google.step_count.delta"},
            {"dataTypeName":"com.google.calories.expended"},
            {"dataTypeName":"com.google.active_minutes"},
            {"dataTypeName":"com.google.heart_rate.bpm"}
        ],
        "bucketByTime":{"durationMillis":86400000},
        "startTimeMillis":start_ms,
        "endTimeMillis":now_ms
    }
    result=svc.users().dataset().aggregate(userId="me",body=body).execute()
    out={"steps":0,"calories_burned":0,"active_minutes":0,"heart_rate_avg":0}
    for bucket in result.get("bucket",[]):
        for ds in bucket.get("dataset",[]):
            for pt in ds.get("point",[]):
                dtype=pt.get("dataTypeName","")
                vals=pt.get("value",[])
                if not vals:
                    continue
                v=vals[0].get("intVal") or int(vals[0].get("fpVal",0))
                if "step_count" in dtype:
                    out["steps"]+=v
                elif "calories" in dtype:
                    out["calories_burned"]+=int(v)
                elif "active_minutes" in dtype:
                    out["active_minutes"]+=v
                elif "heart_rate" in dtype:
                    out["heart_rate_avg"]=int(vals[0].get("fpVal",0))
    return out

def send_gmail(creds, to_email, subject, html_body, plain_body):
    import base64
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    svc=build("gmail","v1",credentials=creds)
    msg=MIMEMultipart("alternative")
    msg["Subject"]=subject
    msg["From"]="me"
    msg["To"]=to_email
    msg.attach(MIMEText(plain_body,"plain"))
    msg.attach(MIMEText(html_body,"html"))
    raw=base64.urlsafe_b64encode(msg.as_bytes()).decode()
    svc.users().messages().send(userId="me",body={"raw":raw}).execute()
