import json
import os
import uuid
from datetime import datetime

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

from sql_agent import generate_sql
from db_tool import execute_query, get_schema
from assistant_agent import generate_assistant_reply

import sys
project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_dir not in sys.path:
    sys.path.append(project_dir)
from auth_tool import get_all_staff, get_auth_url, get_token_from_callback

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, 'static')
HISTORY_FILE = os.path.join(BASE_DIR, 'chat_history.json')
PORT = int(os.getenv('FLASK_PORT', 5001))

app = Flask(__name__, static_folder=STATIC_DIR)
CORS(app)


# ── History helpers ──────────────────────────────────────────────────────────

def load_history() -> dict:
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"sessions": {}}


def save_history(history: dict):
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory(STATIC_DIR, 'index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json(force=True)
    message = (data.get('message') or '').strip()
    session_id = data.get('session_id') or str(uuid.uuid4())

    if not message:
        return jsonify({"error": "Empty message"}), 400

    # Step 1 — Generate SQL
    agent_result = generate_sql(message)

    if agent_result.get('error'):
        return jsonify({
            "session_id": session_id,
            "sql": None,
            "sql_type": None,
            "error": agent_result['error'],
            "columns": [], "rows": [], "row_count": 0, "rows_affected": 0
        })

    sql = agent_result['sql']
    sql_type = agent_result['sql_type']

    # Step 2 — Execute SQL
    exec_result = execute_query(sql)

    # Step 3 — Persist to history
    history = load_history()
    if session_id not in history["sessions"]:
        history["sessions"][session_id] = {
            "title": message[:60],
            "mode": "sql",
            "created_at": datetime.now().isoformat(),
            "messages": []
        }

    history["sessions"][session_id]["messages"].append({
        "role": "user",
        "content": message,
        "timestamp": datetime.now().isoformat()
    })
    history["sessions"][session_id]["messages"].append({
        "role": "assistant",
        "mode": "sql",
        "sql": sql,
        "sql_type": sql_type,
        "columns": exec_result.get("columns", []),
        "rows": exec_result.get("rows", [])[:50],
        "row_count": exec_result.get("row_count", 0),
        "rows_affected": exec_result.get("rows_affected", 0),
        "error": exec_result.get("error"),
        "timestamp": datetime.now().isoformat()
    })
    save_history(history)

    return jsonify({
        "session_id": session_id,
        "sql": sql,
        "sql_type": sql_type,
        "columns": exec_result.get("columns", []),
        "rows": exec_result.get("rows", []),
        "row_count": exec_result.get("row_count", 0),
        "rows_affected": exec_result.get("rows_affected", 0),
        "error": exec_result.get("error")
    })


@app.route('/api/assistant', methods=['POST'])
def assistant():
    data = request.get_json(force=True)
    message = (data.get('message') or '').strip()
    session_id = data.get('session_id') or str(uuid.uuid4())
    staff_id = data.get('staff_id')

    if not message:
        return jsonify({"error": "Empty message"}), 400

    # Step 1 — Generate Reply
    agent_result = generate_assistant_reply(message, staff_id=staff_id)
    reply = agent_result.get('reply')
    error = agent_result.get('error')

    # Step 2 — Persist to history
    history = load_history()
    if session_id not in history["sessions"]:
        history["sessions"][session_id] = {
            "title": message[:60],
            "mode": "assistant",
            "created_at": datetime.now().isoformat(),
            "messages": []
        }

    history["sessions"][session_id]["messages"].append({
        "role": "user",
        "content": message,
        "timestamp": datetime.now().isoformat()
    })
    history["sessions"][session_id]["messages"].append({
        "role": "assistant",
        "mode": "assistant",
        "reply": reply,
        "error": error,
        "timestamp": datetime.now().isoformat()
    })
    save_history(history)

    return jsonify({
        "session_id": session_id,
        "mode": "assistant",
        "reply": reply,
        "error": error
    })


@app.route('/api/schema', methods=['GET'])
def schema():
    return jsonify(get_schema())


@app.route('/api/history', methods=['GET'])
def history_list():
    h = load_history()
    sessions = {
        sid: {
            "title": s["title"],
            "mode": s.get("mode", "sql"),
            "created_at": s["created_at"],
            "message_count": len(s["messages"])
        }
        for sid, s in h["sessions"].items()
    }
    # Sort newest first
    sorted_sessions = dict(sorted(sessions.items(), key=lambda x: x[1]["created_at"], reverse=True))
    return jsonify({"sessions": sorted_sessions})


@app.route('/api/history/<session_id>', methods=['GET'])
def history_session(session_id):
    h = load_history()
    session = h["sessions"].get(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    return jsonify(session)


@app.route('/api/history/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    h = load_history()
    if session_id in h["sessions"]:
        del h["sessions"][session_id]
        save_history(h)
    return jsonify({"success": True})


@app.route('/api/auth/login/<int:staff_id>')
def auth_login(staff_id):
    url = get_auth_url(staff_id, redirect_uri=f"http://localhost:{PORT}/api/auth/callback")
    return jsonify({"auth_url": url})

@app.route('/api/auth/callback')
def auth_callback():
    url = request.url
    # Reconstruct exact original URL format for oauthlib (avoids http/https mismatch locally)
    if 'http://' in url:
        url = url.replace('http://127.0.0.1', 'http://localhost')
        
    creds, staff_id = get_token_from_callback(url, redirect_uri=f"http://localhost:{PORT}/api/auth/callback", state=request.args.get('state'))
    if creds:
        return "<script>window.opener.postMessage('auth_success', '*'); window.close();</script>"
    return "Auth failed.", 400

@app.route('/api/staff')
def auth_staff():
    return jsonify({"staff": get_all_staff()})


if __name__ == '__main__':
    print(f"\n🚀 NexusMind Dual-Mode Chatbot running at http://localhost:{PORT}")
    print("   Open this URL in your browser to start chatting!\n")
    app.run(debug=True, port=PORT, use_reloader=False)
