import requests
import re
import os
from dotenv import load_dotenv
from db_tool import get_schema_text

load_dotenv()

OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434/api/generate')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2')

SQL_KEYWORDS = ('SELECT', 'INSERT', 'UPDATE', 'DELETE', 'WITH')

SYSTEM_PROMPT_TEMPLATE = """You are a precise SQLite SQL query generator for an enterprise database.

DATABASE SCHEMA (use EXACTLY these table.column names):
{schema}

KEY RELATIONSHIPS:
- employees.department_id → departments.id
- employees.manager_id → employees.id (self-referencing)
- products.supplier_id → suppliers.id
- orders.customer_id → customers.id
- orders.sales_agent_id → employees.id
- order_items.order_id → orders.id
- order_items.product_id → products.id
- invoices.order_id → orders.id
- invoices.customer_id → customers.id
- inventory_log.product_id → products.id

IMPORTANT COLUMN FACTS:
- orders table has: total_amount (NOT line_total — that belongs to order_items)
- orders.status values: PENDING, PROCESSING, SHIPPED, DELIVERED, CANCELLED, RETURNED
- invoices.status values: PAID, PENDING, OVERDUE, CANCELLED, PARTIALLY_PAID
- employees.status values: Active, On Leave, Inactive
- products.status values: Active, Discontinued, Out of Stock
- customers.tier values: Bronze, Silver, Gold, Platinum
- customers.region values: North, South, East, West, Central, International
- "unpaid" orders → use invoices.status = 'PENDING' or 'OVERDUE'
- "pending" orders → orders.status = 'PENDING'

RULES:
1. Return ONLY the raw SQL query — no markdown, no backticks, no explanation
2. Always prefix columns with their table name or alias when joining tables
3. For text filtering, use LIKE '%value%' for partial matches
4. For aggregations, always alias the result (e.g., SUM(...) AS total)
5. Use strftime('%Y', date_col) for year filtering in SQLite

EXAMPLES:
Question: Show all employees in the Sales department
SQL: SELECT e.name AS employee_name, e.job_title, e.salary FROM employees e JOIN departments d ON e.department_id = d.id WHERE d.name LIKE '%Sales%' ORDER BY e.salary DESC

Question: Which products are below reorder point?
SQL: SELECT name, sku, category, stock_level, reorder_point FROM products WHERE stock_level <= reorder_point AND status = 'Active' ORDER BY stock_level ASC

Question: Total revenue from delivered orders
SQL: SELECT SUM(total_amount) AS total_revenue, COUNT(*) AS order_count FROM orders WHERE status = 'DELIVERED'

Question: List all unpaid or overdue invoices
SQL: SELECT i.invoice_number, c.name AS customer, c.company, i.total, i.due_date, i.status FROM invoices i JOIN customers c ON i.customer_id = c.id WHERE i.status IN ('PENDING', 'OVERDUE') ORDER BY i.due_date ASC

Question: Show order details with items for order 1
SQL: SELECT o.order_number, p.name AS product, oi.quantity, oi.unit_price, oi.line_total FROM orders o JOIN order_items oi ON oi.order_id = o.id JOIN products p ON oi.product_id = p.id WHERE o.id = 1

Question: Which sales agents have the most orders?
SQL: SELECT e.name AS agent_name, COUNT(o.id) AS order_count, SUM(o.total_amount) AS total_sales FROM employees e JOIN orders o ON o.sales_agent_id = e.id GROUP BY e.id, e.name ORDER BY order_count DESC LIMIT 10

Question: Add a new supplier called FastShip Co from USA
SQL: INSERT INTO suppliers (name, country, status) VALUES ('FastShip Co', 'USA', 'Active')
"""


def classify_sql(sql: str) -> str:
    upper = sql.strip().upper().lstrip()
    for kw in SQL_KEYWORDS:
        if upper.startswith(kw):
            return kw
    return 'UNKNOWN'


def extract_sql(raw: str) -> str:
    """Strip markdown fences and extract the SQL query."""
    text = raw.strip()
    # Remove code fences
    match = re.search(r'```(?:sql)?\s*([\s\S]+?)```', text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # Find first SQL keyword
    for kw in SQL_KEYWORDS:
        idx = text.upper().find(kw)
        if idx != -1:
            return text[idx:].strip()
    return text


def generate_sql(user_question: str) -> dict:
    """Translate natural language question into SQL via Ollama."""
    schema = get_schema_text()
    system = SYSTEM_PROMPT_TEMPLATE.format(schema=schema)

    prompt = f"""{system}

Question: {user_question}
SQL:"""

    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.05, "num_predict": 400, "stop": ["\n\n", "Question:", "Explanation:"]}
            },
            timeout=90
        )
        resp.raise_for_status()
        raw = resp.json().get('response', '').strip()

        if not raw:
            return {"sql": None, "sql_type": None, "error": "AI returned an empty response."}

        sql = extract_sql(raw)
        sql_type = classify_sql(sql)

        if sql_type == 'UNKNOWN':
            return {"sql": None, "sql_type": None, "error": f"Could not generate valid SQL. AI responded: {sql[:200]}"}

        return {"sql": sql, "sql_type": sql_type, "error": None}

    except requests.exceptions.ConnectionError:
        return {"sql": None, "sql_type": None, "error": "Cannot connect to Ollama. Ensure it is running on localhost:11434."}
    except requests.exceptions.Timeout:
        return {"sql": None, "sql_type": None, "error": "Ollama timed out. Try a simpler question."}
    except Exception as e:
        return {"sql": None, "sql_type": None, "error": f"AI error: {str(e)}"}
