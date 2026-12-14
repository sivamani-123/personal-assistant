# Personal Assistant (Python + ML + MySQL 8 + RAG + LLM)

## Setup (Windows, VS Code)
1. Install Python 3.10+, MySQL 8, and the VS Code Python extension. Open this folder in VS Code.
2. Terminal:
       python -m venv .venv
       .venv\Scripts\activate
       pip install -r requirements.txt
       copy .env.example .env
3. Edit `.env`: MySQL password and a new APP_PIN. Optional: ANTHROPIC_API_KEY (translation, smarter parsing, answers), YOUTUBE_API_KEY (opens the top video).
4. Run `schema.sql` in MySQL Workbench.
5. Train and see accuracy: `python -m app.ml`
6. Press F5 ("Run Assistant").
7. Phone on the same Wi-Fi: open `http://<PC IP from ipconfig>:8000`. Allow Python in Windows Firewall (private network). Use "Add to Home screen".

## Try
- remind me daily at 9 am to check mail
- send a message to Ravi saying I will be late
- show map from Ameerpet to Warangal
- play arijit singh on spotify
- search python tutorial on youtube
- remember that my passport is in the blue bag  /  where is my passport

## How it works
command -> ML intent model -> details (LLM, or regex offline) -> MySQL / app link. Questions use RAG over your notes.

## Limits of this version
- WhatsApp: the message is prepared; you tap send.
- Music/YouTube: you tap the button; playback may need one more tap.
- Reminders ring only while the page is open. Background alarms need a native Android app (next step).
- Mail: opens the inbox; it does not read mail.
- Use only on your home Wi-Fi (plain HTTP). With an API key, commands and retrieved notes are sent to the LLM provider.
- The training set is small (64 examples). Add your own phrases to data/intents.csv, delete data/intent_model.joblib and retrain.
