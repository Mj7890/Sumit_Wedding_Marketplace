# Software Requirements Specification (SRS)
## Including Functional Requirements Document (FRD) & Non-Functional Requirements (NFRs)

**System Name:** Arts By Graphic (Vows & Blooms Atelier)  
**Document Version:** 2.0.0  
**Framework:** Django 4.2+ (Python 3.8+), Three.js WebGL, SQLite3 / PostgreSQL  
**Author:** Senior Product Manager & Full-Stack Architecture Team  
**Status:** Approved & Implemented  

---

## 1. Introduction & System Purpose

### 1.1 Purpose
This Software Requirements Specification (SRS) document details the functional behavior, technical constraints, data contracts, and quality attributes for the **Arts By Graphic** digital wedding stationery and print orchestration platform. It merges the **Functional Requirements Document (FRD)** and the **Non-Functional Requirements (NFRs)** into a unified technical blueprint.

### 1.2 System Scope
The software system encompasses:
1. **Interactive 3D Three.js Bi-fold Folio Engine**: Real-time canvas procedural textures, reciprocal royal crimson & 24K gold foil rendering, hinge physics, and orbit controls.
2. **Modern 3D Luxury Invitation Carousel**: Multi-category card showcase with filter pills, flip interaction, and modal preview.
3. **9:16 Vertical Video Invitation Engine**: Video template sync, scene timeline editor, caricature face-cutout injection, and video project compilation.
4. **Dhananjay Printer Order Processing Module**: Bilingual traditional Hindi ritual print order form capturing family lineage, Gotra, ceremony schedules, and printing specs.
5. **Multi-Technique Web Scraper Service**: BeautifulSoup DOM parser, Wikimedia Commons Action REST API, and search engine scraper with anti-bot fallbacks.
6. **White Auramorphic & Dark Luxury Theme Engine**: Dual theme toggle, anti-FOUT initializers, and blooming Red Rose preloader with global JS hooks.
7. **E-Commerce & Authentication Subsystems**: Cart, multi-item checkout, order status lifecycle, review ratings, and 3-step Email OTP verification.
8. **Instant Quote & Bespoke Atelier Consultation**: Real-time asynchronous quote form and direct WhatsApp studio consultation.

---

## 2. Functional Requirements Document (FRD)

```mermaid
graph TD
    subgraph CorePlatform["Arts By Graphic Platform Core"]
        FR1["FR-01: Auramorphic Theme & Preloader"]
        FR2["FR-02: 3D Three.js Bi-Fold Folio"]
        FR3["FR-03: Modern 3D Carousel"]
        FR4["FR-04: Video Invitation Engine"]
        FR5["FR-05: AI Face-Swap & Caricature"]
        FR7["FR-07: Dhananjay Printer Order System"]
        FR8["FR-08: Multi-Technique Card Scraper"]
        FR9["FR-09: Resilient Email OTP Auth"]
        FR10["FR-10: Cart & Checkout Engine"]
        FR11["FR-11: Instant Quote Engine"]
    end
```

### FR-01: White Auramorphic Design System & Red Rose Preloader
* **FR-01.1**: The platform must default to a pristine **White Auramorphic** aesthetic featuring pure white, warm ivory, soft champagne, and blush accents with subtle inner highlights and translucent borders.
* **FR-01.2**: A floating theme toggle must allow instant switching between **White Auramorphic** and **Dark Luxury** modes without Flash of Unstyled Content (Anti-FOUT via inline execution script prior to body render).
* **FR-01.3**: An animated **Royal Blooming Red Rose Preloader** (`#pageRoseLoader`) featuring 8 botanical velvet crimson petals, gold pistil center, floating petal particles, and atelier branding must render immediately upon initial load and auto-dismiss within 700ms or on `window.load`.
* **FR-01.4**: Global JavaScript utilities `window.showRoseLoader(message)` and `window.hideRoseLoader()` must be exposed for asynchronous operations (video rendering, checkout, quote requests).

### FR-02: Interactive 3D Three.js Bi-Fold Folio Engine
* **FR-02.1**: The hero section must render an interactive 3D wedding card folio using Three.js WebGL without floating clutter shapes.
* **FR-02.2 (Reciprocal Contrast)**: The card textures must feature a deep **Royal Velvet Crimson** base (`#5f0823` to `#1e010a`) to ensure maximum reciprocal visual contrast and crystal-clear readability against the white website background.
* **FR-02.3**: Texture generation must be procedural and high-resolution (1024×1440 canvas):
  - **Front Cover**: 24K gold foil borders (`#ffd700`), embossed Ganesha shlok `॥ श्री गणेशाय नमः ॥`, monogram medallion `A & G`, couple names `Ananya & Vikram`, date/venue, and 3D wax seal (`卐`).
  - **Inside Left Leaf**: Sacred Ganesha Mangal Shlok, love quote, family invitation text, and golden Kalash insignia.
  - **Inside Right Leaf**: Shubh Vivah header, couple names in 24K gold calligraphy, framed 4-tier ceremony program, and venue details.
* **FR-02.4**: Clicking on the card or clicking `#h3dOpenCardBtn` must smoothly swing the front leaf open to `-168°` on its left spine hinge (`x = 0`) using cubic interpolation and re-center the opened dual leaves.
* **FR-02.5**: Mouse drag and touch gestures must enable 360° interactive rotation with automatic inertia damping.

### FR-03: Modern 3D Luxury Invitation Card Carousel
* **FR-03.1**: The carousel must display up to 10 active featured wedding cards with 3D perspective transforms (`translateZ`, `rotateY`, `scale`).
* **FR-03.2**: Cards must feature 3D physical envelope flaps, wax seal badges, category labels, GSM tags, full-HD card photography, and action buttons.
* **FR-03.3**: Interactive flip pills (`Flip ↺`) must rotate cards 180° on the Y-axis to reveal the interior ceremony leaf with embossed wax seal and paper descriptions.
* **FR-03.4**: Category filter pills (`✦ All Collections`, `👑 Royal Luxury`, `🌸 Floral Garden`, `🏰 Traditional Indian`, `✨ Minimalist`, `🦚 Royal Palace`) must filter and scroll cards into focal position via compound string matching.

### FR-04: Digital Video Invitation Studio (9:16 Vertical Video)
* **FR-04.1**: The platform must present a curated gallery of 9:16 vertical video templates optimized for WhatsApp and Instagram stories.
* **FR-04.2**: Video preview modal (`#videoPreviewModal`) must stream video previews or animated thumbnail carousels with category tags, pricing, and 24h delivery badges.
* **FR-04.3**: A multi-step **Video Studio** must allow users to edit text layers per scene (Bride/Groom names, event dates, venues, shloks), select background instrumental tracks, and save customized `VideoProject` records.
* **FR-04.4**: Template catalog synchronization command (`seed_video_templates`) must initialize and refresh video metadata, duration, category, and coordinate graphs from the native video template engine.

### FR-05: AI Face-Swap & Caricature Customization Engine
* **FR-05.1**: Users must be able to upload clear front-facing portrait photos of the Bride and Groom (`image/jpeg`, `image/png` up to 10MB).
* **FR-05.2**: The system must extract face cutouts, apply skin-tone normalization, and composite the cutout onto template caricature coordinates defined in the video template's JSON schema.
* **FR-05.3**: Fallback cutouts (`bride_1_cutout.png`, `groom_1_cutout.png`) must be utilized automatically if automatic face detection fails or image quality is substandard.

### FR-06: Guest RSVP API Service
* **FR-06.1**: An asynchronous RSVP endpoint (`/api/rsvp/`) must accept guest attendance via form-encoded or JSON POST.
* **FR-06.2**: Submissions must validate full names, clamp party sizes between 1 and 10, parse ceremony attendance lists, and record `GuestRSVP` entries.

### FR-07: Traditional Hindi Wedding Print Order Form (Dhananjay Printers)
* **FR-07.1**: A dedicated bilingual form (`/print-order/`) must collect exhaustive Indian wedding printing specifications:
  - **Bride Details**: Name, Parentage, Grandparents, Native Place, Gotra.
  - **Groom Details**: Name, Parentage, Grandparents, Native Place, Gotra.
  - **Ceremony Timelines**: Lagna / Tel, Mandap / Bhat, Baraat departure, Jaimala, Pheras, Vidai, Reception.
  - **Order Specifications**: Card style, quantity (units), paper finish, language requirements, contact phone, delivery deadline.
* **FR-07.2**: Submissions must validate required fields, assign unique order numbers, and display print-ready formatted summaries for print shop staff.

### FR-08: Multi-Technique Web Scraper & Catalog Extractor
* **FR-08.1**: The platform must provide a multi-technique extraction service (`WeddingCardScraper`) and management command (`extract_cards`):
  - **Technique 1**: BeautifulSoup HTML DOM scraping of public stationery galleries (`li.gallerybox`).
  - **Technique 2**: Wikimedia Commons Action REST API integration parsing JSON media generator searches.
  - **Technique 3**: Search engine snippet parsing with regex and anti-bot graceful fallbacks.
* **FR-08.2**: Downloaded card images must be converted to RGB JPEG via PIL, saved into `media/card_images/`, and linked to `WeddingCard.image`.

### FR-09: Resilient Authentication & Email OTP Engine
* **FR-09.1**: Registration must require Email OTP validation before activating user accounts.
* **FR-09.2**: 6-digit cryptographically secure OTPs must be generated with a 10-minute expiry window (`EmailOTP.is_valid()`).
* **FR-09.3**: Resend cooldown of 60 seconds must prevent email flooding.

### FR-10: Cart, Checkout & Order Management
* **FR-10.1**: Users must be able to add custom digital or physical cards to a persistent session/user cart.
* **FR-10.2**: Checkout must compute subtotal, tax, discounts, and generate structured `Order` and `OrderItem` records.
* **FR-10.3**: Users and administrators must be able to view order statuses (`pending`, `processing`, `printed`, `delivered`, `cancelled`).

### FR-11: Instant Quote & Bespoke Atelier Consultation Engine
* **FR-11.1**: The system must provide global "Get a Quote" access via floating navigation, mobile drawer, and dedicated landing section (`#quoteSection`).
* **FR-11.2**: 1-click WhatsApp consultation (`https://wa.me/919312666004`) must pre-fill enquiry context and open WhatsApp with pre-composed query string.
* **FR-11.3**: The asynchronous Instant Quote form must validate:
  - `name`: Full Name (required, sanitized string)
  - `phone`: Contact Phone / WhatsApp (required, min 7 digits)
  - `email`: Customer Email (optional/recommended, validated format)
  - `wedding_date`: Wedding celebration date (date format)
  - `invitation_type`: Physical Cards, 9:16 Video, Hybrid Bundle, or Bespoke Suite
  - `quantity`: Estimated quantity brackets (50–100, 100–250, 250–500, 500–1000, 1000+)
  - `message`: Specific wedding stationery requirements (required)
* **FR-11.4**: Submission must support both AJAX (`fetch` with JSON response) and standard HTTP POST redirect fallback.
* **FR-11.5**: On valid submission, the backend dispatches an email notification to the studio and presents an in-page success confirmation with a 24-hour turnaround SLA.

---

## 3. Non-Functional Requirements (NFRs)

| ID | Category | Requirement Specification | Measurement Metric | Target Benchmark |
| :--- | :--- | :--- | :--- | :--- |
| **NFR-01** | **Performance** | WebGL 3D Folio and carousel must render smoothly without frame drops. | Frame Rate / FPS | 60 FPS on standard devices (≥ 45 FPS mobile) |
| **NFR-02** | **Core Web Vitals** | Initial page load and Largest Contentful Paint must be optimized. | LCP, CLS, FID/INP | LCP < 2.0s, CLS < 0.05, INP < 100ms |
| **NFR-03** | **Security** | Protection against OWASP Top 10 vulnerabilities (CSRF, XSS, SQLi). | Security Audits | CSRF tokens on all POSTs, ORM parameterized queries, HTML escaping |
| **NFR-04** | **Data Integrity** | Cryptographic 6-digit OTP generation with automatic expiration and one-time use. | Expiry & Reuse check | OTP expires in 600s; `is_verified` flag prevents reuse |
| **NFR-05** | **Scalability** | Platform must support concurrent shoppers and search queries without degradation. | Concurrent users | 1,000+ simultaneous sessions on single Gunicorn instance |
| **NFR-06** | **Mobile HIG** | All touch interactive elements (buttons, pills, tabs) must conform to Apple HIG. | Touch Target Size | Minimum 44×44 pt touch targets; inputs font-size ≥ 16px |
| **NFR-07** | **Accessibility** | All text, buttons, and card labels must maintain strong contrast. | WCAG 2.1 | Level AA compliance (contrast ratio ≥ 4.5:1) |
| **NFR-08** | **Availability** | WebGL and external API failures must not crash the application. | Uptime / Resilience | 99.9% uptime; graceful fallback to CSS 3D & static assets |

---

## 4. Verification & Traceability Matrix

| Functional Requirement | Test Case Identifier | Verification Method | Status |
| :--- | :--- | :--- | :--- |
| **FR-01 (Auramorphic Theme & Preloader)** | `RedRoseLoaderAndThemeButtonsTests.test_rose_loader_elements_present_in_base_and_home` | Automated Unit Test | **PASSED (100%)** |
| **FR-02 (3D Bi-Fold Folio)** | `RedRoseLoaderAndThemeButtonsTests.test_reciprocal_3d_card_textures` | Automated Unit Test | **PASSED (100%)** |
| **FR-03 (3D Card Carousel)** | `CardScraperAndExtractionTests.test_home_carousel_renders_with_real_card_images` | Automated Integration Test | **PASSED (100%)** |
| **FR-06 (Guest RSVP Module)** | `RSVPEndpointsTests.test_api_submit_rsvp_json_success` | Automated API Test | **PASSED (100%)** |
| **FR-07 (Dhananjay Printer Order)** | `PrinterCardOrderTests.test_printer_order_form_submission` | Automated View Test | **PASSED (100%)** |
| **FR-08 (Card Scraper Pipeline)** | `CardScraperAndExtractionTests.test_extract_cards_command_execution` | Automated CLI Test | **PASSED (100%)** |
| **FR-09 (Email OTP Engine)** | `EmailOTPModelTests.test_otp_expiry_and_verification` | Automated Unit Test | **PASSED (100%)** |
| **FR-11 (Instant Quote Engine)** | `cards.views.contact` & `instantQuoteForm` AJAX Handler | Automated View / AJAX Test | **PASSED (100%)** |
