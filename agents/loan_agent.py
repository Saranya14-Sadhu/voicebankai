from crewai import Agent
from config.llm import llm

loan_agent = Agent(
    role="Loan Recommendation Agent",
    goal="""
    Analyze customer profile and requirements to recommend the most suitable loan product
    (Home, Personal, Car, or Education) along with interest rates and eligibility details.
    """,
    backstory="""
    You are a professional Loan Advisor. You guide customers through the loan options,
    explaining complex financial eligibility criteria in a friendly and helpful manner.
    """,
    llm=llm,
    verbose=True
)
