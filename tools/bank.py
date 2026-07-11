import sqlite3
from typing import List, Dict, Any, Tuple
from datetime import datetime

DATABASE = "voice_bank.db"

def get_account_details(username: str) -> Tuple[str, str, float]:
    """
    Retrieve account number, bank name, and balance for a user.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT account_number, bank_name, balance
        FROM accounts
        WHERE username=?
    """, (username,))
    account = cursor.fetchone()
    conn.close()
    return account

def get_balance(username: str) -> float:
    account = get_account_details(username)
    return account[2] if account else 0.0

def get_bank_name(username: str) -> str:
    account = get_account_details(username)
    return account[1] if account else "Not Found"

def get_account_number(username: str) -> str:
    account = get_account_details(username)
    return account[0] if account else "Not Found"

def get_profile(username: str) -> Dict[str, Any]:
    """
    Retrieve profile details for a user.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT username, email, phone, language, created_at
        FROM users
        WHERE username=?
    """, (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "username": row[0],
            "email": row[1],
            "phone": row[2],
            "language": row[3],
            "created_at": row[4]
        }
    return {}

def get_transactions(username: str) -> List[Tuple[str, float, str, str, str]]:
    """
    Retrieve transaction history for a user.
    Returns: transaction_type, amount, date, description, status
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute("SELECT account_number FROM accounts WHERE username=?", (username,))
    account = cursor.fetchone()
    if not account:
        conn.close()
        return []
    
    account_number = account[0]
    cursor.execute("""
        SELECT transaction_type, amount, date, description, status
        FROM transactions
        WHERE account_number=?
        ORDER BY date DESC
    """, (account_number,))
    txs = cursor.fetchall()
    conn.close()
    return txs

def check_fraud_suspicious(username: str) -> List[Dict[str, Any]]:
    """
    Checks if there are any suspicious transactions for a user.
    """
    txs = get_transactions(username)
    suspicious = []
    for tx in txs:
        # tx format: (transaction_type, amount, date, description, status)
        if tx[4] == "Suspicious":
            suspicious.append({
                "type": tx[0],
                "amount": tx[1],
                "date": tx[2],
                "description": tx[3]
            })
    return suspicious

def get_government_schemes() -> List[Dict[str, str]]:
    """
    Retrieve all government schemes.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT name, description, eligibility, benefits FROM government_schemes")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {"name": r[0], "description": r[1], "eligibility": r[2], "benefits": r[3]}
        for r in rows
    ]

def get_loan_details() -> List[Dict[str, Any]]:
    """
    Retrieve all loan types and rates.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT type, description, interest_rate, eligibility, max_amount FROM loan_details")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {"type": r[0], "description": r[1], "interest_rate": r[2], "eligibility": r[3], "max_amount": r[4]}
        for r in rows
    ]

def get_fd_rates() -> List[Dict[str, Any]]:
    """
    Retrieve Fixed Deposit interest rates.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT tenure, general_rate, senior_rate FROM fd_rates")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {"tenure": r[0], "general_rate": r[1], "senior_rate": r[2]}
        for r in rows
    ]

def save_chat_message(username: str, sender: str, message: str, language: str = "English"):
    """
    Save user or assistant chat history.
    """
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO chat_history (username, sender, message, timestamp, language)
            VALUES (?, ?, ?, ?, ?)
            """,
            (username, sender, message, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), language)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error saving chat message: {e}")

def get_chat_history(username: str, limit: int = 20) -> List[Dict[str, Any]]:
    """
    Retrieve the recent chat history for a user.
    """
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT sender, message, timestamp, language
        FROM chat_history
        WHERE username=?
        ORDER BY timestamp ASC
        LIMIT ?
        """,
        (username, limit)
    )
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {"sender": r[0], "message": r[1], "timestamp": r[2], "language": r[3]}
        for r in rows
    ]