Backup created before refactoring animations to pure Card-First Parallax Scrolling, Hero 3D card scroll-open & rotation, and clean section reveal/fade (with background/particle/wave animations removed).

Files backed up:
- base.html.bak -> templates\base.html
- home.html.bak -> templates\core\home.html
- core_tests.py.bak -> core\tests.py

To restore from project root (i:\E_Commerce\Wedding_Card_Sumit):
  Copy-Item "backups\parallax_card_focus\base.html.bak" "templates\base.html" -Force
  Copy-Item "backups\parallax_card_focus\home.html.bak" "templates\core\home.html" -Force
  Copy-Item "backups\parallax_card_focus\core_tests.py.bak" "core\tests.py" -Force
