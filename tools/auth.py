import sqlite3
from datetime import datetime

DATABASE = "voice_bank.db"

def login(username, password, ip_address="127.0.0.1") -> bool:
    """
    Authenticate a user by checking username and password in the database.
    Logs the attempt in the login_logs table.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # We use simple string match as original code, but we can do case-sensitive checks
    cursor.execute(
        "SELECT id, username, language FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = cursor.fetchone()
    
    status = "Success" if user else "Failed"
    
    # Log the login attempt
    try:
        cursor.execute(
            """
            INSERT INTO login_logs (username, timestamp, status, ip_address)
            VALUES (?, ?, ?, ?)
            """,
            (username, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), status, ip_address)
        )
        conn.commit()
    except Exception as e:
        print(f"Error logging login attempt: {e}")
        
    conn.close()
    return user is not None

def get_security_question(username: str) -> str:
    """
    Retrieve the security question for a given username.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT security_question FROM users WHERE username=?", (username,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def verify_security_answer(username: str, answer: str) -> bool:
    """
    Verify the security question's answer for password recovery.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT security_answer FROM users WHERE username=?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row and row[0].strip().lower() == answer.strip().lower():
        return True
    return False

def reset_password(username: str, new_password: str) -> bool:
    """
    Reset the user's password.
    """
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET password=? WHERE username=?", (new_password, username))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error resetting password: {e}")
        return False