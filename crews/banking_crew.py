from crewai import Crew

# Import Agents
from agents.intent_agent import intent_agent
from agents.banking_agent import banking_agent
from agents.scheme_agent import scheme_agent
from agents.fraud_agent import fraud_agent
from agents.loan_agent import loan_agent
from agents.fd_agent import fd_agent
from agents.voice_agent import voice_agent
from agents.security_agent import security_agent

# Import Tasks
from tasks.intent_task import create_intent_task
from tasks.banking_task import create_banking_task
from tasks.scheme_task import create_scheme_task
from tasks.fraud_task import create_fraud_task
from tasks.loan_task import create_loan_task
from tasks.fd_task import create_fd_task
from tasks.voice_task import create_voice_task
from tasks.security_task import create_security_task

# Import Database Tools
from tools.bank import (
    get_balance,
    get_bank_name,
    get_account_number,
    get_transactions,
    get_profile,
    get_government_schemes,
    get_loan_details,
    get_fd_rates
)
from tools.query_handler import detect_intent

def run_banking_crew(username: str, question: str) -> dict:
    """
    Orchestrates the security check, intent classification, agent execution, 
    fraud checks, and voice formatting.
    
    Returns:
        dict: {
            "text": "Detailed response to display in UI",
            "voice": "Short speech-friendly translation text",
            "intent": "Detected intent string"
        }
    """
    # 1. SECURITY AGENT CHECK
    try:
        security_crew = Crew(
            agents=[security_agent],
            tasks=[create_security_task(logged_in_user=username, target_user=username, question=question)],
            verbose=False
        )
        security_decision = str(security_crew.kickoff()).strip().upper()
        if "DENIED" in security_decision:
            denied_msg = "Security Alert: Access denied. You are only authorized to access your own account details."
            return {
                "text": denied_msg,
                "voice": "Security Alert. Access denied.",
                "intent": "SECURITY_BLOCK"
            }
    except Exception as e:
        print(f"[Security Check Error]: {e}")
        # Keep app secure, if security check fails, deny access
        return {
            "text": "Security system error. Request denied.",
            "voice": "Security system error.",
            "intent": "SECURITY_BLOCK"
        }

    # 2. INTENT DETECTION AGENT
    detected_intent = "HELP"
    try:
        intent_crew = Crew(
            agents=[intent_agent],
            tasks=[create_intent_task(question)],
            verbose=False
        )
        res = str(intent_crew.kickoff()).strip().upper()
        # Fallback query handler validation
        valid_intents = ["BALANCE", "BANK_NAME", "ACCOUNT_NUMBER", "TRANSACTIONS", "SCHEME", "LOAN", "FD", "PROFILE", "HELP"]
        for intent in valid_intents:
            if intent in res:
                detected_intent = intent
                break
    except Exception as e:
        print(f"[Intent Agent Error]: {e}")
        # Fallback to direct Gemini prompt intent classifier
        detected_intent = detect_intent(question)

    print(f"\n[Crew Orchestrator] User: {username} | Question: {question} | Detected Intent: {detected_intent}")

    data_payload = ""
    agent_output = ""
    fraud_warning = ""

    # 3. ROUTE TO SPECIALIZED AGENTS
    if detected_intent == "BALANCE":
        balance = get_balance(username)
        data_payload = f"Current balance for user {username} is ₹{balance:.2f}."
        
        banking_crew = Crew(
            agents=[banking_agent],
            tasks=[create_banking_task(username, detected_intent, data_payload)],
            verbose=False
        )
        agent_output = str(banking_crew.kickoff())

    elif detected_intent == "BANK_NAME":
        bank_name = get_bank_name(username)
        data_payload = f"Bank name for user {username} is {bank_name}."
        
        banking_crew = Crew(
            agents=[banking_agent],
            tasks=[create_banking_task(username, detected_intent, data_payload)],
            verbose=False
        )
        agent_output = str(banking_crew.kickoff())

    elif detected_intent == "ACCOUNT_NUMBER":
        acc_num = get_account_number(username)
        data_payload = f"Account number for user {username} is {acc_num}."
        
        banking_crew = Crew(
            agents=[banking_agent],
            tasks=[create_banking_task(username, detected_intent, data_payload)],
            verbose=False
        )
        agent_output = str(banking_crew.kickoff())

    elif detected_intent == "TRANSACTIONS":
        txs = get_transactions(username)
        if txs:
            # tx: (transaction_type, amount, date, description, status)
            data_payload = f"Transaction statement for {username}:\n"
            for t in txs:
                data_payload += f"- {t[2]}: {t[0]} of ₹{t[1]:.2f} ({t[3]}) - Status: {t[4]}\n"
        else:
            data_payload = "No transactions found."
            
        banking_crew = Crew(
            agents=[banking_agent],
            tasks=[create_banking_task(username, detected_intent, data_payload)],
            verbose=False
        )
        agent_output = str(banking_crew.kickoff())

        # RUN FRAUD DETECTION AGENT
        try:
            fraud_crew = Crew(
                agents=[fraud_agent],
                tasks=[create_fraud_task(data_payload)],
                verbose=False
            )
            fraud_res = str(fraud_crew.kickoff())
            if "No suspicious activity detected" not in fraud_res and fraud_res.strip():
                fraud_warning = f"\n\n⚠️ **SECURITY WARNING (Fraud Detection)**:\n{fraud_res}"
        except Exception as fe:
            print(f"[Fraud Agent Error]: {fe}")

    elif detected_intent == "SCHEME":
        schemes = get_government_schemes()
        schemes_str = ""
        for s in schemes:
            schemes_str += f"Scheme: {s['name']}\nDescription: {s['description']}\nEligibility: {s['eligibility']}\nBenefits: {s['benefits']}\n\n"
            
        scheme_crew = Crew(
            agents=[scheme_agent],
            tasks=[create_scheme_task(question, schemes_str)],
            verbose=False
        )
        agent_output = str(scheme_crew.kickoff())

    elif detected_intent == "LOAN":
        loans = get_loan_details()
        loans_str = ""
        for l in loans:
            loans_str += f"Type: {l['type']} | Interest Rate: {l['interest_rate']}% | Max Limit: ₹{l['max_amount']} | Eligibility: {l['eligibility']}\nDescription: {l['description']}\n\n"
            
        loan_crew = Crew(
            agents=[loan_agent],
            tasks=[create_loan_task(question, loans_str)],
            verbose=False
        )
        agent_output = str(loan_crew.kickoff())

    elif detected_intent == "FD":
        fds = get_fd_rates()
        fds_str = ""
        for f in fds:
            fds_str += f"Tenure: {f['tenure']} | General Rate: {f['general_rate']}% | Senior Citizen Rate: {f['senior_rate']}%\n"
            
        fd_crew = Crew(
            agents=[fd_agent],
            tasks=[create_fd_task(question, fds_str)],
            verbose=False
        )
        agent_output = str(fd_crew.kickoff())

    elif detected_intent == "PROFILE":
        prof = get_profile(username)
        if prof:
            data_payload = f"Profile details:\nUsername: {prof['username']}\nEmail: {prof['email']}\nPhone: {prof['phone']}\nPreferred Language: {prof['language']}\nAccount Created: {prof['created_at']}"
        else:
            data_payload = "User profile not found."
            
        banking_crew = Crew(
            agents=[banking_agent],
            tasks=[create_banking_task(username, detected_intent, data_payload)],
            verbose=False
        )
        agent_output = str(banking_crew.kickoff())

    else:  # HELP intent
        agent_output = (
            f"Hello {username}! I am your AI Voice Banking Assistant. "
            "I can help you check your account **BALANCE**, check your **BANK_NAME**, retrieve your **ACCOUNT_NUMBER**, "
            "display your recent **TRANSACTIONS**, describe official Government **SCHEMES**, recommend a **LOAN**, "
            "provide Fixed Deposit (**FD**) interest rates, or display your **PROFILE** details.\n\n"
            "You can type your request or click the microphone button to ask via voice!"
        )

    # Combine response and append fraud warnings if any
    final_ui_text = agent_output.strip() + fraud_warning

    # 4. VOICE RESPONSE AGENT
    # Generate a brief spoken version of the UI text
    voice_friendly_text = final_ui_text
    try:
        voice_crew = Crew(
            agents=[voice_agent],
            tasks=[create_voice_task(final_ui_text)],
            verbose=False
        )
        voice_friendly_text = str(voice_crew.kickoff()).strip()
    except Exception as ve:
        print(f"[Voice Agent Error]: {ve}")
        # Clean up text manually as fallback
        voice_friendly_text = final_ui_text.replace("**", "").replace("*", "").replace("`", "").replace("⚠️", "")
        # Limit to 3 sentences
        sentences = voice_friendly_text.split(".")
        if len(sentences) > 3:
            voice_friendly_text = ".".join(sentences[:3]) + "."

    return {
        "text": final_ui_text,
        "voice": voice_friendly_text,
        "intent": detected_intent
    }