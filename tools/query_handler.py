from config.gemini_config import ask_gemini

def detect_intent(user_query: str) -> str:
    """
    Classifies the user query into one of the nine banking intents:
    BALANCE, BANK_NAME, ACCOUNT_NUMBER, TRANSACTIONS, SCHEME, LOAN, FD, PROFILE, HELP.
    """
    prompt = f"""
    You are an expert AI Banking Assistant. Your task is to classify the following user query into EXACTLY ONE of the supported intent names.
    
    Supported intents:
    - BALANCE: If the user is asking about their account balance, how much money they have, their funds, savings amount.
    - BANK_NAME: If the user is asking about their bank name, which bank they belong to.
    - ACCOUNT_NUMBER: If the user is asking for their account number or account details.
    - TRANSACTIONS: If the user is asking for transaction history, recent transactions, statements, credit/debit records, bank statement.
    - SCHEME: If the user is asking about Indian Government financial/banking schemes (e.g., PM Jan Dhan Yojana, APY, PMJJBY, Mudra Loan, Stand Up India, PMSBY).
    - LOAN: If the user is asking about loans, loan recommendations, types of loans, interest rates, borrowing options.
    - FD: If the user is asking about Fixed Deposits (FD), FD interest rates, FD tenures.
    - PROFILE: If the user is asking about their profile, personal details, phone number, email, registration details.
    - HELP: If the user is asking a general question, greeting (hello/hi), saying goodbye, asking what services are available, or if the query doesn't fit any of the above.
    
    User Query: "{user_query}"
    
    Response format: Return ONLY the uppercase intent word. Do not include quotes, periods, or other text.
    """
    
    try:
        response = ask_gemini(prompt).strip().upper()
        # Clean response (remove punctuation/spaces)
        response = "".join(c for c in response if c.isalnum() or c == "_")
        
        valid_intents = ["BALANCE", "BANK_NAME", "ACCOUNT_NUMBER", "TRANSACTIONS", "SCHEME", "LOAN", "FD", "PROFILE", "HELP"]
        for intent in valid_intents:
            if intent in response:
                return intent
        return "HELP"
    except Exception as e:
        print(f"Error detecting intent: {e}")
        return "HELP"