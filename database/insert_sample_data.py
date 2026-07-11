import sqlite3
from datetime import datetime, timedelta

def insert_data():
    conn = sqlite3.connect("voice_bank.db")
    cursor = conn.cursor()

    # 1. POPULATE USERS (At least 5 users)
    # Storing simple passwords (or plain text as requested to keep backend logic similar, but we will make it secure)
    users = [
        ("saranya", "1234", "saranya@voicebank.ai", "9876543210", "Telugu", "What is your favorite color?", "blue"),
        ("rahul", "5678", "rahul@voicebank.ai", "9876543211", "Hindi", "What is your pet's name?", "rocky"),
        ("john", "9999", "john@voicebank.ai", "9876543212", "English", "In what city were you born?", "new york"),
        ("priya", "1111", "priya@voicebank.ai", "9876543213", "English", "What was your first school?", "dav"),
        ("amit", "2222", "amit@voicebank.ai", "9876543214", "Hindi", "What is your mother's maiden name?", "sharma")
    ]
    cursor.executemany(
        """
        INSERT OR IGNORE INTO users (username, password, email, phone, language, security_question, security_answer)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        users
    )

    # 2. POPULATE ACCOUNTS
    accounts = [
        ("100000001", "saranya", "SBI", 25000.0),
        ("100000002", "rahul", "HDFC", 50000.0),
        ("100000003", "john", "ICICI", 75000.0),
        ("100000004", "priya", "Axis Bank", 12000.0),
        ("100000005", "amit", "PNB", 95000.0)
    ]
    cursor.executemany(
        """
        INSERT OR IGNORE INTO accounts (account_number, username, bank_name, balance)
        VALUES (?, ?, ?, ?)
        """,
        accounts
    )

    # 3. POPULATE TRANSACTIONS
    # Adding normal transactions and a couple of suspicious ones
    # Suspicious transaction rules: very large amounts or multiple rapid debits
    transactions = [
        # Saranya
        ("100000001", "Credit", 5000.0, "2026-07-01", "Salary deposit", "Normal"),
        ("100000001", "Debit", 1000.0, "2026-07-02", "Grocery shopping", "Normal"),
        ("100000001", "Debit", 18000.0, "2026-07-09", "Large ATM withdrawal in other state", "Suspicious"),
        
        # Rahul
        ("100000002", "Credit", 10000.0, "2026-07-03", "Online transfer", "Normal"),
        ("100000002", "Debit", 500.0, "2026-07-04", "Electricity bill", "Normal"),
        
        # John
        ("100000003", "Debit", 2500.0, "2026-07-04", "Restaurant bill", "Normal"),
        ("100000003", "Debit", 45000.0, "2026-07-10", "Unusual massive transfer to external wallet", "Suspicious"),
        
        # Priya
        ("100000004", "Credit", 2000.0, "2026-07-05", "Cash deposit", "Normal"),
        
        # Amit
        ("100000005", "Credit", 15000.0, "2026-07-06", "Salary credit", "Normal"),
        ("100000005", "Debit", 200.0, "2026-07-07", "Tea stall scan", "Normal")
    ]
    cursor.executemany(
        """
        INSERT INTO transactions (account_number, transaction_type, amount, date, description, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        transactions
    )

    # 4. POPULATE GOVERNMENT SCHEMES
    schemes = [
        ("PM Jan Dhan Yojana", 
         "National Mission for Financial Inclusion to ensure access to financial services like banking, savings, remittance, credit, insurance, pension in an affordable manner.",
         "Indian citizens aged 18-60 without a bank account.",
         "Zero balance account, free RuPay debit card, Rs. 10,000 overdraft limit, accidental insurance cover up to Rs. 2 Lakh."),
         
        ("Atal Pension Yojana",
         "Pension scheme focused on unorganized sector workers.",
         "Indian citizens aged 18-40 years with a savings bank account.",
         "Guaranteed minimum pension of Rs. 1,000 to Rs. 5,000 per month after attaining 60 years of age."),
         
        ("PMJJBY",
         "Pradhan Mantri Jeevan Jyoti Bima Yojana - One-year life insurance scheme renewable from year to year offering coverage for death.",
         "Savings bank account holders aged 18-50 years.",
         "Life cover of Rs. 2 Lakh in case of death of the insured due to any reason at a premium of Rs. 436 per annum."),
         
        ("PMSBY",
         "Pradhan Mantri Suraksha Bima Yojana - One-year accidental insurance scheme renewable from year to year offering coverage for accidental death and disability.",
         "Savings bank account holders aged 18-70 years.",
         "Accidental death and full disability cover of Rs. 2 Lakh (partial disability Rs. 1 Lakh) at a premium of Rs. 20 per annum."),
         
        ("Mudra Loan",
         "Micro Units Development & Refinance Agency Ltd. provides loans up to Rs. 10 Lakh to non-corporate, non-farm small/micro enterprises.",
         "Small business owners, entrepreneurs, startups in service, trading, or manufacturing.",
         "Divided into Shishu (loans up to Rs. 50,000), Kishor (loans Rs. 50,000 to 5 Lakh), and Tarun (loans Rs. 5 Lakh to 10 Lakh) without collateral requirements."),
         
        ("Stand Up India",
         "Scheme to promote entrepreneurship at grass-root level focusing on economic empowerment and job creation.",
         "SC/ST and/or women entrepreneurs above 18 years.",
         "Bank loans between Rs. 10 Lakh and Rs. 1 Crore for setting up a greenfield enterprise in manufacturing, services, or trading sector.")
    ]
    cursor.executemany(
        """
        INSERT OR IGNORE INTO government_schemes (name, description, eligibility, benefits)
        VALUES (?, ?, ?, ?)
        """,
        schemes
    )

    # 5. POPULATE LOAN DETAILS
    loans = [
        ("Home Loan", "Loan for purchasing a house or flat, construction of a house, or renovation.", 8.4, "Salaried or self-employed individuals aged 21-65 with stable income.", 50000000),
        ("Personal Loan", "Unsecured loan for personal expenses, medical emergencies, travel, or weddings.", 11.5, "Salaried individuals with a minimum monthly salary of Rs. 25,000.", 1500000),
        ("Car Loan", "Loan for purchasing a new or pre-owned car.", 8.75, "Individuals with minimum annual income of Rs. 3 Lakh.", 3000000),
        ("Education Loan", "Loan for higher education in India or abroad, covering tuition fees and hostel charges.", 9.5, "Indian students securing admission in recognized institutes.", 7500000)
    ]
    cursor.executemany(
        """
        INSERT OR IGNORE INTO loan_details (type, description, interest_rate, eligibility, max_amount)
        VALUES (?, ?, ?, ?, ?)
        """,
        loans
    )

    # 6. POPULATE FIXED DEPOSIT RATES
    fd_rates = [
        ("7 to 45 Days", 3.0, 3.5),
        ("46 to 179 Days", 4.5, 5.0),
        ("180 to 210 Days", 5.25, 5.75),
        ("211 Days to 1 Year", 5.75, 6.25),
        ("1 Year to 2 Years", 6.8, 7.3),
        ("2 Years to 3 Years", 7.0, 7.5),
        ("3 Years to 5 Years", 6.5, 7.0),
        ("5 Years to 10 Years", 6.5, 7.0)
    ]
    cursor.executemany(
        """
        INSERT OR IGNORE INTO fd_rates (tenure, general_rate, senior_rate)
        VALUES (?, ?, ?)
        """,
        fd_rates
    )

    conn.commit()
    print("Sample data populated successfully in voice_bank.db!")
    conn.close()

if __name__ == "__main__":
    insert_data()