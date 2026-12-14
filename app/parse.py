"""Offline fallback used when there is no LLM key."""
import re, datetime as dt
from . import db

def when(text):
    now = dt.datetime.now()
    m = re.search(r"in (\d+) ?(min|hour)", text)
    if m:
        n = int(m[1])
        return now + dt.timedelta(**({"minutes": n} if m[2] == "min" else {"hours": n}))
    m = re.search(r"at (\d{1,2})(?::(\d\d))? ?(am|pm)?", text)
    if not m:
        return None
    h, mi = int(m[1]), int(m[2] or 0)
    if m[3]:
        h = h % 12 + (12 if m[3] == "pm" else 0)
    if h > 23 or mi > 59:
        return None
    t = now.replace(hour=h, minute=mi, second=0, microsecond=0)
    return t if t > now else t + dt.timedelta(days=1)

def message_parts(text):
    t = re.sub(r"\bNAME\b ?", "", text)          # ignore a left-over placeholder
    # 1) look for a saved contact anywhere in the sentence (longest name first)
    for name in sorted((r["name"] for r in db.run("SELECT name FROM contacts")), key=len, reverse=True):
        m = re.search(rf"\b{re.escape(name)}\b[ ,]+(?:saying |that )?(.+)", t, re.I)
        if m:
            return {"contact": name, "message": m[1]}
    # 2) unsaved name: drop the command words, then split name and message
    rest = re.sub(r"^(?:please )?(?:send|drop|whatsapp|message|text|tell)(?: (?:a|an|whatsapp|message|text|to)\b)* +", "", t, flags=re.I)
    m = re.match(r"(.+?) +(?:saying|that) +(.+)", rest, re.I) or re.match(r"(\w+) +(.+)", rest)
    return {"contact": m[1], "message": m[2]} if m else {}

def extract(text, intent):
    t = text.strip()
    low = t.lower()
    if intent == "remind":
        task = re.sub(r"\b(remind me|daily|to|in \d+ ?(min\w*|hours?)|at \d{1,2}(:\d\d)? ?(am|pm)?)\b", " ", low)
        return {"task": " ".join(task.split()) or t, "due_at": when(low), "daily": "daily" in low}
    if intent == "send_message":
        return message_parts(t)
    if intent == "directions":
        m = re.search(r"from (.+?) to (.+)", t, re.I)
        return {"origin": m[1], "destination": m[2]} if m else {}
    q = re.sub(r"\b(play|open|search|on|in|spotify|youtube music|youtube|listen to)\b", " ", low)
    return {"query": " ".join(q.split()), "app": "spotify" if "spotify" in low else "youtube_music"}