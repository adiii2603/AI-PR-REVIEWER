from github import Github

def load_rag_context(repo, paths):
    """Fetch files from repo if they exist and concatenate them."""
    parts = []
    for p in paths:
        try:
            contents = repo.get_contents(p)
            parts.append(contents.decoded_content.decode('utf-8'))
        except Exception:
            continue
    return '\n\n'.join(parts)
