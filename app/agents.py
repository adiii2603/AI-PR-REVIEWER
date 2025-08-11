"""Simple multi-agent orchestration.
For this implementation we call the same model with different role instructions.
"""
from app.groq_client import groq_review

def run_agents(prompt, api_key, model):
    # Linter agent prompt
    linter_prompt = 'LINTER AGENT: Analyze for style issues. Return JSON array of findings.' + prompt
    security_prompt = 'SECURITY AGENT: Analyze for security, secrets, and dangerous patterns. Return JSON array of findings.' + prompt
    senior_prompt = 'AGGREGATOR: Merge linter+security findings and produce final JSON output with summary and findings.' + prompt
    # For brevity, just call the main model once in this repo.
    # Advanced multi-call orchestration can be added later.
    return groq_review(prompt, api_key, model)
