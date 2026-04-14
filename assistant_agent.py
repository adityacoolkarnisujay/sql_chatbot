import requests
import os
import sqlite3
import re
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434/api/generate')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2')
DB_PATH = os.getenv('DB_PATH', 'enterprise.db')
base_dir = os.path.dirname(os.path.abspath(__file__))
full_db_path = os.path.join(base_dir, DB_PATH)

import sys
project_dir = os.path.dirname(base_dir)
if project_dir not in sys.path:
    sys.path.append(project_dir)

from google_calendar_tool import get_email_by_role, get_upcoming_events, create_meeting
from gmail_tool import process_unread_emails_and_draft_replies

def get_company_stats():
    """Retrieve quick stats from the DB to inject into the assistant's context."""
    stats = {"employees": 0, "departments": 0, "pending_orders": 0, "total_products": 0}
    try:
        conn = sqlite3.connect(full_db_path)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM employees")
        stats["employees"] = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM departments")
        stats["departments"] = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM orders WHERE status = 'PENDING'")
        stats["pending_orders"] = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM products")
        stats["total_products"] = c.fetchone()[0]
        conn.close()
    except Exception as e:
        pass
    return stats

def check_calendar_context(user_question: str, staff_id: int) -> str:
    """If the user asks about meetings, fetch calendar logic."""
    q = user_question.lower()
    if any(kw in q for kw in ["meeting", "schedule", "calendar", "availability", "time", "free", "busy"]):
        if not staff_id:
            return "\nSYSTEM NOTE: You cannot access calendar data. Politely tell the user to select their identity from the 'Select Identity' dropdown in the top-left sidebar and click '+ Connect Google' to authenticate.\n"
            
        roles = ["ceo", "cto", "cfo", "hod", "manager", "director"]
        for r in roles:
            if r in q:
                email = get_email_by_role(r.upper())
                if email:
                    try:
                        events = get_upcoming_events(staff_id, email)
                        return f"\nCALENDAR FOR {r.upper()} ({email}):\n{events}\n"
                    except Exception:
                        pass
        
        # Default to primary user if no specific role matched
        try:
            events = get_upcoming_events(staff_id)
            return f"\nYOUR RECENT/UPCOMING CALENDAR:\n{events}\n"
        except Exception:
            pass
    return ""

def process_schedule_intent(reply: str, staff_id: int):
    """Scan the reply for a <SCHEDULE> tag indicating LLM wants to book a meeting."""
    match = re.search(r"<SCHEDULE\s+email=['\"]([^'\"]+)['\"]\s+start=['\"]([^'\"]+)['\"]\s+end=['\"]([^'\"]+)['\"]\s+summary=['\"]([^'\"]+)['\"]\s*/?>", reply)
    if match and staff_id:
        email = match.group(1)
        start = match.group(2)
        end = match.group(3)
        summary = match.group(4)
        
        status = create_meeting(staff_id, email, start, end, summary)
        # remove the tag and append status
        clean_reply = reply[:match.start()] + reply[match.end():]
        clean_reply += f"\n\n**Action Complete:** {status}"
        return clean_reply
    return reply

def check_email_intent(user_question: str, staff_id: int):
    """Check if the user is asking to read/process emails."""
    q = user_question.lower()
    if any(kw in q for kw in ["read my email", "check my inbox", "summarize my email", "unread email"]):
        if not staff_id:
            return "Please connect your Google Account using the Staff dropdown first!"
        
        result = process_unread_emails_and_draft_replies(staff_id)
        if "error" in result:
            return f"Failed to access Gmail: {result['error']}"
        return result["summary"]
    return None

def generate_assistant_reply(user_question: str, staff_id: int = None) -> dict:
    """Generate a conversational reply using Ollama."""
    
    # Check for direct email integration intercept
    email_response = check_email_intent(user_question, staff_id)
    if email_response:
        return {"reply": email_response, "mode": "assistant", "error": None}
    
    stats = get_company_stats()
    stats_text = (f"Currently, we have {stats['employees']} employees, "
                  f"{stats['total_products']} products in our catalog, and {stats['pending_orders']} pending orders.")
    
    cal_context = check_calendar_context(user_question, staff_id)
    
    now_iso = datetime.utcnow().isoformat()
    
    system_prompt = f"""You are NexusAI, the official Company Intelligence Assistant.
Current UTC time: {now_iso}

COMPANY FACTS:
- Company Name: Enterprise Corp
- {stats_text}
{cal_context}
RULES:
1. Act friendly and professional.
2. DO NOT output raw SQL. If asked for database records, tell them to switch to the QueryMind tab.
3. If the user asks you to SCHEDULE A MEETING, you MUST output the following exact XML tag anywhere in your reply:
<SCHEDULE email='target@example.com' start='YYYY-MM-DDTHH:MM:SSZ' end='YYYY-MM-DDTHH:MM:SSZ' summary='Meeting Summary'/>
(Do not explain this tag to the user. Do not apologize if calendar access is denied, just mention you cannot view their calendar but you will still issue the meeting invite).
4. Do NOT ask the user for passwords or employee IDs. If you lack data, instruct them to use the UI dropdown in the sidebar.
"""

    prompt = f"{system_prompt}\n\nUser: {user_question}\nNexusAI:"

    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.5, "num_predict": 500, "stop": ["User:"]}
            },
            timeout=90
        )
        resp.raise_for_status()
        reply = resp.json().get('response', '').strip()

        if not reply:
            return {"reply": None, "mode": "assistant", "error": "AI returned an empty response."}

        # Post-process for <SCHEDULE> tag
        reply = process_schedule_intent(reply, staff_id)

        return {"reply": reply, "mode": "assistant", "error": None}

    except requests.exceptions.ConnectionError:
        return {"reply": None, "mode": "assistant", "error": "Cannot connect to Ollama."}
    except Exception as e:
        return {"reply": None, "mode": "assistant", "error": f"AI error: {str(e)}"}
