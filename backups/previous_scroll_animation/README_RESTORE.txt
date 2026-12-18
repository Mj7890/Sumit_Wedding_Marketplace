Backup of scroll animation and template files taken before applying the Kiddo-AI-inspired continuous canvas, frosted navbar glow, scroll-linked particle orb, and kinetic typography scroll choreography.

Files backed up:
- base.html.bak -> templates\base.html
- home.html.bak -> templates\core\home.html
- core_tests.py.bak -> core\tests.py

To restore the previous version, run from project root (i:\E_Commerce\Wedding_Card_Sumit):
  Copy-Item "backups\previous_scroll_animation\base.html.bak" "templates\base.html" -Force
  Copy-Item "backups\previous_scroll_animation\home.html.bak" "templates\core\home.html" -Force
  Copy-Item "backups\previous_scroll_animation\core_tests.py.bak" "core\tests.py" -Force
