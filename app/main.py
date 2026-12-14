import os, datetime as dt
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel
from . import db, actions

def auth(x_pin: str = Header("")):
    if x_pin != os.getenv("APP_PIN"):
        raise HTTPException(401, "Wrong PIN")

app = FastAPI(title="Personal Assistant")
guard = [Depends(auth)]

class Cmd(BaseModel):
    text: str

class Contact(BaseModel):
    name: str
    phone: str

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.post("/chat", dependencies=guard)
def chat(c: Cmd):
    try:
        return actions.handle(c.text)
    except Exception as e:
        print("error:", repr(e))
        return {"reply": "That failed. Check the VS Code terminal for the reason."}

@app.post("/contacts", dependencies=guard)
def contact(c: Contact):
    db.run("REPLACE INTO contacts(name,phone) VALUES(%s,%s)", (c.name, c.phone))
    return {"reply": f"Saved {c.name}."}

@app.get("/due", dependencies=guard)
def due():
    rows = db.run("SELECT * FROM reminders WHERE done=0 AND due_at<=%s", (dt.datetime.now(),))
    for r in rows:
        if r["daily"]:
            nxt = r["due_at"]
            while nxt <= dt.datetime.now():
                nxt += dt.timedelta(days=1)
            db.run("UPDATE reminders SET due_at=%s WHERE id=%s", (nxt, r["id"]))
        else:
            db.run("UPDATE reminders SET done=1 WHERE id=%s", (r["id"],))
    return [r["task"] for r in rows]
