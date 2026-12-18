# Arts By Graphic — Wedding Card Marketplace & Digital Video Studio

Full-stack Django marketplace for royal wedding stationery (with 3D folio preview, live customization, cart, checkout, and Dhananjay Printer order workflows) plus an integrated **9:16 Digital Video Invitation Studio** featuring YuNet AI face recognition, landmark-aligned face swapping, CIE Lab skin-tone matching, procedural character motion, and festive particle dynamics.

## Project Directory Layout

```text
Wedding_Card_Sumit/
├── .github/workflows/       # CI/CD automation (ci-cd.yml)
├── wedding_marketplace/     # Django project settings, root URLs, WSGI
├── core/                    # Shared storefront pages (home, about, contact, design system, 403/404)
├── accounts/                # User auth, 3-step EmailOTP registration & customer dashboard
├── cards/                   # Physical wedding card catalog, reviews, customization & scraper
├── orders/                  # Cart, checkout, batch validation (100+ qty) & printer card orders
├── payments/                # Payment transactions ledger & HD digital video unlock settlement
├── digital_videos/          # 9:16 Video Studio, AI choreography, YuNet face swap, motion & RSVP
│   ├── management/commands/ # seed_video_templates, seed_free_video_templates, sync_video_templates
│   └── services/            # AI choreographer, face recognition/swapper, motion, particles & video engine
├── templates/               # Modular HTML templates (core/, accounts/, cards/, orders/, payments/, digital_videos/, registration/)
├── static/                  # Static branding assets (logo.png)
├── staticfiles/             # Collected static output (WhiteNoise)
├── media/                   # User uploads, portraits, character rigs, templates, rendered MP4s
├── docs/                    # Architecture, HLD, LLD, BRD, SRS, UX Design, CI/CD & flowcharts/
├── scripts/                 # Organized utility scripts (checks/, setup/, verify/)
├── resources/               # Raw offline design templates & backup archives
├── manage.py
├── requirements.txt
└── README.md
```

## Quick Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_cards
python manage.py seed_video_templates
python manage.py seed_free_video_templates
python manage.py createsuperuser
python manage.py runserver
```

Visit `http://127.0.0.1:8000`

## Documentation

See the [Documentation Hub](docs/INDEX.md) for:
- [System Architecture](docs/ARCHITECTURE.md)
- [High-Level Design (HLD)](docs/HLD.md)
- [Low-Level Design (LLD)](docs/LLD.md)
- [UI/UX Design System Guide](docs/UX_Design.md)
- [Video Invitation Architecture](docs/VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md)
- [CI/CD Pipeline Guide](docs/CI_CD_PIPELINE_GUIDE.md)

## Key URLs

| URL | Description |
|-----|-------------|
| `/` | Homepage with 3D carousel + featured collections |
| `/marketplace/` | Browse & filter physical wedding cards |
| `/videos/` | Digital Video Invitation catalog (free & premium templates) |
| `/video-studio/<slug>/` | Interactive 9:16 Digital Video Studio with AI face swap |
| `/card/<slug>/` | Card detail + 3D preview |
| `/card/<slug>/customize/` | Live 2D card customizer → cart |
| `/design-system/` | Interactive 10-style UI/UX showcase |
| `/printer-card/` | Bride or Groom card form (Dhananjay Printer) |
| `/admin/` | Django admin panel |
