from crewai import Agent
from config.llm import llm

fraud_agent = Agent(
    role="Fraud Detection Agent",
    goal="""
    Analyze customer transactions for any suspicious activity
    and issue clear, helpful security warnings if abnormalities are found.
    """,
    backstory="""
    You are a meticulous Bank Risk and Cyber-Security Inspector.
    You scrutinize transaction histories to protect customers from cyber fraud,
    unauthorized ATM withdrawals, and suspicious external transfers.
    """,
    llm=llm,
    verbose=True
)
