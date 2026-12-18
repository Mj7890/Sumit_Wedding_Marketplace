# High-Level Design (HLD) Document — Arts By Graphic
## Royal Wedding Stationery, 3D Folios & Video Invitations Ecosystem

**System Name:** Arts By Graphic (Vows & Blooms Atelier)  
**Version:** 2.0.0  
**Framework:** Django 4.2+ (Python 3.8+), Three.js WebGL, SQLite3 / PostgreSQL  
**Target Audience:** Architects, Software Engineers, Product Managers, QA Engineers, Print Operators  

---

## 1. System Goals & Architecture Overview

### 1.1 Context & Problem Statement
In the wedding stationery industry, couples and families face a divided marketplace:
1. **Static E-Commerce**: Traditional digital stationery websites lack tactile, interactive depth. Customers cannot assess how physical folios open, fold, and reflect metallic gold foil under realistic lighting.
2. **Disconnected Video Invitations**: Smartphone video invites are typically ordered through separate freelance editors with slow turnarounds, manual revisions, and no live preview.
3. **Complex Indian Print Logistics**: Traditional print shops (such as Dhananjay Printers) struggle with handwritten ritual orders in Hindi (Devanagari script), leading to misspelling of family elders, lineage, Gotras, and ceremony schedules.

### 1.2 System Purpose & Architectural Solution
The **Arts By Graphic** platform delivers a unified hybrid commerce architecture:
1. **Interactive 3D WebGL Folio Engine**: Real-time bi-fold wedding invitation cards using Three.js with reciprocal royal velvet crimson paper, 24K hot-stamped gold foil embossing, and realistic hinge physics.
2. **Modern 3D Luxury Invitation Carousel**: Multi-category card showcase with smooth perspective transformations, 180° flip hints, and instant modal previews.
3. **9:16 Vertical Video Invitation Studio**: Real-time multi-scene timeline customization, music preview, and AI caricature face-swap integration.
4. **Dhananjay Printer Order System**: Bilingual matrimonial printing workflow capturing Bride/Groom lineage, Gotra, and ritual timelines into print-ready templates.
5. **Multi-Technique Web Scraper Service**: Continuous catalog enrichment via BeautifulSoup DOM scraping, Wikimedia Commons Action REST API, and search engine integration.
6. **Instant Quote & Bespoke Atelier Consultation**: Rapid customer quote generation via asynchronous web forms and WhatsApp direct routing.

---

## 2. System Architecture & Block Diagram

```mermaid
flowchart TD
    subgraph ClientTier["Client Tier (Browser & Mobile Devices)"]
        UI_Theme["White Auramorphic & Dark Luxury Engine"]
        ThreeJS["Three.js WebGL 3D Folio Engine"]
        M3D_Carousel["Modern 3D Luxury Card Carousel"]
        Video_Studio["9:16 Vertical Video Studio & Canvas"]
        Printer_UI["Dhananjay Bilingual Matrimonial Form"]
        Quote_UI["Instant Quote & Consultation Form"]
    end

    subgraph AppTier["Application Tier (Django 4.2+ MVC/MVT)"]
        View_Layer["Django Views & URL Routing"]
        Auth_Engine["3-Step Email OTP Auth Engine"]
        Customizer["Real-Time Customization Engine"]
        Scraper_Service["WeddingCardScraper Service (BS4 + API)"]
        Video_Engine["VideoInvitationEngine & Face Cutout"]
        Order_Manager["Commercial Cart & Order State Machine"]
    end

    subgraph DataTier["Data & Storage Tier"]
        DB[(Relational DB: SQLite / PostgreSQL)]
        Media_Store["Media Storage (card_images, videos, face_cutouts)"]
        Static_Store["Static Assets (CSS, JS, Fonts, Three.js)"]
    end

    subgraph ExternalServices["External Integration Tier"]
        Mailbuster["Email Service / Mailbuster API"]
        Wikimedia_API["Wikimedia Commons Action REST API"]
        Google_Maps["Google Maps Navigation Links"]
        Video_Engine["Native Video Rendering Engine (Pillow / FFmpeg)"]
    end

    ClientTier -->|HTTPS / DTL / JSON| AppTier
    AppTier -->|ORM Queries| DB
    AppTier -->|File I/O| Media_Store
    AppTier -->|Static Delivery| Static_Store
    AppTier -->|REST API Calls| ExternalServices
```

---

## 3. High-Level Functional Modules

### Module 1: Interactive 3D WebGL Bi-Fold Folio Engine
* **Hinge Kinematics**: Left cover leaf pivots smoothly around the spine hinge at `x = 0` to `-168°` on click, exposing inside ceremony details while smoothly re-centering the openfolio.
* **Reciprocal Contrast System**: Procedural 1024×1440 canvas textures rendered in deep royal velvet crimson (`#5f0823` to `#1e010a`) and 24K hot-stamped gold foil (`#ffd700`) to guarantee high contrast against the white website background.
* **Orbit & Lighting Dynamics**: Key, fill, and gold specular point lights coupled with mouse drag and touch orientation controls.

### Module 2: Modern 3D Card Carousel
* **3D Cylindrical Track**: Math-driven 3D placement (`translateZ`, `rotateY`, `scale`) for up to 10 active featured cards.
* **Category Filtering**: Instant filtration across `Royal Luxury`, `Floral Garden`, `Traditional Indian`, `Minimalist`, and `Royal Palace` collections via compound keyword matching.
* **Physical Envelope Detailing**: Envelope flap with 3D wax seal badges (`卐`, `🌸`, `👑`), 350 GSM tags, and 180° interior leaf flipping.

### Module 3: Digital Video Invitation Studio & AI Face-Swap
* **9:16 Vertical Story Format**: High-definition vertical video templates engineered for WhatsApp and Instagram.
* **Multi-Layer Customization**: Personalized Bride/Groom typography, event timings, and background instrumental tracks.
* **AI Caricature Injection**: Upload couple portraits, isolate transparent face cutouts, and position them onto caricature body coordinates defined in template JSON graphs.

### Module 4: Guest RSVP API Service
* **Real-Time RSVP API (`/api/rsvp/`)**: Accepts JSON and form-encoded submissions, validates party sizes (1–10), and logs guest attendance into `GuestRSVP`.

### Module 5: Traditional Dhananjay Printer Form
* **Bilingual Matrimonial Form**: Captures Bride & Groom lineage, Nanihal, Gotra, Lagna, Bhat, Barat, Pheras, and Preetibhoj.
* **Print-Ready CSS Output**: Formats submissions into standardized print shop proof layouts ready for physical offset printing.

### Module 6: Multi-Technique Scraper & Catalog Extractor
* **BeautifulSoup DOM Parsing**: Scrapes public stationery galleries, extracts `<img>` attributes, sanitizes titles, and downloads artwork.
* **Wikimedia Commons REST API**: Executes generator searches for high-res Indian wedding invitation imagery with metadata extraction.
* **Automated Django Sync**: Automatically converts images to RGB JPEG via PIL and updates `WeddingCard` records with realistic pricing and categories.

### Module 7: Instant Quote & Bespoke Atelier Consultation Engine
* **Multi-Channel Engagement**: Captures leads via floating navigation WhatsApp pills, Section J Instant Quote forms (`#instantQuoteForm`), and standalone `/contact/` portal.
* **Asynchronous Dual-Mode Submission**: Supports AJAX JSON endpoints (`/contact/`) with client-side feedback and native HTTP POST fallback.
* **Automated Atelier Dispatch**: Assembles formatted lead summaries (name, phone, email, wedding date, invitation type, estimated quantity, special requirements) and transmits to studio operations.

---

## 4. End-to-End Sequence Diagrams

### 4.1 3D Folio Interaction & Video Studio Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User as Couple / Shopper
    participant Web as Browser UI
    participant Folio as Three.js 3D Engine
    participant Video as Video Engine
    participant Django as Django Backend
    participant DB as Database

    User->>Web: Opens Arts By Graphic Landing Page
    Web->>Folio: Initialize WebGL Scene & Procedural Canvas Textures
    Folio-->>Web: Render Closed Folio in Royal Velvet Crimson & 24K Gold
    User->>Folio: Click Card / Click "Open Card"
    Folio->>Folio: Animate Hinge Pivot to -168° & Re-center
    Folio-->>User: Display Ganesha Shlok, Couple Names & Ceremony Program

    User->>Web: Navigate to Video Invitations Gallery
    Web->>Django: GET /videos/
    Django->>DB: Query VideoTemplate.objects.filter(is_active=True)
    DB-->>Django: Return Video Templates
    Django-->>Web: Render 9:16 Video Grid
    User->>Web: Click "Edit Video"
    Web->>Video: Open Video Studio (Text Layers & Music)
    User->>Video: Upload Couple Photo for Face Swap
    Video->>Django: POST /videos/customize/<id>/ (Face cutouts + Scene Text)
    Django->>DB: Save VideoProject (Status: draft / processing)
    Django-->>Web: Return Success & Preview Coordinates
```

### 4.2 Bento RSVP Submission Flow

```mermaid
sequenceDiagram
    autonumber
    actor Guest as Wedding Guest
    participant Bento as Bento Itinerary UI
    participant API as /api/rsvp/submit/
    participant DB as SQLite / PostgreSQL

    Guest->>Bento: View Wedding Schedule & Countdown
    Guest->>Bento: Click "RSVP Now" & Fill Attendance Form
    Bento->>API: POST /api/rsvp/submit/ (Name, Phone, Status, Party Size, Events)
    API->>API: Validate Name & Clamp Party Size (1 to 10)
    API->>DB: GuestRSVP.objects.create(...)
    DB-->>API: Saved RSVP Record (ID, Timestamp)
    API-->>Bento: 200 OK (Status: success, Message: "Thank you for celebrating with us!")
    Bento-->>Guest: Display Confirmation Card & Add to Calendar Prompt
```

### 4.3 Instant Quote & Consultation Lead Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Shopper as Couple / Family Shopper
    participant UI as Browser (Landing / Nav)
    participant WA as WhatsApp API / Web
    participant Server as Django /contact/ View
    participant Email as Studio Mail Relay

    alt WhatsApp Direct Consultation
        Shopper->>UI: Click "💬 Get a Quote (WhatsApp)" Pill
        UI->>WA: Open https://wa.me/919312666004?text=...
        WA-->>Shopper: Pre-populated Consultation Chat Initiated
    else Asynchronous Web Quote Request
        Shopper->>UI: Fill Instant Quote Form (Name, Phone, Qty, Type, Message)
        Shopper->>UI: Click "Submit Quote Request"
        UI->>Server: POST /contact/ (AJAX FormData + CSRF)
        Server->>Server: Validate Name, Phone, and Message
        Server->>Email: Dispatch Structured Lead Summary
        Server-->>UI: 200 OK (JSON: success=true, message="Thank you...")
        UI-->>Shopper: Render Green Success Toast (Guaranteed 24h SLA)
    end
```

---

## 5. Technology Stack Summary

| Layer | Component | Technology Selected | Justification |
| :--- | :--- | :--- | :--- |
| **Frontend 3D** | Interactive Folio | Three.js (r128 WebGL) | High-performance 60fps 3D canvas rendering without external plugins. |
| **Frontend Styling** | Auramorphic Theme | CSS3 Custom Properties, Backdrop-Filter | Lightweight zero-dependency theme engine with instant anti-FOUT toggle. |
| **Backend Framework** | Web Server & ORM | Django 4.2+ (Python 3.8+) | Robust monolithic MVT architecture with integrated security, ORM, and admin. |
| **Image Processing** | Pillow (PIL) | Python Pillow 10.0+ | Fast server-side image resizing, color space conversion (RGB), and format optimization. |
| **Web Scraping** | Parser & HTTP | Requests, BeautifulSoup4 (bs4) | Flexible HTML DOM scraping and REST API consumption with custom user-agents. |
| **Database** | Primary Relational DB | SQLite3 (Dev) / PostgreSQL (Prod) | ACID compliance, relational integrity across 12 models. |

---

## 6. Route & Endpoint Directory

| Route URL | View Handler | Template | Functional Scope |
| :--- | :--- | :--- | :--- |
| `/` | `cards.views.home` | `cards/home.html` | Hero 3D Folio, Modern 3D Carousel, Video Gallery, Process, Testimonials. |
| `/marketplace/` | `cards.views.marketplace` | `cards/marketplace.html` | Full catalog, cultural category filters, palette sorting, search. |
| `/card/<slug>/` | `cards.views.card_detail` | `cards/card_detail.html` | Card product page, reviews, zoom visualizer, specs. |
| `/card/<slug>/customize/` | `cards.views.customize_card` | `cards/customize_card.html` | WYSIWYG stationery customizer, live text/font/motif editor. |
| `/videos/` | `cards.views.video_catalog` | `cards/video_catalog.html` | 9:16 vertical video invitation catalog & category filters. |
| `/videos/studio/<video_id>/` | `cards.views.video_studio` | `cards/video_studio.html` | Multi-scene video editor, music selection, face-swap upload. |
| `/api/rsvp/` | `cards.views.api_submit_rsvp` | N/A (JSON API) | Real-time guest RSVP submission endpoint. |
| `/printer-card/` | `cards.views.printer_card_form` | `cards/printer_card_form.html` | Dhananjay traditional bilingual Hindi matrimonial print form. |
| `/printer-card/success/<pk>/` | `cards.views.printer_card_success` | `cards/printer_card_success.html` | Print-ready receipt and formatted proof view. |
| `/contact/` | `cards.views.contact` | `cards/contact.html` | Standalone contact page & AJAX Instant Quote backend endpoint. |
