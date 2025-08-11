from fastapi import FastAPI, Request, Header, HTTPException
import os
from app.review import review_pr

app = FastAPI(title='Groq PR Reviewer')

@app.post('/webhook')
async def webhook(request: Request, x_github_event: str = Header(None)):
    payload = await request.json()
    if x_github_event == 'pull_request':
        action = payload.get('action')
        if action in ('opened', 'synchronize', 'reopened'):
            pr = payload.get('pull_request', {})
            pr_number = pr.get('number')
            repo = payload.get('repository', {})
            owner = repo.get('owner', {}).get('login')
            name = repo.get('name')
            token = os.getenv('GITHUB_TOKEN')
            groq_key = os.getenv('GROQ_API_KEY')
            model = os.getenv('GROQ_MODEL')
            if not all([owner, name, token, groq_key]):
                raise HTTPException(status_code=500, detail='missing env')
            result = review_pr(owner, name, pr_number, token, groq_key, model)
            return {'status': 'ok', 'result': result}
    return {'status': 'ignored'}
