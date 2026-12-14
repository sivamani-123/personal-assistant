"""LLM: slot extraction, English translation, and RAG answers. Optional."""
import os, json, datetime, anthropic
from dotenv import load_dotenv
load_dotenv()

def enabled():
    return bool(os.getenv("ANTHROPIC_API_KEY"))

def ask(system, user):
    r = anthropic.Anthropic().messages.create(model=os.getenv("LLM_MODEL", "claude-haiku-5-5"),
        max_tokens=1000, system=system, messages=[{"role": "user", "content": user}])
    return "".join(b.text for b in r.content if b.type == "text").strip()

def extract(text, intent):
    system = f"""Extract details from a phone assistant command. Now: {datetime.datetime.now():%Y-%m-%d %H:%M}.
Intent: {intent}. Reply with only a JSON object using the relevant keys:
task, due_at (YYYY-MM-DD HH:MM), daily (bool), contact, message (always translated to natural English),
origin, destination, query, app (spotify or youtube_music)."""
    raw = ask(system, text)
    return json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
