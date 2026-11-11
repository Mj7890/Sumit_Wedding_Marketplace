# Digital Video Invitation System Architecture & Implementation Blueprint
**Module Name:** Animated 9:16 Video Invitation Engine (Invito AI Architecture)  
**Parent System:** Arts By Graphic (Vows & Blooms)  
**Document Type:** High-Level Design (HLD) & Low-Level Design (LLD)  
**Location:** `docs/VIDEO_INVITATION_SYSTEM_ARCHITECTURE.md`  

---

## 1. Executive Summary

This document specifies the architectural blueprint to integrate an **interactive, animated 9:16 vertical MP4 video invitation system** (reverse-engineered from Invito AI) into the existing Django wedding card marketplace.

### Core Architectural Principle
Video rendering is **never performed in the client's browser**. Instead:
1. The browser editor operates as a **responsive coordinate authoring environment** on a normalized $1080 \times 1920$ master canvas.
2. The client serializes multi-layer scene timelines, typography coordinates, user face cutouts, and audio configurations to a JSON state graph.
3. The Django backend orchestrates an asynchronous **FFmpeg rendering pipeline** that composites caricature cutouts, rasterizes text overlays with custom fonts, concatenates scenes, muxes audio, and delivers high-definition MP4 videos directly to WhatsApp and mobile devices.

---

## 2. End-to-End System Architecture

```mermaid
flowchart TD
    subgraph ClientStudio["Frontend Authoring Studio (Browser)"]
        Discovery["1.0 Template Catalog (/video-templates/)"]
        Studio["2.0 Coordinate Studio (/video-studio/<id>/)"]
        Norm["3.0 Math Coordinate Normalizer (1080x1920)"]
        FaceCrop["4.0 Face Cutout Tool (Cropper.js)"]
        Timeline["5.0 Scene Timeline & Audio Sync (SortableJS)"]
    end

    subgraph DjangoBackend["Django Application Layer"]
        Router["URL Router & API Dispatcher"]
        VideoService["Video Project Service"]
        MediaService["Face Upload & Asset Handler"]
        PaymentGate["Commercial Decision Gate (Draft vs HD Razorpay)"]
    end

    subgraph RenderPipeline["Asynchronous Rendering Tier"]
        Queue["Render Queue (Celery / Background Worker)"]
        FFmpeg["FFmpeg Compositing Engine"]
        Storage["Media Storage (/media/rendered_videos/)"]
    end

    subgraph Distribution["Distribution & Delivery Tier"]
        PollAPI["Status Polling (/api/video/status/<id>/)"]
        HTML5Player["HTML5 Video Streaming Player"]
        WhatsApp["1-Click WhatsApp Share Link"]
    end

    Discovery --> Studio
    Studio --> Norm
    Norm --> FaceCrop
    FaceCrop --> Timeline
    Timeline -->|POST /api/video/projects/ (JSON Graph)| Router

    Router --> VideoService
    Router --> MediaService
    Router --> PaymentGate

    PaymentGate -->|Free Watermarked Draft| Queue
    PaymentGate -->|Paid HD Verified| Queue

    Queue --> FFmpeg
    FFmpeg --> Storage
    Storage --> PollAPI
    PollAPI --> HTML5Player
    PollAPI --> WhatsApp
```

---

## 3. Mathematical Coordinate Normalization Engine

Because users customize invitations on devices ranging from mobile screens ($360\text{px}$) to 4K desktop displays ($3840\text{px}$), the editor operates on a normalized $1080 \times 1920$ coordinate system.

```
       Master Resolution: 1080 x 1920 (9:16 Aspect Ratio)
       +───────────────────────────────────────+ (0,0)
       |                                       |
       |     [Text Anchor: Bride & Groom]      |
       |     masterTop: 420px, masterLeft: 540 |
       |                                       |
       |      +-------------------------+      |
       |      |  Caricature Body Slot   |      |
       |      |  Face Cutout: (x, y)    |      |
       |      +-------------------------+      |
       |                                       |
       |     [Ceremony Date & Venue]           |
       |     masterTop: 1540px                 |
       +───────────────────────────────────────+ (1080, 1920)
```

### 3.1 Display Scale Factor (Master to Viewport)
When hydrating template assets into the client workspace:
$$\text{scale} = \frac{\text{workspaceContainer.offsetHeight} \times 0.9}{1920}$$
$$\text{displayTop} = (\text{masterTop} \times \text{scale}) - 5$$
$$\text{displayFontSize} = \text{masterFontSize} \times \text{scale}$$

### 3.2 State Serialization (Viewport to Master)
When the user saves a draft or requests rendering, client-side JavaScript converts all DOM positions back to absolute $1080 \times 1920$ master coordinates:
$$\text{masterTop} = \left(\frac{\text{element.offsetTop}}{\text{currentClip.offsetHeight}}\right) \times 1920$$
$$\text{masterLeft} = \left(\frac{\text{element.offsetLeft} + \frac{\text{element.offsetWidth}}{2}}{\text{currentClip.offsetWidth}}\right) \times 1080$$
$$\text{masterFontSize} = \left(\frac{\text{elementFontSize}}{\text{currentClip.offsetWidth}}\right) \times 1080$$

---

## 4. Database Schema (Django ORM Models)

```mermaid
erDiagram
    auth_user ||--o{ cards_videoproject : "owns"
    cards_videotemplate ||--o{ cards_videoscene : "contains"
    cards_videotemplate ||--o{ cards_videoproject : "instantiates"
    cards_videoproject ||--o{ cards_videoprojectscene : "customizes"
    cards_videoproject ||--o{ cards_renderjob : "generates"

    cards_videotemplate {
        int id PK
        string title
        string slug UK
        string category
        decimal price
        string preview_video_url
        string background_music
        boolean is_active
        datetime created_at
    }

    cards_videoscene {
        int id PK
        int template_id FK
        int scene_order
        decimal duration_seconds
        string background_media
        json text_anchors
        json caricature_slots
    }

    cards_videoproject {
        int id PK
        int user_id FK
        int template_id FK
        string status
        boolean is_watermarked
        decimal amount_paid
        string rendered_video_url
        datetime created_at
        datetime updated_at
    }

    cards_videoprojectscene {
        int id PK
        int project_id FK
        int scene_order
        json custom_text
        string bride_face_url
        string groom_face_url
        json face_transform
    }

    cards_renderjob {
        int id PK
        int project_id FK
        string status
        int progress_percent
        text error_log
        datetime started_at
        datetime completed_at
    }
```

### 4.1 Model Specifications

#### `VideoTemplate`
- `title`: `CharField(max_length=200)`
- `slug`: `SlugField(unique=True)`
- `category`: `ForeignKey(Category, on_delete=SET_NULL, null=True)`
- `price`: `DecimalField(max_digits=8, decimal_places=2, default=399.00)`
- `preview_video_url`: `URLField()` (embedded streaming preview)
- `background_music`: `FileField(upload_to='video_audio/')`
- `is_active`: `BooleanField(default=True)`

#### `VideoScene`
- `template`: `ForeignKey(VideoTemplate, related_name='scenes')`
- `scene_order`: `PositiveIntegerField()`
- `duration_seconds`: `DecimalField(max_digits=4, decimal_places=1, default=4.0)`
- `background_media`: `ImageField(upload_to='scene_backgrounds/')` ($1080 \times 1920$ resolution)
- `text_anchors`: `JSONField()`:
  ```json
  [
    {
      "id": "bride_groom",
      "placeholder": "Rohan & Priya",
      "masterTop": 450,
      "masterLeft": 540,
      "fontSize": 48,
      "fontFamily": "Cormorant Garamond",
      "color": "#F0D080",
      "align": "center"
    }
  ]
  ```
- `caricature_slots`: `JSONField()`:
  ```json
  [
    {
      "slot_id": "groom_face",
      "target": "groom",
      "masterX": 380,
      "masterY": 720,
      "width": 140,
      "height": 140,
      "rotation": -5
    }
  ]
  ```

#### `VideoProject`
- `user`: `ForeignKey(User, on_delete=CASCADE, null=True, blank=True)`
- `template`: `ForeignKey(VideoTemplate, on_delete=CASCADE)`
- `status`: `CharField(choices=[('draft', 'Draft'), ('processing', 'Processing'), ('completed', 'Completed'), ('failed', 'Failed')])`
- `is_watermarked`: `BooleanField(default=True)`
- `rendered_video`: `FileField(upload_to='rendered_videos/', null=True, blank=True)`

---

## 5. Multi-Layer Personalization Engine

```
+─────────────────────────────────────────────────────────────────────────────+
|                         STUDIO CANVAS LAYERING                              |
+─────────────────────────────────────────────────────────────────────────────+
| [Layer 4] TEXT OVERLAY      Editable DOM elements (Names, Timings, Dates)   |
| [Layer 3] FACE CUTOUTS      Cropped user face PNGs with transform matrices  |
| [Layer 2] CARICATURE BODY   Artistic character illustration                 |
| [Layer 1] SCENE BACKGROUND  1080x1920 High-Res graphic or loop artwork      |
+─────────────────────────────────────────────────────────────────────────────+
```

### 5.1 Face Cutout Processing (Cropper.js)
1. User selects photo from camera roll or desktop.
2. A circular mask modal powered by `Cropper.js` allows pinch-to-zoom, panning, and rotation ($0-360^\circ$).
3. The cropped region is extracted as a transparent PNG with soft edge feathering.
4. Uploaded via `POST /api/video/upload-face/`, returning a permanent media URL.

### 5.2 Scene Timeline Reordering (SortableJS)
1. Thumbnail rail renders all template scenes (e.g. *Scene 1: Ganpati Blessings*, *Scene 2: Haldi*, *Scene 3: Sangeet*, *Scene 4: Wedding Rituals*, *Scene 5: Reception*).
2. Users can drag-and-drop scenes to reorder ceremony sequences or delete scenes not relevant to their wedding.
3. Total audio duration is automatically matched to the sum of active scene durations.

---

## 6. Commercial Decision Gate (Draft vs. HD Order)

```mermaid
flowchart TD
    UserDone["User clicks 'Create Video'"] --> SaveDraft["Save Draft State to DB"]
    SaveDraft --> Gate{"Select Output Option"}

    Gate -- "Option A: Free Draft" --> DraftPath["Set is_watermarked = True"]
    DraftPath --> RenderQueue["Enqueue FFmpeg Worker Job"]

    Gate -- "Option B: Final HD Order (₹399)" --> Payment["Initialize Razorpay Order"]
    Payment --> Webhook{"Payment Verified?"}
    Webhook -- Success --> HDPath["Set is_watermarked = False"]
    HDPath --> RenderQueue
    Webhook -- Failure --> ShowPayErr["Display Payment Error / Retry"]

    RenderQueue --> Notify["Generate Shareable WhatsApp Link + MP4 Download"]
```

---

## 7. Backend FFmpeg Video Rendering Pipeline

The background worker consumes the serialized JSON state and compiles the master video using FFmpeg.

### 7.1 Complex Filter Graph Construction
For each scene $i$:
1. **Background Layer**:
   `-loop 1 -t <duration> -i scene_bg.jpg`
2. **Face Cutout Overlay**:
   `-i groom_face.png -filter_complex "[0:v][1:v] overlay=x=<masterX>:y=<masterY> [v_faced]"`
3. **Typography Rasterization (drawtext filter)**:
   `[v_faced] drawtext=fontfile='fonts/Cormorant.ttf':text='Rohan & Priya':fontcolor=#F0D080:fontsize=48:x=(w-text_w)/2:y=450 [v_scene1]`
4. **Watermarking (for drafts)**:
   `[v_scene1] drawtext=text='ARTS BY GRAPHIC DRAFT':fontcolor=white@0.3:fontsize=64:x=(w-text_w)/2:y=(h-text_h)/2 [v_watermarked]`
5. **Concatenation**:
   `[v1][v2][v3] concat=n=3:v=1:a=0 [v_concat]`
6. **Audio Muxing & Fadeout**:
   `-i music.mp3 -filter_complex "[1:a] afade=t=out:st=<duration-1.5>:d=1.5 [a_out]"`
7. **Encoding Parameters**:
   `-c:v libx264 -preset fast -crf 22 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart output.mp4`

---

## 8. REST API Interface Specification

| Endpoint | Method | Payload / Query | Response | Description |
| :--- | :--- | :--- | :--- | :--- |
| `/api/video/templates/` | `GET` | `?category=hindu` | `{templates: [...]}` | Lists categorized video invitation templates. |
| `/api/video/studio/<id>/` | `GET` | — | `{template: {...}, scenes: [...]}` | Returns scene graph, text anchors, and audio URLs. |
| `/api/video/upload-face/` | `POST` | `multipart/form-data` | `{face_url: "..."}` | Stores cropped couple face cutout PNGs. |
| `/api/video/project/save/` | `POST` | JSON scene graph | `{project_id: 12, status: "draft"}` | Persists user draft coordinates and copy. |
| `/api/video/render/<id>/` | `POST` | `{type: "draft" \| "order"}` | `{job_id: 45, status: "queued"}` | Enqueues background FFmpeg rendering task. |
| `/api/video/status/<id>/` | `GET` | — | `{status: "completed", video_url: "..."}` | Polled every 10 seconds by frontend player. |

---

## 9. Implementation Roadmap for Arts By Graphic

1. **Sprint 1 (Models & Migration)**:
   - Create `VideoTemplate`, `VideoScene`, `VideoProject`, and `RenderJob` models in `cards/models.py`.
   - Run `python manage.py makemigrations` and `migrate`.
2. **Sprint 2 (Frontend Studio Canvas)**:
   - Create `templates/cards/video_studio.html` implementing the $1080 \times 1920$ normalized viewport with Cropper.js and SortableJS.
3. **Sprint 3 (FFmpeg Worker)**:
   - Implement `render_video_project(project_id)` worker utilizing `ffmpeg-python` or subprocess streaming.
4. **Sprint 4 (Distribution & WhatsApp Sharing)**:
   - Implement `/video-orders/<id>/` streaming preview page with 1-click WhatsApp share links.

