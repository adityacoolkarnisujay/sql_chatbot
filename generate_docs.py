from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_doc():
    doc = Document()

    # Title
    title = doc.add_heading('QueryMind: Technical Documentation', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Introduction
    doc.add_heading('1. Project Introduction', level=1)
    doc.add_paragraph(
        'QueryMind is a full-stack, AI-powered SQL querying chatbot. Its core purpose is to allow users '
        'to query an enterprise-scale relational database using natural language (plain English) instead '
        'of writing complex SQL queries. The system translates the user\'s intent into valid SQLite '
        'syntax, executes the query, and presents the results in a modern, user-friendly interface.'
    )

    # Database layer
    doc.add_heading('2. The Database Layer (seed_database.py)', level=1)
    doc.add_paragraph(
        'A key part of this project was moving beyond small data samples. We implemented a robust '
        'data seeding mechanism using the "Faker" library.'
    )
    doc.add_heading('2.1. Enterprise Schema', level=2)
    doc.add_paragraph(
        'The database (enterprise.db) consists of 9 core relational tables:\n'
        '• departments: Organizational structure and budgets.\n'
        '• employees: HR data, salaries, and hierarchy.\n'
        '• suppliers: Resource sourcing and ratings.\n'
        '• products: Inventory, pricing, and stock levels.\n'
        '• customers: Client profiles and credit limits.\n'
        '• orders: Transactional order flow.\n'
        '• order_items: Line-item details connecting products to orders.\n'
        '• invoices: Financial records and payment statuses.\n'
        '• inventory_log: Historical tracking of stock changes.'
    )
    doc.add_heading('2.2. Data Generation Logic', level=2)
    doc.add_paragraph(
        'The logic in "seed_database.py" uses relational integrity. For example, it ensures that '
        'every order belongs to a valid customer and every order item refers to a product that exists. '
        'We generated over 2,000+ rows to simulate a realistic corporate environment.'
    )

    # SQL Execution Layer
    doc.add_heading('3. The SQL Execution Layer (db_tool.py)', level=1)
    doc.add_paragraph(
        'This module acts as the safe interface between the AI and the actual database file.'
    )
    doc.add_heading('3.1. Safety and Sanity Checks', level=2)
    doc.add_paragraph(
        'Executing AI-generated code is risky. To protect the database, we implemented a keyword-based '
        'blocklist to prevent destructive operations like DROP TABLE, DELETE DATABASE, or ALTER TABLE. '
        'The executor also handles errors gracefully, showing the user the specific SQL error without '
        'crashing the server.'
    )
    doc.add_heading('3.2. Schema Introspection', level=2)
    doc.add_paragraph(
        'One of the most critical features is the "get_schema_text()" function. It uses SQLite\'s '
        'internal "PRAGMA" commands to discover the tables and columns at runtime. This allows the '
        'system to stay up-to-date even if the database structure changes.'
    )

    # The AI brain
    doc.add_heading('4. The AI Brain (sql_agent.py)', level=1)
    doc.add_paragraph(
        'The "sql_agent.py" module is the centerpiece of the "NLP based SQL" logic. It uses the "llama3.2" '
        'Large Language Model (LLM) running locally on Ollama.'
    )
    doc.add_heading('4.1. Prompt Engineering', level=2)
    p = doc.add_paragraph()
    p.add_run('The translation logic works by Providing the LLM with a highly Detailed System Prompt. ').bold = True
    p.add_run(
        'This prompt includes the full database schema, column names, and data types discovered in '
        'the previous step. We use "Few-Shot Prompting" by providing several examples of English-to-SQL '
        'pairs to teach the model the specific patterns of our enterprise database.'
    )
    doc.add_heading('4.2. Handling Hallucinations', level=2)
    doc.add_paragraph(
        'To prevent the AI from making up column names (hallucinations), the system prompt specifically '
        'lists fact-based constraints about the table relationships and status values (like PENDING, '
        'SHIPPED, etc.).'
    )

    # API and Backend
    doc.add_heading('5. The Backend Server (app.py)', level=1)
    doc.add_paragraph(
        'The backend is a Flask REST API. Its main job is to manage the state of the conversation.'
    )
    doc.add_heading('5.1. Chat History and Persistence', level=2)
    doc.add_paragraph(
        'Since we skipped Firebase for this phase, we implemented a robust "chat_history.json" storage '
        'system. It tracks session IDs and keeps a list of every query and its SQL result. This allows '
        'the user to revisit past conversations without re-running the heavy AI processing.'
    )

    # Frontend Design
    doc.add_heading('6. The User Experience (static/ )', level=1)
    doc.add_paragraph(
        'The frontend is built with vanilla HTML, CSS, and JavaScript, following "Glassmorphism" '
        'design principles for a premium, modern feel.'
    )
    doc.add_heading('6.1. UI Components', level=2)
    doc.add_paragraph(
        '• Dark Mode: Tailored HSL color palette for reduced eye strain and high professionalism.\n'
        '• Schema Tree: A nested sidebar that lets the user explore the database structure visually.\n'
        '• Code Highlights: The generated SQL is highlighted using custom regex patterns for readability.\n'
        '• Dynamic Tables: Search results are rendered in high-performance HTML tables.'
    )

    # The Query Flow
    doc.add_heading('7. The Journey of a Single Query', level=1)
    doc.add_paragraph(
        '1. User: "Who are the top 5 employees by salary in IT?"\n'
        '2. JavaScript: Sends a POST request to the Flask server.\n'
        '3. SQL Agent: Combines the current DB schema + User Text -> Llam3.2.\n'
        '4. LLM: Outputs "SELECT name FROM employees WHERE dept=\'IT\' ORDER BY salary DESC LIMIT 5".\n'
        '5. DB Tool: Receives the SQL, validates it, and runs it against SQLite.\n'
        '6. Flask: Packages the SQL query AND the data results into a JSON response.\n'
        '7. JavaScript: Renders a beautiful card with the SQL code and a result table.'
    )

    # Closing
    doc.add_paragraph('\n--- End of Documentation ---')

    doc_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'QueryMind_Full_Technical_Documentation.docx')
    doc.save(doc_path)
    return doc_path

if __name__ == "__main__":
    path = create_doc()
    print(f"Documentation saved to: {path}")
