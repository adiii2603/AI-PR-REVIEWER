# groq-pr-reviewer

Automated GitHub Pull Request reviewer using Groq Llama-3 models. Built with FastAPI, designed to run inside GitHub Actions. Produces inline comments, PR summary, and actionable suggestions.

This repo includes:
- FastAPI server for webhook testing and local runs
- GitHub Actions workflow to run reviews on PR open/synchronize
- Groq client (Chat Completions)
- Diff-to-position mapping for inline comments
- RAG loader (README/CONTRIBUTING/CODE_OF_CONDUCT)
- Multi-agent orchestration: linter, security, aggregator
- Makefile + release tooling

See `.env.example` for environment variables.

Quick local test:
```bash
pip install -r requirements.txt
export GROQ_API_KEY=xxx
export GITHUB_TOKEN=ghp_xxx
uvicorn app.main:app --reload
```

Run the runner (as used in Actions):
```bash
python tools/runner.py --pr 1
```
Testing PR reviewer workflow.
