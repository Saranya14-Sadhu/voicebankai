import sqlite3

def create_db():
    conn = sqlite3.connect("voice_bank.db")
    cursor = conn.cursor()

    # Drop existing tables to ensure a clean new schema
    tables = [
        "users", "accounts", "transactions", "government_schemes", 
        "loan_details", "fd_rates", "login_logs", "chat_history"
    ]
    for table in tables:
        cursor.execute(f"DROP TABLE IF EXISTS {table}")

    # 1. USERS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        language TEXT DEFAULT 'English',
        security_question TEXT,
        security_answer TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 2. ACCOUNTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        account_number TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        bank_name TEXT NOT NULL,
        balance REAL NOT NULL DEFAULT 0.0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(username) REFERENCES users(username)
    )
    """)

    # 3. TRANSACTIONS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_number TEXT NOT NULL,
        transaction_type TEXT NOT NULL,
        amount REAL NOT NULL,
        date TEXT NOT NULL,
        description TEXT,
        status TEXT DEFAULT 'Normal',
        FOREIGN KEY(account_number) REFERENCES accounts(account_number)
    )
    """)

    # 4. GOVERNMENT SCHEMES TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS government_schemes (
        scheme_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        description TEXT NOT NULL,
        eligibility TEXT NOT NULL,
        benefits TEXT NOT NULL
    )
    """)

    # 5. LOAN DETAILS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS loan_details (
        loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT UNIQUE NOT NULL,
        description TEXT NOT NULL,
        interest_rate REAL NOT NULL,
        eligibility TEXT NOT NULL,
        max_amount REAL NOT NULL
    )
    """)

    # 6. FIXED DEPOSIT RATES TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fd_rates (
        fd_id INTEGER PRIMARY KEY AUTOINCREMENT,
        tenure TEXT UNIQUE NOT NULL,
        general_rate REAL NOT NULL,
        senior_rate REAL NOT NULL
    )
    """)

    # 7. LOGIN LOGS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS login_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        status TEXT NOT NULL,
        ip_address TEXT
    )
    """)

    # 8. CHAT HISTORY TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        chat_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        sender TEXT NOT NULL,
        message TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        language TEXT DEFAULT 'English'
    )
    """)

    conn.commit()
    print("All 8 tables created successfully in voice_bank.db!")
    conn.close()

if __name__ == "__main__":
    create_db()