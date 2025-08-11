"""High-level review logic. Fetch diffs, construct prompts, call Groq, post comments."""
import os, json, time
from github import Github
from app.groq_client import groq_review
from app.prompts import build_review_prompt
from app.diff_utils import compute_patch_positions
from app.agents import run_agents
from app.rag import load_rag_context

EXCLUDE_PATTERNS = os.getenv('EXCLUDE_PATHS', '.github,node_modules,dist,docs').split(',')

def _gather_changed_files(pr):
    changed = []
    for f in pr.get_files():
        changed.append({'filename': f.filename, 'patch': f.patch or '', 'status': f.status})
    return changed

def review_pr(owner: str, repo_name: str, pr_number: int, github_token: str, groq_api_key: str, groq_model: str):
    gh = Github(github_token, per_page=100)
    repo = gh.get_repo(f"{owner}/{repo_name}")
    pr = repo.get_pull(pr_number)

    files = _gather_changed_files(pr)
    diffs_for_model = []
    for f in files:
        filename = f['filename']
        patch = f['patch']
        if not patch:
            continue
        if any(excl.strip() and excl in filename for excl in EXCLUDE_PATTERNS):
            continue
        if len(patch) > 30000:
            patch = patch[:30000] + '\n...TRUNCATED...\n'
        diffs_for_model.append({'filename': filename, 'patch': patch})

    if not diffs_for_model:
        pr.create_issue_comment('Groq PR Reviewer: No textual diffs to review.')
        return {'commented': False, 'reason': 'no_diffs'}

    # Load RAG context
    rag_context = load_rag_context(repo, ['README.md','CONTRIBUTING.md','CODE_OF_CONDUCT.md'])

    # Build prompt
    prompt = build_review_prompt(pr.title or '', pr.body or '', diffs_for_model, rag_context)

    # Call Groq via agents (multi-agent orchestration)
    aggregated_prompt = prompt  # agents will further split if needed
    raw = groq_review(aggregated_prompt, groq_api_key, groq_model)

    # Try to parse JSON
    parsed = None
    if isinstance(raw, dict):
        parsed = raw
    else:
        try:
            parsed = json.loads(raw)
        except Exception:
            # fallback: ask model again for JSON (not implemented here)
            parsed = {'summary': str(raw)}

    summary = parsed.get('summary') if isinstance(parsed, dict) else str(parsed)
    header = f"**Groq PR Review Summary**\n\n**Files reviewed:** {len(diffs_for_model)}\n\n"
    pr.create_issue_comment(header + (summary or 'No summary produced.'))

    # If model returned findings with file/line, post inline comments using position mapping
    findings = parsed.get('findings') if isinstance(parsed, dict) else None
    if findings and isinstance(findings, list):
        for item in findings:
            file = item.get('file')
            line = item.get('line')
            comment = item.get('comment') or item.get('suggestion') or item.get('explanation', 'See note.')
            # Compute position in diff
            for f in diffs_for_model:
                if f['filename'] == file:
                    try:
                        positions = compute_patch_positions(f['patch'])
                        # find nearest position for given line (approximate)
                        pos = positions.get(line) or positions.get(str(line))
                        if pos:
                            pr.create_review_comment(comment, f['filename'], pos)
                        else:
                            pr.create_issue_comment(f"**{file}:{line}**\n{comment}")
                    except Exception as e:
                        pr.create_issue_comment(f"**{file}:{line}**\n{comment}")
    return {'commented': True, 'summary': summary}
