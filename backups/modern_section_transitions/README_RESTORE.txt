Backup created before implementing modern continuous scroll-driven section transitions (curtain/stack scale + rounded corners, wavy morphing SVG seam dividers, data-speed parallax, spring staggered entrances, and magnetic CTAs).

Files backed up:
- base.html.bak -> templates\base.html
- home.html.bak -> templates\core\home.html
- core_tests.py.bak -> core\tests.py

To restore from project root (i:\E_Commerce\Wedding_Card_Sumit):
  Copy-Item "backups\modern_section_transitions\base.html.bak" "templates\base.html" -Force
  Copy-Item "backups\modern_section_transitions\home.html.bak" "templates\core\home.html" -Force
  Copy-Item "backups\modern_section_transitions\core_tests.py.bak" "core\tests.py" -Force
