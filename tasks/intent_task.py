from crewai import Task
from agents.intent_agent import intent_agent

def create_intent_task(question: str) -> Task:
    """
    Creates an intent detection task to identify user's request intent.
    """
    return Task(
        description=f"""
        You are a banking intent classifier.
        Your job is to identify what action the customer wants to perform.
        
        Possible intents:
        - BALANCE (checking money, balance, or savings)
        - BANK_NAME (checking bank name)
        - ACCOUNT_NUMBER (checking account number)
        - TRANSACTIONS (checking transaction history, statements, credits, debits)
        - SCHEME (asking about government schemes like PMJDY, Mudra, Atal Pension, etc.)
        - LOAN (asking about loans, borrowing, loan interest rates, or loan options)
        - FD (asking about Fixed Deposits, FD interest rates, or FD tenure)
        - PROFILE (asking about their profile details, registration data, email, phone)
        - HELP (general greeting, assistance, hello, goodbye, or anything else)
        
        Customer Question:
        "{question}"
        
        Return ONLY the uppercase intent word. Do not include any other text, explanations, or quotes.
        """,
        expected_output="One word: BALANCE, BANK_NAME, ACCOUNT_NUMBER, TRANSACTIONS, SCHEME, LOAN, FD, PROFILE, or HELP.",
        agent=intent_agent
    )