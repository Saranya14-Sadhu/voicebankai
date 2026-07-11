from crewai import Task
from agents.loan_agent import loan_agent

def create_loan_task(question: str, loan_data: str) -> Task:
    return Task(
        description=f"""
        Analyze the customer's loan query:
        Question: "{question}"
        
        Available Loan Products and Interest Rates:
        {loan_data}
        
        Task:
        Provide a detailed and friendly loan recommendation. Outline the interest rate, eligibility, and the maximum borrowing limit for the recommended loan.
        """,
        expected_output="A structured loan recommendation.",
        agent=loan_agent
    )
