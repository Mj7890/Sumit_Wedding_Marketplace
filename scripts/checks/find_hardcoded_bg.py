import os, re

files = [os.path.join(r, f) for r, d, fs in os.walk('templates') for f in fs if f.endswith('.html')]

print("=== CHECKING FOR HARDCODED WHITE BACKGROUNDS ===")
for p in files:
    with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
        lines = fp.readlines()
    for idx, line in enumerate(lines):
        if re.search(r'background:\s*(white|#fff|#ffffff)\b', line, re.I):
            # If not explicitly setting color to a dark value
            if not re.search(r'color:\s*(#1[0-9a-f]{5}|#0[0-9a-f]{5}|#2[0-9a-f]{5}|#3[0-9a-f]{5}|black)\b', line, re.I):
                print(f"{p}:{idx+1}: {line.strip()[:100]}")
