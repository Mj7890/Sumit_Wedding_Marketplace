# Event-Specific Animated Character Motion & Festive Particle Engine
## Architectural Plan & System Flowchart

> **Status**: Approved for Implementation  
> **Cost Model**: 100% Free (Zero Recurring API Costs)  
> **Core Stack**: Python, Pillow, FFmpeg (MJPEG / H.264), Google Gemini API (Free Tier), Django

---

## 1. High-Level Architecture Flowchart

```mermaid
flowchart TD
    subgraph Inputs ["1. User Inputs & Assets"]
        A["Bride & Groom Photos\n(Katrina & Hrithik Cutouts)"]
        B["Event Type & Scene Captions\n(Haldi, Mehendi, Sangeet, Varmala, Reception)"]
        C["Scene Music & Timing\n(Shehnai, Dhol Beats, 3-5 sec/scene)"]
    end

    subgraph Choreography ["2. Free AI Event Director (Gemini API Free Tier)"]
        D["AI Wedding Choreographer"]
        D -->|"Analyzes ceremony mood"| E["Tool: event_choreography_tool()"]
        E --> F["Choreography Config\n- Motion preset & tempo\n- Particle dynamics preset\n- Cultural poetic verse"]
    end

    subgraph Engines ["3. Local Procedural Motion Engines (Zero Cost)"]
        F --> G["CharacterMotionEngine\n- Torso & Head sinusoidal sway\n- Sangeet dance bounce\n- Varmala inward tilt\n- Seated Haldi posture"]
        F --> H["ParticleDynamicsEngine\n- Red rose petal shower\n- Golden marigold drops\n- Festive gold confetti\n- Amber firefly bokeh"]
        F --> I["TypographyEngine\n- Gold-foil shimmer text\n- Normalized 1080x1920 layout"]
    end

    subgraph Assembly ["4. Multi-Layer Video Compositor"]
        J["1080x1920 Base Scene Frame"] --> K["Layer 1: Animated Background"]
        G --> L["Layer 2: Animated Couple Characters"]
        H --> M["Layer 3: Celebration Particle Overlay"]
        I --> N["Layer 4: Shimmering Gold Typography"]
        
        K & L & M & N --> O["Frame Blender (RGBA Alpha Merge)"]
        O --> P["H.264 / ISO-MP4 Video Encoder\n(1080x1920 @ 15-30 FPS)"]
    end

    subgraph Delivery ["5. Instant WhatsApp & Guest Sharing"]
        P --> Q["Interactive 9:16 Video Player\n(video_project_detail.html)"]
        Q --> R["1-Click Download MP4"]
        Q --> S["Share Directly on WhatsApp"]
    end

    A & B & C --> D
```

---

## 2. End-to-End Execution Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as Bride / Groom User
    participant Studio as Video Studio UI (Frontend)
    participant API as Django Backend API
    participant AI as Gemini Free Tier (Choreographer)
    participant Motion as CharacterMotionEngine
    participant Particle as ParticleDynamicsEngine
    participant Engine as VideoInvitationEngine
    participant Storage as Media Storage (MP4)

    User->>Studio: Selects Bride (Left: 340) & Groom (Right: 560) faces
    User->>Studio: Clicks "🎬 Create Video"
    Studio->>API: POST /api/video/save-project/ + /api/video/render/<id>/
    API->>Engine: Dispatches render_project_async()
    API-->>Studio: Returns HTTP 200 {status: "processing", redirect_url}
    Studio->>User: Redirects to /video-projects/<id>/ with Live Poller

    par Choreography & Motion
        Engine->>AI: Prompts event metadata (e.g. "Varmala Ceremony")
        AI-->>Engine: Config: {motion: "varmala_lean", particles: "rose_petals", fps: 15}
    and Procedural Generation
        Engine->>Motion: Generates frame-by-frame couple sway & tilt
        Motion-->>Engine: Transparent character frames [F1..Fn]
        Engine->>Particle: Generates cascading rose petals with physics
        Particle-->>Engine: Transparent particle overlay frames [P1..Pn]
    end

    Engine->>Engine: Blends Base + Characters + Particles + Text per frame
    Engine->>Storage: Encodes 1080x1920 HD MP4
    Engine->>API: Updates VideoProject status = "completed"
    
    loop Every 1.5 Seconds
        Studio->>API: GET /api/video/project/<id>/status/
        API-->>Studio: {status: "completed", video_url: "/media/rendered_videos/..."}
    end

    Studio->>User: Renders full HD video player & activates WhatsApp / Download buttons
```

---

## 3. Event-to-Animation Matrix

| Event / Ceremony | Character Body Motion | Particle Overlay Effect | Lighting & Aura | Mood / Verse |
| :--- | :--- | :--- | :--- | :--- |
| **Ganesh Vandana** | Subtle spiritual reverence, gentle breathing ($y = 4\sin(\omega t)$) | Floating incense smoke & sacred holy aarti light specks | Warm golden radiant halo | *Om Gan Ganapataye Namaha* |
| **Haldi Ceremony** | Seated couple posture, rhythmic joyful sway, head tilts ($\pm 2.5^\circ$) | Cascading yellow marigold blossoms with soft rotational tumble | Amber-sunlit yellow glow | *Turmeric glow & golden celebrations* |
| **Mehendi Ceremony** | Intricate hand-presentation pose, elegant side-to-side harmonic sway | Shimmering floral glitter & micro-leaf swirls | Emerald & blush rose sparkles | *Henna hues of love & joy* |
| **Sangeet / Cocktails** | Rhythmic dance bounce ($12\text{px}$ vertical amplitude), twirling tempo | Pulsing disco sparkles, golden musical notes & floating bokeh | Vibrant magenta & royal violet light beams | *Dance till dawn, beats of celebration* |
| **Varmala / Pheras** | Bride & Groom gently lean inward ($\pm 3.5^\circ$) with garland arms | Cascading dense shower of fresh red rose petals & gold foil | Sacred golden mandap warmth | *Two souls bound by sacred vows* |
| **Reception** | Regal *Namaste* greeting gesture, proud straight carriage | Aerial firework stars, falling golden confetti streamers | Crisp chandelier starlight sparkle | *Together forever, celebration of unity* |

---

## 4. Mathematical Kinematics & Particle Physics

### Character Motion Transformation
For each character at base anchor $(X_0, Y_0)$ and timestamp $t \in [0, T]$:
$$y(t) = Y_0 + A_{\text{bounce}} \cdot \sin(2\pi f t)$$
$$\theta(t) = \theta_0 + \Theta_{\text{max}} \cdot \sin(2\pi f t + \phi)$$
Where:
- $A_{\text{bounce}}$: Vertical amplitude ($4\text{px}$ for gentle sway, $12\text{px}$ for dance).
- $f$: Frequency synchronized to wedding tempo ($0.5\text{ Hz}$ for royal sway, $1.8\text{ Hz}$ for sangeet).
- $\Theta_{\text{max}}$: Angular tilt ($\pm 2.5^\circ$ for head tilt, $\pm 3.5^\circ$ for varmala lean).

### Particle Physics (Rose Petals & Marigolds)
Each particle $i$ has position $(x_i, y_i)$, terminal velocity $v_i$, and horizontal flutter:
$$y_i(t) = (y_{i,0} + v_i \cdot t) \pmod{H_{\text{canvas}}}$$
$$x_i(t) = x_{i,0} + W_i \cdot \sin(\omega_i t + \phi_i)$$
$$\text{scale}_x(t) = \cos(\Omega_i t) \quad \text{(simulates 3D tumbling fluttering in breeze)}$$

---

## 5. File Structure & Component Roles

```
cards/
├── services/
│   ├── video_engine.py         # Multi-layer scene compositor & MP4 assembler
│   ├── character_motion.py     # [NEW] Procedural couple body motion (Pillow)
│   ├── particle_engine.py      # [NEW] Physics particle generator (rose, marigold, confetti)
│   └── ai_choreographer.py     # [NEW] Gemini API Free Tier event classifier & director
templates/
└── cards/
    ├── video_studio.html       # Studio UI with animation & effect selectors
    └── video_project_detail.html # Real-time polling player & direct download
docs/
└── EVENT_ANIMATED_CHARACTER_AND_PARTICLES_PLAN_CHART.md # This architecture document
```

---

## 6. Zero-Cost Guarantee

1. **Google Gemini API Free Tier**:
   - Limit: 15 Requests Per Minute / 1,500 Requests Per Day.
   - Cost: **₹0 / $0**.
2. **Local Procedural Rendering Engine**:
   - Executed entirely on local CPU using standard Python standard libraries + Pillow.
   - Zero GPU server rentals, zero third-party video subscription fees.
   - Cost: **₹0 / $0**.
3. **Storage & Delivery**:
   - Compressed H.264 / ISO-MP4 container format optimized for WhatsApp (< 15 MB per 1080×1920 video).
   - Cost: **₹0 / $0**.
