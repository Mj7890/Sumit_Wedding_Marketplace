# Product Master Plan & Component Flowchart
**Role:** Lead Product Manager (PM)  
**Product:** Arts By Graphic (Vows & Blooms) — Wedding Stationery & Video Invitation Ecosystem  
**Document Type:** Product Roadmap, Component Flowchart & Feature Matrix  
**Location:** `docs/PRODUCT_ROADMAP_AND_COMPONENT_FLOWCHART.md`  

---

## 1. Product Vision & Strategic Pillars

Arts By Graphic is positioned as a **unified hybrid wedding invitation ecosystem**, serving both traditional offline print clients and modern digital-first couples across three core pillars:

```
                               ┌─────────────────────────────────────────────────────────┐
                               │               ARTS BY GRAPHIC ECOSYSTEM                 │
                               └────────────────────────────┬────────────────────────────┘
                                                            │
            ┌───────────────────────────────────────────────┼───────────────────────────────────────────────┐
            ▼                                               ▼                                               ▼
┌───────────────────────┐                       ┌───────────────────────┐                       ┌───────────────────────┐
│       PILLAR 1        │                       │       PILLAR 2        │                       │       PILLAR 3        │
│  Traditional Print    │                       │   Digital Stationery  │                       │   Animated Video      │
│  (Dhananjay Printers) │                       │   E-Commerce Market   │                       │   Invitation Studio   │
├───────────────────────┤                       ├───────────────────────┤                       ├───────────────────────┤
│ • Hindi Devanagari    │                       │ • Cultural Stationery │                       │ • 9:16 Vertical Story │
│ • Rituals (Sagaai,    │                       │ • Real-time Customizer│                       │ • Owned Video Studio  │
│   Ghudchadi, Barat)   │                       │ • Batch Order (≥100)  │                       │ • Face Cutout Avatars │
│ • Print-Ready Proof   │                       │ • Multi-Item Cart     │                       │ • WhatsApp MP4 Share  │
└───────────────────────┘                       └───────────────────────┘                       └───────────────────────┘
```

---

## 2. Master Product Component Flowchart

The following flowchart outlines the **complete end-to-end customer journey and system components**, highlighting:
- 🟢 **Existing Components (Live & Shipped)**
- 🟡 **In-Progress Components (Implemented on Branch)**
- 🔵 **Upcoming Components (Planned Roadmap)**

```mermaid
flowchart TD
    %% Styling Classes
    classDef existing fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d;
    classDef inprogress fill:#fef9c3,stroke:#ca8a04,stroke-width:2px,color:#713f12;
    classDef planned fill:#e0f2fe,stroke:#0284c7,stroke-width:2px,color:#0c4a6e;

    subgraph Acquisition["1. User Acquisition & Discovery"]
        Home["🟢 Homepage with 3D Coverflow Hero (home.html)"]:::existing
        Search["🟢 Navigational Live Autocomplete API (/search-suggestions/)"]:::existing
        CatMarket["🟢 Cultural Card Catalog (/marketplace/)"]:::existing
        CatVideo["🟡 Digital Video Invitation Gallery (/video-invitations/)"]:::inprogress
    end

    subgraph AuthSecurity["2. Identity & Trust Layer"]
        Step1["🟢 Step 1: Email Capture & OTP Generation"]:::existing
        MailAPI["🟢 Mailbuster REST API / Console Fallback"]:::existing
        Step2["🟢 Step 2: 10-Minute Expiring OTP Validation"]:::existing
        Step3["🟢 Step 3: Account Creation & Session Auto-Login"]:::existing
    end

    subgraph Personalization["3. Customization & Authoring Studios"]
        direction TB
        CustomCard["🟢 2D Physical Card Customizer (/card/.../customize/)"]:::existing
        DhananjayForm["🟢 Dhananjay Printer Matrimonial Form (/printer-card/)"]:::existing
        VideoStudio["🟡 9:16 Coordinate Video Studio (/video-studio/<id>/)"]:::inprogress
        FaceCrop["🟡 Face Cutout Crop Tool (Cropper.js)"]:::inprogress
        TimelineEditor["🟡 Scene Timeline Switcher & Drag-Reorder"]:::inprogress
        DesignEngine["🔵 10-Style UI/UX Switcher (Skeuo/Neu/Glass/Bento)"]:::planned
    end

    subgraph CommerceFulfillment["4. Order Engine & Fulfillment"]
        Cart["🟢 Batch-Enforced Shopping Cart (Min. 100 Cards)"]:::existing
        Checkout["🟢 Instant Checkout & Price Snapshots"]:::existing
        PrintProof["🟢 Print-Ready Browser Proof Generator (@media print)"]:::existing
        DecisionGate["🟡 Commercial Decision Gate (Free Draft vs ₹399 HD)"]:::inprogress
        PaymentRazorpay["🔵 Razorpay Payment Gateway Webhook Integration"]:::planned
        FFmpegWorker["🔵 Background FFmpeg Render Worker Cluster"]:::planned
    end

    subgraph DeliveryGrowth["5. Delivery, Customer Dashboard & Growth"]
        Dashboard["🟢 Customer Hub & Spend Analytics (/dashboard/)"]:::existing
        AdminUpload["🟢 Merchant Rapid Upload Suite (/admin-upload/)"]:::existing
        VideoDetail["🟡 Video Delivery & HTML5 Streaming (/video-projects/<id>/)"]:::inprogress
        WhatsAppShare["🟡 1-Click WhatsApp Share Link Engine"]:::inprogress
        RSVPTracker["🔵 Guest RSVP Tracking & Digital Guestbook"]:::planned
        WhatsAppBot["🔵 WhatsApp Business Automated Video Delivery"]:::planned
    end

    %% User Flows
    Home --> CatMarket
    Home --> CatVideo
    Home --> DhananjayForm
    Search --> CatMarket

    CatMarket --> CustomCard
    CatVideo --> VideoStudio
    DhananjayForm --> PrintProof

    CustomCard --> Cart
    Cart --> Checkout
    Checkout --> Dashboard

    VideoStudio --> FaceCrop
    VideoStudio --> TimelineEditor
    FaceCrop --> DecisionGate
    TimelineEditor --> DecisionGate
    DecisionGate --> VideoDetail
    DecisionGate -.-> PaymentRazorpay
    PaymentRazorpay -.-> FFmpegWorker
    FFmpegWorker -.-> VideoDetail

    VideoDetail --> WhatsAppShare
    WhatsAppShare -.-> RSVPTracker
    WhatsAppShare -.-> WhatsAppBot

    Step1 --> MailAPI --> Step2 --> Step3 --> Dashboard
```

---

## 3. Component Inventory: Existing vs. Planned

| Component / Subsystem | Current Status | Technical Implementation | Business Purpose & User Value |
| :--- | :---: | :--- | :--- |
| **3D Coverflow Showcase** | 🟢 Live | CSS3 `perspective: 1000px`, dynamic z-index | Immersive visual showcase of top luxury wedding cards. |
| **Cultural Taxonomy** | 🟢 Live | `Category` model, 9 seeded traditions | Allows couples to filter stationery specific to their heritage. |
| **Stationery Customizer** | 🟢 Live | Two-way reactive DOM binding, font pairs | Immediate visual proofing before ordering. |
| **Dhananjay Printer Portal** | 🟢 Live | `PrinterCardOrder` model, Hindi Devanagari fields | Eliminates handwritten errors for Indian wedding ceremonies. |
| **Batch Sizing Engine** | 🟢 Live | Server-side validation (`qty >= 100`) | Enforces commercial viability for physical printing batches. |
| **3-Step Email OTP Auth** | 🟢 Live | `EmailOTP` model, Mailbuster REST API | Spam-free, friction-free customer onboarding. |
| **Merchant Upload Suite** | 🟢 Live | `admin_upload_collection`, auto-slugs | Allows print shop owners to list new designs in seconds. |
| **Video Template Seeder** | 🟢 Live | `seed_video_templates` CLI, 35 templates | Seeds owned luxury 9:16 vertical video templates with face swap. |
| **9:16 Video Authoring Studio** | 🟡 Live on Branch | $1080 \times 1920$ normalized viewport canvas | Allows couples to personalize animated video invitations. |
| **Couple Face Cutout Engine** | 🟡 Live on Branch | `Cropper.js`, circular RGBA cutout generator | Seamlessly anchors couple portraits to caricature bodies. |
| **1-Click WhatsApp Sharing** | 🟡 Live on Branch | Prefilled deep-link WhatsApp distribution | Viral distribution loop through WhatsApp family groups. |
| **10-Style Design System Suite** | 🔵 Next Sprint | CSS utility tokens from `docs/UX_Design.md` | Provides Skeuomorphic, Neumorphic, and Bento options. |
| **Bento Grid Wedding Itinerary** | 🔵 Next Sprint | Asymmetric CSS Grid component | Modular storytelling for wedding schedules and venue maps. |
| **Automated FFmpeg Worker** | 🔵 Future Sprint | Celery + Redis + `ffmpeg-python` worker | Server-side rendering of 1080p master MP4 video files. |
| **Razorpay Payment Integration** | 🔵 Future Sprint | Webhook signature verification | Monetizes HD unwatermarked video downloads (₹399). |
| **Guest RSVP & Guestbook Portal** | 🔵 Future Sprint | `GuestRSVP` model, unique invitation tokens | Real-time guest headcount tracking for couples. |

---

## 4. Product Release Roadmap & Sprints

```
Sprint Timeline:
[Sprint 1: Core Foundation] ──────► [Sprint 2: Video Studio] ──────► [Sprint 3: UI/UX Suite] ──────► [Sprint 4: Cloud Rendering & Payments]
(Shipped on main)                   (Completed on feature)           (Next Priority)                   (Production Scale)
```

### Sprint 1: Core Foundation & Traditional Printing (Shipped ✅)
- Monolithic Django MVT architecture.
- Cultural card marketplace with live 2D personalizer.
- Dhananjay Printer Hindi ceremony order module.
- 3-step Email OTP verification.
- Enforced 100-card commercial minimum volume.

### Sprint 2: Digital Video Studio & Template Importer (Shipped on Branch ✅)
- Built `VideoTemplate` and `VideoProject` schema.
- Built owned luxury video templates engine with couple face swap (35 templates active).
- Developed 9:16 vertical studio with responsive $1080 \times 1920$ normalization.
- Integrated Cropper.js couple face cutouts with high-res Bride & Groom sample pack.
- Built video delivery page with 1-click WhatsApp share links.

### Sprint 3: 10-Style UI/UX Design System & Bento Itineraries (Current Sprint 🟡)
- **Feature 3.1**: Implement CSS design system tokens from `docs/UX_Design.md` (Skeuomorphic gold foil, Neumorphic tactile buttons, Glassmorphism panels).
- **Feature 3.2**: Interactive UI/UX Design Showcase page (`/design-system/`) allowing clients to preview cards in each design aesthetic.
- **Feature 3.3**: Interactive Bento Grid wedding itinerary module (Couple story, venue map, timeline, countdown timer).

### Sprint 4: Autonomous Cloud Rendering & Monetization (Planned 🔵)
- **Feature 4.1**: Celery + Redis background worker executing FFmpeg compositing pipeline.
- **Feature 4.2**: Razorpay payment gateway integration for ₹399 HD video unlock.
- **Feature 4.3**: Watermark stamping filter (`[v] drawtext=text='ARTS BY GRAPHIC DRAFT'`) for free preview exports.

### Sprint 5: Guest RSVP & WhatsApp Automation (Future 🔵)
- **Feature 5.1**: Unique guest personalized link generation (e.g. `invite.me/rohan-priya?guest=SharmaFamily`).
- **Feature 5.2**: Instant WhatsApp RSVP buttons (Attending / Regret) feeding into couple's dashboard.

---

## 5. Key Product Metrics (KPIs) & Success Targets

```
                                      PIRATE METRICS (AARRR)
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   ACQUISITION    │───►│   ACTIVATION     │───►│    RETENTION     │───►│     REVENUE      │───►│    REFERRAL      │
│  50,000 Mo. Hits │    │  15% Studio Rate │    │  45% Return Rate │    │  ₹12,500 AOV     │    │  k-factor > 1.4  │
└──────────────────┘    └──────────────────┘    └──────────────────┘    └──────────────────┘    └──────────────────┘
```

1. **Activation Rate**: $\ge 15\%$ of marketplace visitors enter the 2D customizer or Video Edit Studio.
2. **Draft-to-Paid Conversion**: $\ge 8\%$ of users who generate a free watermarked video draft upgrade to the ₹399 HD export.
3. **Average Order Value (AOV)**: Target ₹12,500 on physical wedding card orders (enforced by the 100-card batch rule).
4. **Viral WhatsApp Growth Coefficient ($k$-factor)**: Target $k \ge 1.4$ (each video invitation shared in family WhatsApp groups generates an average of 1.4 new prospective couples to the platform).

