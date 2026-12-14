import os, re, requests
from urllib.parse import quote_plus as q
from . import db, llm, parse, rag, ml

def link(reply, url, label):
    return {"reply": reply, "url": url, "label": label}

def youtube(query):
    key = os.getenv("YOUTUBE_API_KEY")
    if key and query:
        items = requests.get("https://www.googleapis.com/youtube/v3/search", timeout=10,
            params={"part": "id", "type": "video", "maxResults": 1, "q": query, "key": key}).json().get("items")
        if items:
            return "https://www.youtube.com/watch?v=" + items[0]["id"]["videoId"]
    return "https://www.youtube.com/results?search_query=" + q(query) if query else "https://www.youtube.com"

def handle(text):
    intent, conf = ml.predict(text)
    if conf < 0.2:
        return {"reply": "I'm not sure what you mean. Try: remind me to check mail at 6 pm"}
    if intent == "check_mail":
        return link("Opening your inbox.", "https://mail.google.com", "Open Gmail")
    if intent == "remember":
        db.run("INSERT INTO memory(content) VALUES(%s)", (text,))
        return {"reply": "Saved."}
    if intent == "ask":
        return {"reply": rag.answer(text)}
    s = llm.extract(text, intent) if llm.enabled() else parse.extract(text, intent)
    if intent == "remind":
        if not s.get("due_at"):
            return {"reply": "When? Say it again with 'at 6 pm' or 'in 10 minutes'."}
        db.run("INSERT INTO reminders(task,due_at,daily) VALUES(%s,%s,%s)",
               (s.get("task") or text, s["due_at"], bool(s.get("daily"))))
        return {"reply": f"Reminder set: {s.get('task')} at {str(s['due_at'])[:16]}"}
    if intent == "send_message":
        name, msg = s.get("contact"), s.get("message")
        if not name or not msg:
            return {"reply": "Say: send a message to Ravi saying I will be late"}
        rows = db.run("SELECT phone FROM contacts WHERE LOWER(name)=LOWER(%s)", (name,))
        if not rows:
            return {"reply": f"{name} is not in your contacts. Add the number below."}
        if not llm.enabled() and not msg.isascii():
            return {"reply": "Translation is off. Add an API key, or type the message in English."}
        note = "" if llm.enabled() else " (translation off: check it is in English)"
        phone = re.sub(r"\D", "", rows[0]["phone"])
        return link(f"To {name}: {msg}{note}", f"https://wa.me/{phone}?text={q(msg)}", "Review and send")
    if intent == "directions":
        a, b = s.get("origin"), s.get("destination")
        if not b:
            return {"reply": "Say: directions from Ameerpet to the airport"}
        origin = f"&origin={q(a)}" if a else ""
        return link(f"Route to {b}. Maps shows distance and time.",
                    f"https://www.google.com/maps/dir/?api=1{origin}&destination={q(b)}", "Open Maps")
    query = s.get("query") or ""
    if intent == "play_music":
        query = query or "music"
        if s.get("app") == "spotify":
            return link(f"Finding {query} on Spotify.", "https://open.spotify.com/search/" + q(query).replace("+", "%20"), "Open Spotify")
        return link(f"Finding {query}.", "https://music.youtube.com/search?q=" + q(query), "Open YouTube Music")
    return link("Opening YouTube.", youtube(query), "Open YouTube")
