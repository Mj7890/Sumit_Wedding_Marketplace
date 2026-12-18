import os, re

files = [os.path.join(r, f) for r, d, fs in os.walk('templates') for f in fs if f.endswith('.html')]

print("=== CHECKING FOR LIGHT MODE INVISIBLE TEXT (WHITE TEXT ON LIGHT BACKGROUND) ===")
for p in files:
    with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
        lines = fp.readlines()
    for idx, line in enumerate(lines):
        # Look for white or near-white color declarations
        if re.search(r'color:\s*(#fff\b|#ffffff\b|white\b|rgba\(255,\s*255,\s*255|#f[a-f0-9]{5})', line, re.I):
            # Exclude lines that explicitly have a dark background or dark gradient
            if not re.search(r'background(-color)?:\s*(#1[0-9a-f]{5}|#0[0-9a-f]{5}|#2[0-9a-f]{5}|#3[0-9a-f]{5}|#4[0-9a-f]{5}|radial-gradient|linear-gradient|var\(--crimson|var\(--deep|var\(--primary|rgba\(0|rgba\(2[0-9]|rgba\(3[0-9]|rgba\(4[0-9])', line, re.I):
                print(f"{p}:{idx+1}: {line.strip()[:100]}")
