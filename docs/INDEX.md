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
| **Video Invitation Architecture** | **[VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md](VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md)** | 9:16 vertical video invitation specifications, scene coordinates, and native video rendering pipeline. |
| **Event Animation & Particles Plan** | **[EVENT_ANIMATED_CHARACTER_AND_PARTICLES_PLAN_CHART.md](EVENT_ANIMATED_CHARACTER_AND_PARTICLES_PLAN_CHART.md)** | Architecture, flowcharts, kinematics, and particle dynamics for event-based character motion and celebration effects. |
| **CI/CD Pipeline Guide** | **[CI_CD_PIPELINE_GUIDE.md](CI_CD_PIPELINE_GUIDE.md)** | Complete Continuous Integration and Continuous Deployment guide, GitHub Actions workflow, and PythonAnywhere deployment. |
| **Offline Pipeline Flowcharts (Interactive)** | **[flowcharts/pipeline_flowcharts_offline.html](flowcharts/pipeline_flowcharts_offline.html)** | Dedicated flowcharts directory with standalone offline visual viewer, vector SVG diagrams, copy code button, and print export. |
| **Product Roadmap & Flowchart** | **[PRODUCT_ROADMAP_AND_COMPONENT_FLOWCHART.md](PRODUCT_ROADMAP_AND_COMPONENT_FLOWCHART.md)** | Component lifecycles, sprint plans (Sprint 1 to 5), and AARRR growth metrics. |
| **UI/UX Design System Guide** | **[UX_Design.md](UX_Design.md)** | Specifications and CSS implementation recipes for the 10 visual design paradigms. |
| **Video System Architecture (PDF)** | **[Digital_Video_Invitation_System_Architecture.pdf](Digital_Video_Invitation_System_Architecture.pdf)** | Exported reference PDF specification for the Digital Video Invitation architecture. |
| **System Rules & Principles** | **[RULES.md](RULES.md)** | Core business rules, validation thresholds (100 min quantity), and coding conventions. |

---

## Directory Structure Overview

```
docs/
├── INDEX.md                                              <-- Master Documentation Index
├── BRD.md                                                <-- Business Requirements Document
├── SRS.md                                                <-- Software Requirements Specification (FRD + NFRs)
├── HLD.md                                                <-- High-Level Design Document
├── LLD.md                                                <-- Low-Level Design Document
├── ARCHITECTURE.md                                       <-- Top-level Architecture & Topology
├── DATA_FLOW_AND_SECURITY.md                             <-- Data Flow Diagrams & STRIDE Security
├── API_AND_SCALING_GUIDE.md                              <-- API Contracts & Database Scaling
├── VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md               <-- 9:16 Vertical Video Studio Architecture
├── Digital_Video_Invitation_System_Architecture.pdf      <-- Reference Architecture PDF
├── EVENT_ANIMATED_CHARACTER_AND_PARTICLES_PLAN_CHART.md  <-- Event Animation & Particles Plan & Flowchart
├── CI_CD_PIPELINE_GUIDE.md                               <-- CI/CD Pipeline & GitHub Actions Automation Guide
├── UX_Design.md                                          <-- 10-Style UI/UX Design System Guide
├── flowcharts/                                           <-- Dedicated Visual Flowcharts Directory
│   ├── README.md                                         <-- Directory Overview & Instructions
│   ├── ci_cd_pipeline_flowchart.svg                      <-- High-Res Vector SVG of CI/CD Pipeline
│   ├── video_animation_pipeline_flowchart.svg            <-- High-Res Vector SVG of Video Animation Pipeline
│   └── pipeline_flowcharts_offline.html                  <-- Self-Contained Offline Interactive Visualizer
├── PRODUCT_ROADMAP_AND_COMPONENT_FLOWCHART.md            <-- Product Roadmap & Component Flowchart
├── Rules.jpeg                                            <-- Visual Quality Rules Reference
└── RULES.md                                              <-- Core Operating Rules & Constraints
```
