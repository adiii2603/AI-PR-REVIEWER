import os, requests, json, time
from typing import Any

# Default Groq Chat Completions endpoint compatible with OpenAI Chat API path used by Groq
GROQ_API_BASE = os.getenv('GROQ_API_BASE', 'https://api.groq.com/openai')  # could be overridden by env

def groq_review(prompt: str, api_key: str, model: str) -> Any:
    """Call Groq chat completions and return parsed response or raw text."""
    url = f"{GROQ_API_BASE}/v1/chat/completions"
    headers = {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'}
    payload = {
        'model': model,
        'messages': [
            {'role':'system','content':'You are a senior code reviewer. Answer in strict JSON as described.'},
            {'role':'user','content': prompt}
        ],
        'max_tokens': 1500,
        'temperature': 0.0
    }
    for attempt in range(3):
        r = requests.post(url, headers=headers, json=payload, timeout=120)
        if r.status_code == 429:
            wait = 2 ** attempt
            time.sleep(wait)
            continue
        r.raise_for_status()
        data = r.json()
        # try to extract text
        text = None
        if isinstance(data, dict):
            # typical OpenAI-compatible response: choices[0].message.content
            choices = data.get('choices')
            if choices and len(choices) > 0:
                text = choices[0].get('message', {}).get('content')
            # Groq may return different shapes; try data.output
            if text is None and 'output' in data and isinstance(data['output'], list) and data['output']:
                text = data['output'][0].get('content') or data['output'][0].get('text')
        if text is None:
            text = json.dumps(data)
        # try parse json
        try:
            return json.loads(text)
        except Exception:
            return text
    raise RuntimeError('Groq API failed after retries')
