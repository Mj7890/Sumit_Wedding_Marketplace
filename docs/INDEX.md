# Arts By Graphic — Technical Documentation Hub
**Project:** Wedding Card Marketplace, 3D Folios & Video Invitations  
**Framework:** Django 4.2+ (Python 3.8+), Three.js WebGL  
**Documentation Root:** `docs/`  

---

## Master Documentation Suite

The complete engineering, business, and operational documentation for **Arts By Graphic** is organized in the `docs/` folder:

| Document | File Name | Description & Focus Areas |
| :--- | :--- | :--- |
| **Business Requirements Document (BRD)** | **[BRD.md](BRD.md)** | Executive vision, target customer personas, revenue model, business KPIs, scope, and end-to-end commercial workflows. |
| **Software Requirements Specification (SRS)** | **[SRS.md](SRS.md)** | Comprehensive **Functional Requirements Document (FRD)** (FR-01 to FR-10) and **Non-Functional Requirements (NFRs)** (Performance, Security, WebGL, Accessibility). |
| **High-Level Design (HLD)** | **[HLD.md](HLD.md)** | System architecture, C4 container blocks, Three.js 3D folio engine, 9:16 vertical video studio, Bento RSVP module, technology stack, and sequence diagrams. |
| **Low-Level Design (LLD)** | **[LLD.md](LLD.md)** | Complete 12-model Entity-Relationship (ER) diagram, data dictionary, procedural canvas texture algorithms, scraping pipeline, and REST API contracts. |
| **System Architecture** | **[ARCHITECTURE.md](ARCHITECTURE.md)** | Detailed software architecture, MVT patterns, deployment topology, and component interactions. |
| **Data Flow & Security (DFD)** | **[DATA_FLOW_AND_SECURITY.md](DATA_FLOW_AND_SECURITY.md)** | DFD Levels 0, 1, 2, STRIDE threat modeling, and OWASP Top 10 countermeasures. |
| **API & Scaling Guide** | **[API_AND_SCALING_GUIDE.md](API_AND_SCALING_GUIDE.md)** | Autocomplete API, Mailbuster OTP contract, database indexing, and caching strategy. |
| **Video Invitation Architecture** | **[VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md](VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md)** | 9:16 vertical video invitation specifications, scene coordinates, and FFmpeg/Invito video rendering pipeline. |
| **Product Roadmap & Flowchart** | **[PRODUCT_ROADMAP_AND_COMPONENT_FLOWCHART.md](PRODUCT_ROADMAP_AND_COMPONENT_FLOWCHART.md)** | Component lifecycles, sprint plans (Sprint 1 to 5), and AARRR growth metrics. |
| **System Rules & Principles** | **[RULES.md](RULES.md)** | Core business rules, validation thresholds (100 min quantity), and coding conventions. |

---

## Directory Structure Overview

```
docs/
├── INDEX.md                                      <-- Master Documentation Index
├── BRD.md                                        <-- Business Requirements Document
├── SRS.md                                        <-- Software Requirements Specification (FRD + NFRs)
├── HLD.md                                        <-- High-Level Design Document
├── LLD.md                                        <-- Low-Level Design Document
├── ARCHITECTURE.md                               <-- Top-level Architecture & Topology
├── DATA_FLOW_AND_SECURITY.md                     <-- Data Flow Diagrams & STRIDE Security
├── API_AND_SCALING_GUIDE.md                      <-- API Contracts & Database Scaling
├── VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md       <-- 9:16 Vertical Video Studio Architecture
├── PRODUCT_ROADMAP_AND_COMPONENT_FLOWCHART.md    <-- Product Roadmap & Component Flowchart
└── RULES.md                                      <-- Core Operating Rules & Constraints
```
