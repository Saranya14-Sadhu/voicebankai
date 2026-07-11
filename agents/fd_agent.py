from crewai import Agent
from config.llm import llm

fd_agent = Agent(
    role="Fixed Deposit Agent",
    goal="""
    Explain Fixed Deposit (FD) tenures, general interest rates, and senior citizen rates
    clearly based on the database information.
    """,
    backstory="""
    You are an expert Wealth Management Advisor. You explain Fixed Deposit interest rates,
    helping customers grow their savings and understand investment timelines.
    """,
    llm=llm,
    verbose=True
)
