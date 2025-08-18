#!/usr/bin/env python3
import os, sys, json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.review import review_pr

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--pr', type=int, required=True)
    args = parser.parse_args()
    pr_number = args.pr

    owner = os.getenv('REPO_OWNER')
    repo = os.getenv('REPO_NAME')
    token = os.getenv('GITHUB_TOKEN')
    groq_key = os.getenv('GROQ_API_KEY')
    model = os.getenv('GROQ_MODEL', 'llama3-groq-70b-8192-tool-use-preview')

    if not all([owner, repo, token, groq_key]):
        print('Missing environment variables. Exiting. Set REPO_OWNER, REPO_NAME, GITHUB_TOKEN, GROQ_API_KEY.')
        sys.exit(1)

    result = review_pr(owner, repo, pr_number, token, groq_key, model)
    print(json.dumps(result, indent=2))
