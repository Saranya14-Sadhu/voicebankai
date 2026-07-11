from crewai import Task
from agents.fraud_agent import fraud_agent

def create_fraud_task(transactions_data: str) -> Task:
    return Task(
        description=f"""
        Analyze the following transactions data:
        {transactions_data}
        
        Task:
        Check if any transaction is marked as 'Suspicious' or displays unusual patterns (e.g. abnormally high amounts, unauthorized locations).
        If there are suspicious transactions, explain them clearly and warn the customer to secure their account.
        If all transactions are Normal, output: "No suspicious activity detected."
        """,
        expected_output="A fraud security assessment or warning.",
        agent=fraud_agent
    )
