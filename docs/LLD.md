# Low-Level Design (LLD) Document — Arts By Graphic
## Technical Implementation, Data Models, Services & Algorithms

**System Name:** Arts By Graphic (Vows & Blooms Atelier)  
**Version:** 2.0.0  
**Framework:** Django 4.2+ (Python 3.8+), Three.js WebGL, SQLite3 / PostgreSQL  
**Target Audience:** Backend Developers, Full-Stack Engineers, Database Administrators, QA  

---

## 1. Database Schema & Entity-Relationship Model

### 1.1 Complete ER Diagram (12 Models)

```mermaid
erDiagram
    auth_user ||--o{ cards_customization : "creates"
    auth_user ||--o{ cards_cartitem : "holds in cart"
    auth_user ||--o{ cards_order : "places"
    auth_user ||--o{ cards_review : "writes"
    auth_user ||--o{ cards_printercardorder : "submits"
    auth_user ||--o{ cards_videoproject : "owns"

    cards_category ||--o{ cards_weddingcard : "categorizes"
    cards_weddingcard ||--o{ cards_customization : "customized into"
    cards_weddingcard ||--o{ cards_cartitem : "referenced in"
    cards_weddingcard ||--o{ cards_orderitem : "ordered in"
    cards_weddingcard ||--o{ cards_review : "reviewed in"

    cards_customization ||--o| cards_cartitem : "configured for"
    cards_customization ||--o| cards_orderitem : "attached to"

    cards_order ||--|{ cards_orderitem : "contains"

    cards_videotemplate ||--o{ cards_videoproject : "instantiates"
    cards_videoproject ||--o{ cards_guestrsvp : "receives rsvps"

    cards_emailotp {
        int id PK
        string email UK
        string otp
        boolean is_verified
        datetime created_at
        datetime expires_at
    }

    cards_category {
        int id PK
        string name
        string slug UK
    }

    cards_weddingcard {
        int id PK
        string name
        string slug UK
        int category_id FK
        text description
        string palette
        string ornament
        decimal price
        string image
        boolean is_featured
        boolean is_active
        datetime created_at
    }

    cards_customization {
        int id PK
        int user_id FK
        int card_id FK
        string bride_name
        string groom_name
        string wedding_date
        string venue
        string font_choice
        string card_style
        string palette
        string ornament
        datetime created_at
    }

    cards_cartitem {
        int id PK
        int user_id FK
        int card_id FK
        int customization_id FK
        int quantity
        datetime added_at
    }

    cards_order {
        int id PK
        int user_id FK
        string status
        decimal total
        datetime created_at
        datetime updated_at
    }

    cards_orderitem {
        int id PK
        int order_id FK
        int card_id FK
        int customization_id FK
        int quantity
        decimal price
    }

    cards_review {
        int id PK
        int card_id FK
        int user_id FK
        int rating
        text comment
        datetime created_at
    }

    cards_printercardorder {
        int id PK
        int user_id FK
        string card_type
        string status
        string primary_name
        string primary_father_name
        string primary_dada_name
        text primary_address
        string secondary_name
        string secondary_father_name
        text secondary_address
        string sagaai_date
        string sagaai_time
        string sagaai_preetibhoj
        string shaadi_date
        string barat_swagat
        string shaadi_preetibhoj
        text vivah_sthal
        string ghudchadi_time
        string barat_prasthan
        text barat_destination
        string reception_date
        string reception_preetibhoj
        string reception_sthal
        text extra_info
        string bal_aakanksha
        string phone
        string darshanaabhilashi
        string vineet
        datetime created_at
        datetime updated_at
    }

    cards_videotemplate {
        int id PK
        string video_id UK
        string title
        string category
        text description
        decimal price
        int total_duration
        string thumbnail_url
        string preview_url
        json coordinates_json
        boolean has_caricature
        boolean is_featured
        boolean is_active
        datetime created_at
    }

    cards_videoproject {
        int id PK
        int user_id FK
        int template_id FK
        string bride_name
        string groom_name
        string wedding_date
        string venue
        string audio_track
        string custom_faces_zip
        string rendered_video
        string status
        datetime created_at
        datetime updated_at
    }

    cards_guestrsvp {
        int id PK
        int project_id FK
        string guest_name
        string phone
        string email
        string attendance_status
        int party_size
        json events_attending
        text wishes_message
        datetime created_at
    }
```

---

## 2. Data Dictionary & Model Specifications

### 2.1 `WeddingCard`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | PK, Auto | Unique card identifier. |
| `name` | `CharField(200)` | Non-null | Name of the wedding card design. |
| `slug` | `SlugField` | Unique, Index | URL-safe slug for routing. |
| `category` | `ForeignKey(Category)` | Nullable, SET_NULL | Cultural / design category. |
| `description` | `TextField` | Blank=True | Detailed specification (e.g. 350 GSM cotton paper, foil stamping). |
| `palette` | `CharField(20)` | Choices: `floral`, `botanical`, `gold`, `minimal`, `classic`, `rustic` | Default aesthetic visual palette. |
| `ornament` | `CharField(10)` | Default='❦' | Auspicious glyph/symbol (`🕉`, `🌸`, `👑`, `🏰`). |
| `price` | `DecimalField(8, 2)` | Non-null | Price in INR (e.g. 149.00). |
| `image` | `ImageField` | `upload_to='card_images/'`, Blank=True | Relative path to uploaded/scraped card image. |
| `is_featured` | `BooleanField` | Default=False | Displayed in Hero 3D Carousel & Featured Grid. |
| `is_active` | `BooleanField` | Default=True | Toggles visibility across site. |
| `created_at` | `DateTimeField` | Auto-now-add | Timestamp of creation. |

### 2.2 `VideoTemplate`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | PK, Auto | Internal primary key. |
| `video_id` | `CharField(64)` | Unique, Index | Unique video template identifier. |
| `title` | `CharField(255)` | Non-null | Title of 9:16 vertical video invitation. |
| `category` | `CharField(100)` | Index | Category (e.g. Royal Wedding, Floral, Haldi-Mehendi). |
| `price` | `DecimalField(8, 2)` | Default=399.00 | Digital invitation license fee in INR. |
| `total_duration` | `IntegerField` | Default=45 | Duration in seconds (typically 45–60s). |
| `thumbnail_url` | `URLField` | Blank=True | CDN URL or relative path for thumbnail. |
| `preview_url` | `URLField` | Blank=True | Embed/MP4 video stream URL. |
| `coordinates_json` | `JSONField` | Default=dict | Coordinate graph for text scenes & face cutouts. |
| `has_caricature` | `BooleanField` | Default=False | True if template supports AI caricature face swapping. |
| `is_featured` | `BooleanField` | Default=False | Highlighted on home page video gallery. |

### 2.3 `GuestRSVP`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | PK, Auto | Primary key. |
| `project` | `ForeignKey(VideoProject)` | Nullable, SET_NULL | Optional link to specific wedding project. |
| `guest_name` | `CharField(200)` | Non-null | Full name of attending guest. |
| `phone` | `CharField(20)` | Blank=True | Contact telephone / WhatsApp number. |
| `email` | `EmailField` | Blank=True | Guest email address. |
| `attendance_status`| `CharField(20)` | Choices: `attending`, `declined`, `tentative` | RSVP status. |
| `party_size` | `PositiveIntegerField` | Clamped: 1 to 10 | Number of attendees in party. |
| `events_attending` | `JSONField` | Default=list | List of ceremonies attending (e.g. Sangeet, Pheras). |
| `wishes_message` | `TextField` | Blank=True | Personal congratulatory message to the couple. |
| `created_at` | `DateTimeField` | Auto-now-add | Timestamp of RSVP submission. |

---

## 3. Core Services & Algorithmic Modules

### 3.1 Multi-Technique Scraper Service (`cards.services.card_scraper.WeddingCardScraper`)

```python
class WeddingCardScraper:
    """
    Multi-Technique Web Scraper & Metadata Extractor for Wedding Cards.
    """
    def scrape_with_beautifulsoup(self, url, limit=10):
        # 1. Sends HTTP GET with browser-mimicking User-Agent
        # 2. Parses DOM using BeautifulSoup (soup.select('li.gallerybox'))
        # 3. Extracts <img>, captions, and traverses thumbnail URLs to full-res original
        ...

    def scrape_via_wikimedia_api(self, queries=None, limit=12):
        # 1. Queries https://commons.wikimedia.org/w/api.php?action=query&generator=search
        # 2. Fetches imageinfo (url, width, height, mime)
        # 3. Formats titles and retrieves high-res JPG/PNG streams
        ...

    def download_and_process_image(self, url, target_filename, fallback_local_file=None):
        # 1. Downloads image stream with 12s timeout
        # 2. Uses PIL to convert mode to RGB (handles RGBA/P/LA)
        # 3. Saves optimized JPEG into media/card_images/
        ...

    def sync_cards_to_database(self, card_specs):
        # 1. Ensures Category records exist (Royal Luxury, Floral Garden, etc.)
        # 2. Upserts WeddingCard models with slugs, specs, and prices
        # 3. Binds downloaded image to card.image ImageField
        ...
```

### 3.2 3D WebGL Folio Procedural Texture Algorithms

Located in `templates/cards/home.html` (lines 4220–4540):
1. **`buildFrontCoverTexture()`**:
   - Canvas resolution: 1024×1440 pixels.
   - Radial gradient: `#5f0823` &rarr; `#420316` &rarr; `#1e010a` (Deep Royal Velvet Crimson).
   - 24K Gold foil hot-stamped outer border: `ctx.strokeStyle = '#ffd700'; ctx.lineWidth = 12;`.
   - Corner filigrees (`❦`), embossed Ganesha shlok `॥ श्री गणेशाय नमः ॥`, monogram medallion `A & G`, couple names in radiant white & gold calligraphy, and 3D wax seal (`卐`).
2. **`buildInsideLeftTexture()`**:
   - Sacred Ganesha Mangal Shlok: `॥ वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ ॥`.
   - Divine blessing, love quote, family invitation lineage, and golden Kalash insignia.
3. **`buildInsideRightTexture()`**:
   - Header: `॥ शुभ विवाह ॥` in glowing gold foil.
   - Couple names: `Ananya Sharma & Vikramaditya Rathore`.
   - Semi-translucent glass container (`rgba(28, 4, 11, 0.75)`) displaying 4-tier ceremony itinerary (Baraat, Jaimala, Pheras, Dinner).
   - Venue & RSVP phone line.
4. **Hinge Kinematics Controller**:
   - Base leaf at `x = cardW / 2, y = 0, z = 0`.
   - Hinge group pivot at spine `x = 0, z = cardT / 2`.
   - Front cover swings to `targetHingeAngle = -168° * (Math.PI / 180)` with cubic smoothing: `currentHingeAngle += (targetHingeAngle - currentHingeAngle) * 0.08`.
   - Center compensation: `targetGroupX = isOpen ? 0 : -cardW / 2`.

---

## 4. API Endpoints & Request / Response Formats

### 4.1 RSVP Submission API (`POST /api/rsvp/submit/`)
* **Accepts**: `application/json` or `application/x-www-form-urlencoded`.
* **Payload**:
  ```json
  {
    "guest_name": "Aman Varma",
    "phone": "9876543210",
    "email": "aman@example.com",
    "attendance_status": "attending",
    "party_size": 2,
    "events_attending": ["Sangeet", "Pheras"],
    "wishes_message": "Congratulations to the happy couple!"
  }
  ```
* **Response (HTTP 200 OK)**:
  ```json
  {
    "status": "success",
    "message": "Thank you for celebrating with us! Your RSVP has been confirmed.",
    "rsvp_id": 104,
    "guest_name": "Aman Varma",
    "party_size": 2
  }
  ```
* **Validation Rules**:
  - `guest_name` is mandatory (returns HTTP 400 if blank).
  - `party_size` is clamped between 1 and 10.
  - Rejects non-POST methods with HTTP 405 Method Not Allowed.

### 4.2 Instant Quote & Enquiry API (`POST /contact/`)
* **Endpoint**: `/contact/`
* **Supported Protocols**:
  - Asynchronous AJAX: Request header `X-Requested-With: XMLHttpRequest` or POST parameter `ajax: 1`.
  - Standard HTML Form POST (redirect with Django messages).
* **Payload Format**:
  ```json
  {
    "name": "Ananya Sharma",
    "phone": "+91 98765 43210",
    "email": "ananya@example.com",
    "wedding_date": "2026-12-18",
    "invitation_type": "Bespoke Royal Suite (Physical + 9:16 Video)",
    "quantity": "250-500",
    "message": "Interested in deep velvet crimson with 24K gold foil stamping and matching WhatsApp video invite."
  }
  ```
* **Success Response (HTTP 200 OK)**:
  ```json
  {
    "success": true,
    "message": "Thank you Ananya Sharma! Your enquiry for Bespoke Royal Suite (Physical + 9:16 Video) has been received. Our master designers will call or WhatsApp you at +91 98765 43210 within 24 hours."
  }
  ```
* **Failure Response (HTTP 400 Bad Request)**:
  ```json
  {
    "success": false,
    "error": "Please fill in your name, phone number, and wedding enquiry message."
  }
  ```
* **Backend Processing Rules**:
  1. Validates that `name`, `phone`, and `message` are non-empty after string trimming.
  2. Assembles plain-text `enquiry_summary` including estimated quantity, wedding date, and requested invitation suite.
  3. Dispatches asynchronous email notification to atelier desk (`DEFAULT_FROM_EMAIL`) via `django.core.mail.send_mail`.
  4. Returns JSON for AJAX clients or redirects to `next_url` / `/contact/` with flash toast for traditional form submissions.

---

## 5. Security Architecture & Controls

1. **Anti-CSRF Tokens**: All form submissions (POST) require `{% csrf_token %}`; AJAX calls extract `csrftoken` from cookie header.
2. **SQL Injection Defense**: 100% parameterization via Django ORM; zero raw string SQL interpolation.
3. **Session Hardening**:
   - `SESSION_COOKIE_HTTPONLY = True` (prevents JavaScript cookie exfiltration).
   - `SESSION_COOKIE_AGE = 604800` (7 days duration).
   - `SESSION_SAVE_EVERY_REQUEST = True`.
4. **Email OTP Cryptography**:
   - 6-digit integer string generated via Python `secrets.randbelow(900000) + 100000`.
   - Bound to email address with 10-minute expiration timestamp (`timezone.now() + timedelta(minutes=10)`).
   - Flag `is_verified` prevents replay attacks.
