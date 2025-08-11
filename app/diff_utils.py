import re

def compute_patch_positions(patch_text):
    """Parse a unified diff patch and return a mapping of destination line numbers to diff position indices.
    This is an approximation: GitHub 'position' is 1-based index of the hunk lines in the diff. We compute a simple mapping.
    Returns: dict mapping line number (int or str) -> position (int)
    """
    positions = {}
    pos = 1
    src_line = None
    dst_line = None
    for line in patch_text.splitlines():
        if line.startswith('@@'):
            # @@ -a,b +c,d @@
            m = re.search(r'\+([0-9]+)(?:,([0-9]+))?', line)
            if m:
                dst_line = int(m.group(1))
                # start counting from dst_line for added/unchanged lines
        else:
            if line.startswith('+'):
                positions[dst_line] = pos
                dst_line += 1
                pos += 1
            elif line.startswith('-'):
                # removed line counts in pos but does not increment dst_line
                pos += 1
            else:
                # context line
                positions[dst_line] = pos
                dst_line += 1
                pos += 1
    return positions
