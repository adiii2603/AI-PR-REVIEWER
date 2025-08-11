import json
REVIEW_TEMPLATE = '''You are a senior code reviewer. You will be given a PR title, body, repo context docs, and a list of file diffs.

Task:
- Produce a concise summary (2-6 bullet points) of the PR's risks, quality, and correctness.
- Produce a prioritized array of findings. Each finding must include: title, file (path), line (approx number), and comment (suggested change).
- Output MUST be valid JSON with keys: "summary" (string), "findings" (array of objects: {"title","file","line","comment"}).

PR_TITLE: """{title}"""
PR_BODY: """{body}"""

RAG_CONTEXT: """{rag}"""

FILES:
{files_json}

Return only the JSON object.
'''

def build_review_prompt(title: str, body: str, diffs: list, rag_context: str = '') -> str:
    files_json = json.dumps(diffs, indent=2)
    return REVIEW_TEMPLATE.format(title=title.replace('"','\\"'), body=body.replace('"','\\"'), files_json=files_json, rag=rag_context.replace('"','\\"'))
