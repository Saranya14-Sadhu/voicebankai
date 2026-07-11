from crewai import Task
from agents.fd_agent import fd_agent

def create_fd_task(question: str, fd_data: str) -> Task:
    return Task(
        description=f"""
        Analyze the customer's FD query:
        Question: "{question}"
        
        Available FD Interest Rates and Tenures:
        {fd_data}
        
        Task:
        Provide a clear breakdown of the interest rates (general and senior citizen) for the requested tenure. Be polite and accurate.
        """,
        expected_output="A breakdown of Fixed Deposit rates and tenures.",
        agent=fd_agent
    )
