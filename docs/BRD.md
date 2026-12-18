   # Business Requirements Document (BRD)
## Arts By Graphic — Royal Wedding Stationery, 3D Folios & Video Invitations

**Document Version:** 2.0.0  
**Project Name:** Arts By Graphic (Vows & Blooms Atelier)  
**Author:** Senior Product Manager & Architecture Team  
**Status:** Approved & Implemented  
**Target Audience:** Executive Stakeholders, Product Managers, Engineering Leads, QA, Marketing, and Print Production Partners (Dhananjay Printers)

---

## 1. Executive Summary & Business Vision

### 1.1 Executive Summary
**Arts By Graphic** is a next-generation luxury wedding invitation e-commerce platform and print automation ecosystem. It solves the fragmentation in the traditional Indian wedding stationery market by bridging the gap between high-end digital interactivity (3D WebGL bi-fold folios, 9:16 vertical video invitations, AI caricature face-swapping, interactive Bento Grid itineraries) and traditional bespoke print shop craftsmanship (Dhananjay Printers physical order fulfillment, hot-stamped gold foil embossing, 350 GSM cotton paper, and Devanagari ritual typesetting).

### 1.2 Business Vision
To become the premier luxury digital-first wedding stationery atelier across India and the global Indian diaspora, delivering an unforgettable, culturally respectful, and technologically dazzling invitation experience for couples, families, and wedding guests.

---

## 2. Business Objectives & Success Criteria

### 2.1 Strategic Business Objectives
1. **Unify Digital & Physical Invitation Commerce:** Allow couples to design, personalize, and order physical bespoke gold-embossed cards, 9:16 vertical digital video invitations for WhatsApp/Instagram, and interactive live Bento itineraries from a single unified platform.
2. **Eliminate Typesetting Errors in Traditional Printing:** Automate the complex collection of traditional Indian wedding ritual details (Gotra, Nanihal, Ladke/Ladki wale family trees, 7 Sacred Pheras, Devanagari shloks) via an intelligent multi-step form for Dhananjay Printers.
3. **Elevate Conversion with 3D WebGL Visual Proofing:** Deliver instant interactive 3D bi-fold card opening experiences in real-time, drastically reducing buyer hesitation and sample shipping lead times.
4. **Capture Digital Video Invitation Demand:** Capitalize on the smartphone-first wedding distribution trend by providing instant self-serve vertical video customization with audio synchronization and face-swap caricatures.

### 2.2 Key Performance Indicators (KPIs)
* **Conversion Rate:** Achieve a target conversion rate of ≥ 4.2% on desktop and ≥ 3.5% on mobile.
* **Average Order Value (AOV):** Target AOV of ₹1,450 (Digital & Hybrid) and ₹18,000+ for bulk physical print orders (150–500 units).
* **Sample Turnaround Time:** Reduce physical sample turnaround from 7 days to instant digital 3D proofing (< 3 seconds).
* **Order Error Rate:** Reduce ritual typesetting errors by ≥ 95% using structured validation.

---

## 3. Customer Personas & Market Analysis

```mermaid
mindmap
  root((Arts By Graphic Ecosystem))
    Couples & Shoppers
      Modern Millennial & Gen Z Couples
      NRI & Global Diaspora Couples
      Budget-conscious to Ultra-Luxury
    Traditional Families
      Parents of Bride / Groom
      Joint Family Decision Makers
      Language: Hindi, English, Regional
    Print Shop Partners
      Dhananjay Printers Operators
      Typesetters & Proofreaders
      Local Printing Presses
    Invited Guests
      Mobile RSVP Attendees
      Event Timeline & Venue Navigators
```

### 3.1 Customer Personas

| Persona | Demographics | Core Pain Points | Value Proposition |
| :--- | :--- | :--- | :--- |
| **The Modern Couple (Ananya & Vikram)** | Age 26–34, Urban / Metro / NRI, Tech-savvy | Traditional cards feel static; difficult to share updates across WhatsApp; video invites take weeks from freelance editors. | Real-time 3D bi-fold card preview, 24h video invitation turnaround, interactive Bento RSVP with Google Maps links. |
| **The Traditional Family (Sharma & Rathore Elders)** | Age 50–68, Cultural guardians | Worried about missing sacred shloks, Gotra, correct Devanagari spellings, or family elder names in print. | Dedicated Hindi print order engine with structured Gotra/ritual fields, Ganesh shlok templates, and proof review. |
| **The Print Operator (Dhananjay Printers)** | Print shop manager / typographer | Handwritten order slips are illegible; endless WhatsApp revisions; payment reconciliation headaches. | Structured digital order queue with formatted print-ready output, event schedules, and clear customer contact details. |

---

## 4. Business Scope & Feature Matrix

### 4.1 In-Scope Capabilities
* **Interactive 3D Three.js Wedding Folio:** Bi-fold hardcover card with reciprocal royal crimson velvet and 24K gold foil, interactive hinge swing open/close, smooth drag rotation, and canvas textures.
* **Modern 3D Card Showcase Carousel:** Multi-category carousel supporting Royal Luxury, Floral Garden, Traditional Indian, Minimalist, and Royal Palace collections.
* **Digital Video Invitation Studio:** 9:16 vertical video catalog, real-time video preview modal, multi-scene text customization, background music preview, and order workflow.
* **AI Face-Swap & Caricature Personalization:** Upload couple photos, face detection, transparent cutout generation, and coordinate placement on video invitation slides.
* **Dhananjay Printer Traditional Order Form:** Comprehensive bilingual form capturing Groom/Bride details, Gotra, Nanihal, Pre-wedding events, reception venue, and unit quantity calculation.
* **Resilient Authentication & Email OTP:** 3-step secure registration with 6-digit OTP verification, auto-expiration, and password recovery.
* **Multi-Technique Web Scraper Engine:** BeautifulSoup DOM scraping, Wikimedia Commons Action REST API, and search engine integration for continuous catalog updates.
* **Instant Quote & Bespoke Atelier Consultation:** Multi-channel quote engine supporting asynchronous web form requests (name, phone, email, wedding date, invitation type, quantity tier, custom requirements) and direct 1-click WhatsApp studio consultation.
* **White Auramorphic & Dark Luxury Design System:** Dual theme engine with blooming Red Rose luxury preloader and responsive mobile drawer.

### 4.2 Out-of-Scope (Future Iterations)
* Real-time automated laser-cut machine CNC integration (scheduled for Phase 3).
* Automated WhatsApp Cloud API broadcast sending (Phase 2).
* Native iOS/Android mobile apps (web is fully PWA/responsive compliant).

---

## 5. Revenue Model & Business Workflows

### 5.1 Revenue Streams
1. **Physical Card Orders (Bulk):** Tiered unit pricing (₹120 – ₹249 per card) based on paper GSM (300/350 GSM), hot foil stamping, and velvet jacket type.
2. **Digital Video Invitations:** Fixed template licensing (₹349 – ₹499) with 24-hour delivery and watermark removal.
3. **Hybrid Bundles:** Physical print package + matching WhatsApp 9:16 video invite (₹4,999 – ₹24,999).
4. **Commercial Print Processing Fees:** Platform commission on Dhananjay Printers customized print orders.
5. **Bespoke High-Ticket Commission Quotes:** Custom royal suites and destination wedding commissions (₹50,000 – ₹2,50,000+) generated via the Instant Quote lead pipeline.

### 5.2 End-to-End Business Flow

```mermaid
flowchart TD
    A[Visitor Lands on Arts By Graphic] --> B{Choose Product Journey}
    
    B -->|3D Physical Cards| C[Explore 3D Folio & Carousel]
    C --> D[Customize Names, Fonts, Palettes]
    D --> E[Add to Cart & Checkout]
    E --> F[Order Sent to Fulfillment]
    
    B -->|Video Invitations| G[Browse 9:16 Video Gallery]
    G --> H[Open Video Studio & Customize Scenes]
    H --> I[Upload Couple Photo for Caricature Face Swap]
    I --> J[Checkout & 24h Render Delivery]
    
    B -->|Bespoke Hindi Print Order| K[Open Dhananjay Printer Form]
    K --> L[Fill Gotra, Events, Devanagari Lineage]
    L --> M[Submit Print Order to Shop Queue]
    M --> N[Printer Proof Approval & Offset Printing]

    B -->|Instant Quote & Consultation| R[Submit Quote Form / WhatsApp Button]
    R --> S[Atelier Lead Review & Pricing Calculation]
    S --> T[Custom Invoice & Bespoke Production]
```

---

## 6. Business Risks & Mitigation Strategies

| Risk Factor | Impact | Probability | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **WebGL incompatibility on older mobile devices** | Medium | Low | Graceful fallback to CSS 3D and high-resolution pre-rendered canvas stills. |
| **Slow page load due to high-res assets** | High | Low | SVG animated preloader (Red Rose loader), lazy loading, WebP optimization, and CDN edge caching. |
| **Typesetting errors in Devanagari text** | High | Low | Form validation with pre-populated Sanskrit shloks and mandatory digital proof approval. |
| **Third-party video API downtime** | Medium | Medium | Local caching of video template coordinate graphs and fallback template rendering. |

---

## 7. Approval & Sign-Off
* **Product Management:** Approved (Mayank — Lead PM)
* **Engineering & Architecture:** Approved (Lead System Architect)
* **Print Production Lead:** Approved (Dhananjay Printers Operations)
