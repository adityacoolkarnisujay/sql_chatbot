import sqlite3
import random
from faker import Faker
from datetime import datetime, timedelta
import os

fake = Faker('en_IN')  # Indian locale for realistic data

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'enterprise.db')

# --- Master Data ---
DEPARTMENTS = [
    ("Information Technology", "Mumbai", 5000000),
    ("Sales & Business Development", "Delhi", 8000000),
    ("Marketing & Communications", "Bangalore", 3000000),
    ("Human Resources", "Mumbai", 2000000),
    ("Finance & Accounting", "Mumbai", 4000000),
    ("Operations & Logistics", "Chennai", 6000000),
    ("Research & Development", "Hyderabad", 7000000),
    ("Customer Success", "Pune", 2500000),
    ("Legal & Compliance", "Delhi", 1500000),
    ("Executive Leadership", "Mumbai", 10000000),
]

JOB_TITLES = {
    "Information Technology": ["Software Engineer", "Senior Developer", "DevOps Engineer", "CTO", "IT Manager", "Data Analyst", "System Architect", "QA Engineer", "Database Admin"],
    "Sales & Business Development": ["Sales Executive", "Account Manager", "VP Sales", "Business Dev Manager", "Sales Representative", "Regional Sales Head"],
    "Marketing & Communications": ["Marketing Manager", "Brand Strategist", "Content Writer", "SEO Specialist", "CMO", "Digital Marketing Lead"],
    "Human Resources": ["HR Manager", "Recruiter", "HR Executive", "CHRO", "Payroll Specialist", "L&D Manager"],
    "Finance & Accounting": ["Financial Analyst", "Accountant", "CFO", "Tax Specialist", "Audit Manager", "Finance Manager"],
    "Operations & Logistics": ["Operations Manager", "Logistics Coordinator", "COO", "Supply Chain Head", "Warehouse Manager"],
    "Research & Development": ["Research Scientist", "Product Designer", "R&D Engineer", "Innovation Lead", "Chief Scientist"],
    "Customer Success": ["Customer Success Manager", "Support Specialist", "Account Executive", "Customer Service Rep"],
    "Legal & Compliance": ["Legal Counsel", "Compliance Officer", "General Counsel", "Contract Manager"],
    "Executive Leadership": ["CEO", "Board Member", "Chief Strategy Officer", "Executive Director"],
}

PRODUCT_NAMES = {
    "Laptops": ["ThinkPad Pro 15", "MacBook Business", "Dell XPS Executive", "HP EliteBook 840", "Lenovo IdeaPad 5", "Asus ZenBook Pro", "Dell Latitude 7420"],
    "Desktops": ["Dell OptiPlex 7000", "HP ProDesk 400", "Lenovo ThinkCentre M90", "iMac 24-inch", "ASUS ProArt Station"],
    "Monitors": ["LG UltraWide 34in", "Samsung 27in QHD", "Dell 32in 4K", "BenQ 24in FHD", "ASUS ProArt 27in"],
    "Networking": ["Cisco SG300 Switch", "Netgear Nighthawk Router", "TP-Link Omada AP", "Ubiquiti UniFi 6", "Juniper EX2300"],
    "Storage": ["Seagate 4TB HDD", "WD Blue 2TB SSD", "Samsung 870 EVO 1TB", "Synology NAS 8-Bay", "QNAP 4-Bay NAS"],
    "Peripherals": ["Logitech MX Master 3", "Das Keyboard Pro", "Jabra Evolve2 Headset", "Wacom Tablet Pro", "Corsair K95 Keyboard"],
    "Office Furniture": ["ErgoChair Pro", "Standing Desk 72in", "Monitor Arm Dual", "Filing Cabinet Steel", "Whiteboard 6x4"],
    "Software Licenses": ["Microsoft 365 Business", "Adobe Creative Cloud", "Slack Business+", "Zoom Enterprise", "Atlassian Suite"],
    "Servers": ["Dell PowerEdge R740", "HP ProLiant DL380", "IBM Power10", "Cisco UCS C240", "Supermicro 1U Server"],
    "Mobile Devices": ["iPhone 15 Pro", "Samsung Galaxy S24", "iPad Pro 12.9in", "Microsoft Surface Pro", "Xiaomi 13T Pro"],
}

SUPPLIERS = [
    ("TechSource Global", "techsource@example.com", "+1-555-0101", "USA", 5, 4.5),
    ("Bharat Electronics Ltd", "bel@example.com", "+91-80-20100100", "India", 3, 4.2),
    ("SinoTech Supplies", "sinotech@example.com", "+86-21-5550100", "China", 14, 3.8),
    ("Deutsche Buro AG", "dbuero@example.com", "+49-30-5550101", "Germany", 10, 4.7),
    ("Nippon Tech KK", "nippontech@example.com", "+81-3-5550101", "Japan", 12, 4.9),
    ("Samsung Business", "sambiz@example.com", "+82-2-5550101", "South Korea", 7, 4.6),
    ("Taiwan Components Co", "tcc@example.com", "+886-2-5550101", "Taiwan", 9, 4.3),
    ("MegaSupply NL", "megasupply@example.com", "+31-20-5550101", "Netherlands", 8, 4.4),
    ("SG Parts Hub", "sgparts@example.com", "+65-6550-0101", "Singapore", 6, 4.1),
    ("UK Tech Wholesale", "uktw@example.com", "+44-20-5550101", "UK", 11, 4.0),
    ("Reliance Digital B2B", "rdb2b@example.com", "+91-22-33445566", "India", 2, 4.8),
    ("GlobalPC Distributors", "globalpc@example.com", "+1-800-555-0199", "USA", 4, 4.5),
    ("Pacific Rim Electronics", "pre@example.com", "+65-6551-0205", "Singapore", 7, 4.2),
    ("EuroTech Supplies", "eurotech@example.com", "+49-89-5550202", "Germany", 9, 4.6),
    ("Alpha IT Solutions", "alphaIT@example.com", "+91-44-5550101", "India", 3, 4.3),
    ("Fusion Electronics", "fusion@example.com", "+1-415-5550101", "USA", 5, 4.4),
    ("Prime Hardware Inc", "primehw@example.com", "+1-212-5550101", "USA", 6, 4.1),
    ("CloudServers GmbH", "cloudsrv@example.com", "+49-40-5550202", "Germany", 10, 4.8),
    ("AsiaParts Ltd", "acl@example.com", "+852-2550-0101", "China", 11, 3.9),
    ("Nordic Tech AS", "nordic@example.com", "+47-21-550101", "Netherlands", 8, 4.7),
]

CUSTOMER_COMPANIES = [
    "Infosys Limited", "Wipro Technologies", "HCL Tech", "Tech Mahindra", "Cognizant India",
    "Tata Consultancy Services", "Bajaj Auto", "Reliance Industries", "Adani Group", "HDFC Bank",
    "ICICI Bank", "Mahindra & Mahindra", "Sun Pharma", "Cipla Limited", "Maruti Suzuki",
    "Samsung India", "LG Electronics India", "Bosch India", "Siemens India", "ABB India",
    "Amazon India", "Flipkart", "Paytm", "PhonePe", "Ola Electric",
    "Delhivery", "Nykaa", "Zomato", "PolicyBazaar", "CRED",
    "Oberoi Hotels", "Taj Hotels Group", "ITC Hotels", "Leela Palace", "AccorHotels India",
    "Axis Bank", "Kotak Mahindra", "Yes Bank", "SBI Life Insurance", "HDFC Life",
]

ORDER_STATUSES = ["PENDING", "PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED", "RETURNED"]
INVOICE_STATUSES = ["PAID", "PENDING", "OVERDUE", "CANCELLED", "PARTIALLY_PAID"]
CUSTOMER_TIERS = ["Bronze", "Silver", "Gold", "Platinum"]
REGIONS = ["North", "South", "East", "West", "Central", "International"]
INVENTORY_REASONS = ["Sale", "Restock", "Damage", "Audit Correction", "Transfer", "Return", "Initial Stock"]


def rdate(start_year=2022, end_year=2024):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return (start + timedelta(days=random.randint(0, (end - start).days))).strftime('%Y-%m-%d')


def seed():
    print(f"Seeding database: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Drop all
    c.executescript('''
        PRAGMA foreign_keys = OFF;
        DROP TABLE IF EXISTS inventory_log;
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS invoices;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS customers;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS suppliers;
        DROP TABLE IF EXISTS employees;
        DROP TABLE IF EXISTS departments;
        PRAGMA foreign_keys = ON;
    ''')

    # Create schema
    c.executescript('''
        CREATE TABLE departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT,
            budget REAL,
            head_employee_id INTEGER,
            created_at TEXT DEFAULT CURRENT_DATE
        );

        CREATE TABLE employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            department_id INTEGER REFERENCES departments(id),
            job_title TEXT,
            salary REAL,
            hire_date TEXT,
            manager_id INTEGER REFERENCES employees(id),
            status TEXT DEFAULT "Active",
            address TEXT
        );

        CREATE TABLE suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact_email TEXT,
            phone TEXT,
            country TEXT,
            lead_time_days INTEGER,
            rating REAL,
            status TEXT DEFAULT "Active"
        );

        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT,
            description TEXT,
            cost_price REAL,
            sell_price REAL,
            stock_level INTEGER,
            reorder_point INTEGER,
            supplier_id INTEGER REFERENCES suppliers(id),
            status TEXT DEFAULT "Active"
        );

        CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            phone TEXT,
            company TEXT,
            region TEXT,
            tier TEXT DEFAULT "Bronze",
            credit_limit REAL,
            outstanding_balance REAL DEFAULT 0
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number TEXT UNIQUE NOT NULL,
            customer_id INTEGER REFERENCES customers(id),
            order_date TEXT,
            expected_delivery TEXT,
            actual_delivery TEXT,
            status TEXT DEFAULT "PENDING",
            total_amount REAL,
            shipping_address TEXT,
            sales_agent_id INTEGER REFERENCES employees(id),
            notes TEXT
        );

        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER REFERENCES orders(id),
            product_id INTEGER REFERENCES products(id),
            quantity INTEGER,
            unit_price REAL,
            discount_pct REAL DEFAULT 0,
            line_total REAL
        );

        CREATE TABLE invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            order_id INTEGER REFERENCES orders(id),
            customer_id INTEGER REFERENCES customers(id),
            issue_date TEXT,
            due_date TEXT,
            subtotal REAL,
            tax REAL,
            total REAL,
            status TEXT DEFAULT "PENDING",
            paid_date TEXT
        );

        CREATE TABLE inventory_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER REFERENCES products(id),
            change_date TEXT,
            old_stock INTEGER,
            new_stock INTEGER,
            change_qty INTEGER,
            reason TEXT,
            changed_by TEXT
        );
    ''')
    print("Schema created.")

    # --- 1. Departments ---
    dept_ids = []
    for name, loc, budget in DEPARTMENTS:
        c.execute("INSERT INTO departments (name, location, budget) VALUES (?,?,?)", (name, loc, budget))
        dept_ids.append(c.lastrowid)

    # --- 2. Suppliers ---
    for s in SUPPLIERS:
        c.execute("INSERT INTO suppliers (name, contact_email, phone, country, lead_time_days, rating) VALUES (?,?,?,?,?,?)", s)
    supplier_ids = list(range(1, len(SUPPLIERS) + 1))
    print(f"Suppliers: {len(SUPPLIERS)}")

    # --- 3. Employees (200) ---
    employee_ids = []
    used_emails = set()
    for dept_idx, dept_id in enumerate(dept_ids):
        dept_name = DEPARTMENTS[dept_idx][0]
        titles = JOB_TITLES[dept_name]
        for _ in range(20):
            name = fake.name()
            base_email = f"{name.lower().replace(' ', '.').replace(',', '')}"
            email = f"{base_email}{random.randint(1,999)}@corpmail.com"
            while email in used_emails:
                email = f"{base_email}{random.randint(1,9999)}@corpmail.com"
            used_emails.add(email)
            c.execute(
                "INSERT INTO employees (name, email, phone, department_id, job_title, salary, hire_date, status, address) VALUES (?,?,?,?,?,?,?,?,?)",
                (name, email, fake.phone_number()[:20], dept_id, random.choice(titles),
                 round(random.uniform(400000, 3500000), 2), rdate(2018, 2024),
                 random.choices(["Active", "On Leave", "Inactive"], weights=[85, 10, 5])[0],
                 fake.address().replace('\n', ', ')[:200])
            )
            employee_ids.append(c.lastrowid)

    # Assign managers and dept heads
    for emp_id in employee_ids:
        if random.random() > 0.35:
            mgr = random.choice(employee_ids)
            if mgr != emp_id:
                c.execute("UPDATE employees SET manager_id=? WHERE id=?", (mgr, emp_id))
    for dept_id in dept_ids:
        c.execute("UPDATE departments SET head_employee_id=? WHERE id=?", (random.choice(employee_ids), dept_id))
    print(f"Employees: {len(employee_ids)}")

    # Sales agent pool
    c.execute("SELECT id FROM employees WHERE department_id=?", (dept_ids[1],))
    sales_agents = [r[0] for r in c.fetchall()] or employee_ids[:15]

    # --- 4. Products (70) ---
    product_ids = []
    used_skus = set()
    for category, names in PRODUCT_NAMES.items():
        for prod_name in names:
            sku = f"{category[:3].upper()}-{random.randint(10000,99999)}"
            while sku in used_skus:
                sku = f"{category[:3].upper()}-{random.randint(10000,99999)}"
            used_skus.add(sku)
            cost = round(random.uniform(500, 150000), 2)
            sell = round(cost * random.uniform(1.2, 2.5), 2)
            c.execute(
                "INSERT INTO products (sku, name, category, description, cost_price, sell_price, stock_level, reorder_point, supplier_id, status) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (sku, prod_name, category, f"Enterprise-grade {prod_name}.", cost, sell,
                 random.randint(0, 500), random.randint(5, 50), random.choice(supplier_ids),
                 random.choices(["Active", "Discontinued", "Out of Stock"], weights=[80, 10, 10])[0])
            )
            product_ids.append(c.lastrowid)
    print(f"Products: {len(product_ids)}")

    # --- 5. Customers (80) ---
    customer_ids = []
    used_cust_emails = set()
    for i in range(80):
        company = random.choice(CUSTOMER_COMPANIES)
        name = fake.name()
        email = f"{name.lower().replace(' ', '.').replace(',', '')}{random.randint(1,999)}@client.com"
        while email in used_cust_emails:
            email = f"{name.lower().replace(' ', '.').replace(',', '')}{random.randint(1,9999)}@client.com"
        used_cust_emails.add(email)
        cl = round(random.uniform(100000, 5000000), 2)
        c.execute(
            "INSERT INTO customers (name, email, phone, company, region, tier, credit_limit, outstanding_balance) VALUES (?,?,?,?,?,?,?,?)",
            (name, email, fake.phone_number()[:20], company, random.choice(REGIONS),
             random.choices(CUSTOMER_TIERS, weights=[40, 30, 20, 10])[0], cl,
             round(random.uniform(0, cl * 0.5), 2))
        )
        customer_ids.append(c.lastrowid)
    print(f"Customers: {len(customer_ids)}")

    # --- 6. Orders (500) + Order Items ---
    order_ids = []
    for i in range(500):
        customer_id = random.choice(customer_ids)
        order_date = rdate(2022, 2024)
        odt = datetime.strptime(order_date, '%Y-%m-%d')
        exp_del = (odt + timedelta(days=random.randint(3, 21))).strftime('%Y-%m-%d')
        status = random.choices(ORDER_STATUSES, weights=[15, 10, 10, 45, 12, 8])[0]
        act_del = (odt + timedelta(days=random.randint(3, 18))).strftime('%Y-%m-%d') if status == 'DELIVERED' else None
        agent_id = random.choice(sales_agents)

        # Items
        chosen = random.sample(product_ids, min(random.randint(1, 4), len(product_ids)))
        total = 0
        items = []
        for pid in chosen:
            c.execute("SELECT sell_price FROM products WHERE id=?", (pid,))
            row = c.fetchone()
            if row:
                qty = random.randint(1, 20)
                disc = random.choices([0, 5, 10, 15, 20], weights=[50, 20, 15, 10, 5])[0]
                lt = round(qty * row[0] * (1 - disc / 100), 2)
                total += lt
                items.append((pid, qty, row[0], disc, lt))

        order_num = f"ORD-{2022 + i // 167}-{10000 + i}"
        c.execute(
            "INSERT INTO orders (order_number, customer_id, order_date, expected_delivery, actual_delivery, status, total_amount, shipping_address, sales_agent_id) VALUES (?,?,?,?,?,?,?,?,?)",
            (order_num, customer_id, order_date, exp_del, act_del, status, round(total, 2),
             fake.address().replace('\n', ', ')[:200], agent_id)
        )
        oid = c.lastrowid
        order_ids.append(oid)
        for pid, qty, up, disc, lt in items:
            c.execute("INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount_pct, line_total) VALUES (?,?,?,?,?,?)",
                      (oid, pid, qty, up, disc, lt))
    print(f"Orders: {len(order_ids)}")

    # --- 7. Invoices (400) ---
    inv_sample = random.sample(order_ids, min(400, len(order_ids)))
    for oid in inv_sample:
        c.execute("SELECT customer_id, total_amount, order_date FROM orders WHERE id=?", (oid,))
        row = c.fetchone()
        if row:
            cid, total, odate = row
            odt = datetime.strptime(odate, '%Y-%m-%d')
            issue = (odt + timedelta(days=random.randint(0, 3))).strftime('%Y-%m-%d')
            due = (odt + timedelta(days=random.randint(15, 45))).strftime('%Y-%m-%d')
            tax = round(total * 0.18, 2)
            inv_total = round(total + tax, 2)
            status = random.choices(INVOICE_STATUSES, weights=[40, 25, 15, 5, 15])[0]
            paid = (odt + timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d') if status == 'PAID' else None
            inv_num = f"INV-{odt.year}-{oid:05d}"
            try:
                c.execute(
                    "INSERT INTO invoices (invoice_number, order_id, customer_id, issue_date, due_date, subtotal, tax, total, status, paid_date) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (inv_num, oid, cid, issue, due, total, tax, inv_total, status, paid)
                )
            except sqlite3.IntegrityError:
                pass
    print("Invoices inserted.")

    # --- 8. Inventory Log (200) ---
    for _ in range(200):
        pid = random.choice(product_ids)
        c.execute("SELECT stock_level FROM products WHERE id=?", (pid,))
        row = c.fetchone()
        if row:
            old = row[0]
            change = random.randint(-50, 200)
            new = max(0, old + change)
            c.execute("UPDATE products SET stock_level=? WHERE id=?", (new, pid))
            c.execute(
                "INSERT INTO inventory_log (product_id, change_date, old_stock, new_stock, change_qty, reason, changed_by) VALUES (?,?,?,?,?,?,?)",
                (pid, rdate(), old, new, change, random.choice(INVENTORY_REASONS), random.choice(employee_ids))
            )
    print("Inventory log inserted.")

    conn.commit()
    conn.close()

    # Summary
    conn2 = sqlite3.connect(DB_PATH)
    cur2 = conn2.cursor()
    print("\n=== DATABASE SUMMARY ===")
    for tbl in ["departments", "employees", "suppliers", "products", "customers", "orders", "order_items", "invoices", "inventory_log"]:
        cur2.execute(f"SELECT COUNT(*) FROM {tbl}")
        print(f"  {tbl}: {cur2.fetchone()[0]} rows")
    conn2.close()
    print("========================\nDone!")


if __name__ == "__main__":
    seed()
