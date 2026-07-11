from crewai import Task
from agents.scheme_agent import scheme_agent

def create_scheme_task(question: str, schemes_data: str) -> Task:
    """
    Creates a government scheme inquiry task with data injected from the database.
    """
    return Task(
        description=f"""
        Answer the following question about Indian Government banking and financial inclusion schemes.
        
        Question:
        "{question}"
        
        Official Schemes Data in Database:
        {schemes_data}
        
        Task:
        Explain the details, eligibility, and benefits of the relevant scheme based strictly on the database information. Keep the response clean and helpful.
        """,
        expected_output="A clean explanation of the government scheme from database records.",
        agent=scheme_agent
    )