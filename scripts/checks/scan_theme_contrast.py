import os, re

files = [os.path.join(r, f) for r, d, fs in os.walk('templates') for f in fs if f.endswith('.html')]

print("=== CHECKING FOR HARDCODED CONTRAST ISSUES ===")

# 1. Look for inline styles with color: #fff or color: white on elements that might not have a dark background
for p in files:
    with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
        lines = fp.readlines()
    for idx, line in enumerate(lines):
        # Check inputs / textareas / selects
        if any(tag in line for tag in ['<input', '<textarea', '<select']):
            if 'color:' not in line and 'class=' in line:
                pass # checked by CSS
        
        # Check for white text without explicit dark background
        if re.search(r'color:\s*(#fff|#ffffff|white)\b', line, re.I):
            if not re.search(r'background(-color)?:\s*(#[0-9a-f]{3,6}|linear-gradient|radial-gradient|rgba?\([^)]+\)|var\(--crimson|var\(--deep)', line, re.I):
                # could be an issue if parent background is light
                if any(k in line for k in ['style=', '<span', '<p', '<div', '<h1', '<h2', '<h3', '<h4', '<a', '<label']):
                    print(f"{p}:{idx+1} [White text maybe without dark bg]: {line.strip()[:100]}")

        # Check for black/dark text without explicit light background
        if re.search(r'color:\s*(#000|#000000|#111|#111111|#222|black)\b', line, re.I):
            if not re.search(r'background(-color)?:\s*(#[0-9a-f]{3,6}|linear-gradient|radial-gradient|white|var\(--bg)', line, re.I):
                print(f"{p}:{idx+1} [Dark text maybe without light bg]: {line.strip()[:100]}")
