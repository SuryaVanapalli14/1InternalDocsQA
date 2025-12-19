import os
from dotenv import load_dotenv
from slack_bolt import App
from rag.qa import answer_question

load_dotenv()
# Create a Slack App (Bolt) at api.slack.com/apps, enable Slash Commands + Bot Token Scopes:
# commands, chat:write, app_mentions:read
# Create a slash command /askdocs pointing to your server endpoint (Bolt Socket Mode is easier for local dev).

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")  # for Socket Mode
INDEX_DIR = os.getenv("INDEX_DIR", ".index")

app = App(token=SLACK_BOT_TOKEN)

@app.event("app_mention")
def handle_mentions(body, say):
    text = body.get("event", {}).get("text", "")
    q = text.split(">",1)[-1].strip() if ">" in text else text
    if not q:
        say("Ask me something like `@DocsBot what's our refund policy?`")
        return
    try:
        out = answer_question(q, index_dir=INDEX_DIR, top_k=4)
        say(out["answer"])  # keep it simple; citations are in the text
    except Exception as e:
        say(f"Error: {e}")

# For slash command /askdocs
@app.command("/askdocs")
def askdocs(ack, respond, command):
    ack()
    q = command.get("text", "").strip()
    if not q:
        respond("Usage: /askdocs <your question>")
        return
    try:
        out = answer_question(q, index_dir=INDEX_DIR, top_k=4)
        respond(out["answer"])  # ephemeral by default
    except Exception as e:
        respond(f"Error: {e}")

if __name__ == "__main__":
    # Run with Socket Mode for local dev:
    # export SLACK_APP_TOKEN=xapp-... ; export SLACK_BOT_TOKEN=xoxb-...
    # python slack_bot/slack_app.py
    from slack_bolt.adapter.socket_mode import SocketModeHandler
    if not (SLACK_APP_TOKEN and SLACK_BOT_TOKEN):
        raise RuntimeError("Set SLACK_APP_TOKEN and SLACK_BOT_TOKEN env vars.")
    SocketModeHandler(app, SLACK_APP_TOKEN).start()