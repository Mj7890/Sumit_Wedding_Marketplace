# Arts By Graphic — CI/CD Pipeline Guide
## Continuous Integration & Continuous Deployment for Django & Video Invitation Engine

> **Target Project:** `Arts By Graphic` (Wedding Card Marketplace & Digital Video Invitations)  
> **Workflow Config:** [`.github/workflows/ci-cd.yml`](file:///i:/E_Commerce/Wedding_Card_Sumit/.github/workflows/ci-cd.yml)  
> **Framework:** Django 5.2+, Python 3.11+, WhiteNoise, Pillow, FFmpeg  
> **Target Hosting:** PythonAnywhere / VPS (Ubuntu, Gunicorn, Nginx)

---

## 1. What is CI/CD in Plain English?

Think of software development like running a **royal wedding stationery factory**:
- **Without CI/CD (Manual & Risky)**:
  - An artisan makes a change to the printing press (edits code).
  - Without testing, they immediately pack and ship the wedding cards to real couples (manual copy-pasting to the live server).
  - Suddenly, the gold foil is misaligned, the couple's names are upside down, or the video invitation server crashes with a `500 Server Error`.
  - Customers are upset, and the developer panics trying to fix files directly on the live server.
- **With CI/CD (Automated & Safe)**:
  - **CI (Continuous Integration)**: An automated quality-control inspector tests every change *in a sandbox* before it can ever touch production. Every commit triggers automated tests (checks all 94 test cases, verifies video rendering, checks database migrations, verifies static CSS/JS). If anything fails, the build is blocked with a ❌ red alert.
  - **CD (Continuous Deployment)**: Once all tests pass with a ✅ green checkmark, the system automatically packages the code, migrates the database, collects static files, and reloads the live web server with zero downtime.

---

## 2. Why CI/CD is Critical for Arts By Graphic

Our project is not just a simple blog; it is a complex hybrid platform combining:
1. **The Native 9:16 Video Invitation Engine**:
   - Computes 1080×1920 pixel coordinates for Bride & Groom face cutouts.
   - Generates procedural character motion (swaying, Sangeet dance bounce, Varmala lean).
   - Simulates physical particle dynamics (falling red rose petals, marigold drops).
   - *If someone modifies Pillow image operations without running tests, video generation will silently break!*
2. **Business Permissions & Account Rules**:
   - User `skcards123` receives unwatermarked full-HD downloads with zero fees.
   - Normal users get preview drafts or payment validation.
   - *CI ensures regression tests always verify these permission rules before deployment.*
3. **WhiteNoise Static File Fingerprinting**:
   - Compresses and generates MD5 hashes for CSS, JavaScript, fonts, and 3D textures.
   - *CI verifies `collectstatic` runs cleanly so live users never see broken styling or 404 assets.*
4. **Database Migration Consistency**:
   - Ensures any change to models in `cards/models.py` has a corresponding migration file created before deployment.

---

## 3. Visual Architecture of the CI/CD Pipeline

```mermaid
flowchart TD
    subgraph DeveloperWork ["1. Developer Machine"]
        A["Developer writes code\n(e.g., updates video studio or card views)"]
        B["Pushes branch to GitHub\n(git push origin main)"]
    end

    subgraph CI ["2. Continuous Integration (GitHub Actions)"]
        C["Trigger: Push or Pull Request"]
        C --> D["Step 1: Set up Python 3.11 Environment & Cache"]
        D --> E["Step 2: Syntax Linting (Flake8)"]
        E --> F["Step 3: Django System Check (python manage.py check)"]
        F --> G["Step 4: Check Migrations (makemigrations --check --dry-run)"]
        G --> H["Step 5: Verify Static Assets (collectstatic --noinput)"]
        H --> I["Step 6: Run 94 Unit Tests (python manage.py test cards)"]
    end

    subgraph Decision ["3. Quality Gate"]
        I -->|"Any Test Fails ❌"| J["Block Merge & Alert Developer\n(Production remains completely safe!)"]
        I -->|"All 94 Tests Pass ✅"| K["Quality Approved"]
    end

    subgraph CD ["4. Continuous Deployment (CD)"]
        K --> L{"Target Branch == main?"}
        L -->|"Yes"| M["Deploy to Production Server"]
        M --> N["PythonAnywhere WebApp Reload API\nOR\nVPS SSH Pull & Gunicorn Reload"]
        N --> O["Live Website Updated Automatically!\n(Zero Downtime)"]
    end

    A --> B --> C
```

---

## 4. Breakdown of the GitHub Actions Pipeline

The pipeline is defined in [`.github/workflows/ci-cd.yml`](file:///i:/E_Commerce/Wedding_Card_Sumit/.github/workflows/ci-cd.yml) and runs on high-speed Ubuntu cloud runners.

### Stage 1: Continuous Integration (CI)
| Step | Command Executed | What It Verifies |
| :--- | :--- | :--- |
| **Check out code** | `actions/checkout@v4` | Downloads the latest project commit into the clean sandbox runner. |
| **Python Setup & Cache** | `actions/setup-python@v5` | Boots Python 3.11 with pip package caching (runs builds in under 40 seconds). |
| **Install Dependencies** | `pip install -r requirements.txt` | Ensures all packages (Django, Pillow, WhiteNoise, Requests) install cleanly. |
| **Linting (Flake8)** | `flake8 . --count --select=E9,F63,F7,F82` | Catches syntax errors, undefined variables, and broken imports before execution. |
| **System Integrity** | `python manage.py check` | Verifies Django settings, model relationships, and installed apps. |
| **Migration Check** | `python manage.py makemigrations --check --dry-run` | Prevents the common bug where a developer changed `models.py` but forgot to generate migrations. |
| **Static Assets Check** | `python manage.py collectstatic --noinput` | Compresses and verifies CSS/JS/fonts with WhiteNoise manifest storage. |
| **Automated Test Suite** | `python manage.py test cards --verbosity=2` | Executes all **94 automated unit tests**: video engine, face cutouts, procedural motion, particles, views, permissions, and status polling. |

### Stage 2: Continuous Deployment (CD)
Only executes when **Continuous Integration passes 100%** on the `main` branch.
- **PythonAnywhere WebApp Reload**:
  - Uses the official PythonAnywhere REST API:
    ```bash
    curl -X POST -H "Authorization: Token $PYTHONANYWHERE_TOKEN" \
      "https://www.pythonanywhere.com/api/v0/user/$PYTHONANYWHERE_USER/webapps/$PYTHONANYWHERE_DOMAIN/reload/"
    ```
- **Generic VPS / Cloud Server (SSH)**:
  - Connects securely via SSH private key.
  - Pulls code, runs `migrate --noinput`, runs `collectstatic --noinput`, and gracefully restarts WSGI/Gunicorn.

---

## 5. How to Set Up & Activate CI/CD on GitHub

### Step 1: Push the Workflow to GitHub
The workflow file is already created at [`.github/workflows/ci-cd.yml`](file:///i:/E_Commerce/Wedding_Card_Sumit/.github/workflows/ci-cd.yml).
When you are ready, commit and push your project to your GitHub repository:
```bash
git add .github/workflows/ci-cd.yml
git commit -m "feat: add automated CI/CD pipeline for Django and Video Studio"
git push origin main
```

### Step 2: Configure Deployment Secrets (For Automatic Deployment)
If deploying to **PythonAnywhere**:
1. Log into PythonAnywhere and go to **Account** $\rightarrow$ **API Token** $\rightarrow$ click **Create a new API token**.
2. In your GitHub repository:
   - Go to **Settings** $\rightarrow$ **Secrets and variables** $\rightarrow$ **Actions**.
   - Click **New repository secret** and add:
     - `PYTHONANYWHERE_TOKEN`: Your API token from PythonAnywhere.
     - `PYTHONANYWHERE_USER`: Your PythonAnywhere username (e.g., `skcards`).
     - `PYTHONANYWHERE_DOMAIN`: Your live domain (e.g., `skcards.pythonanywhere.com`).

*(If deploying via VPS/SSH instead, add `SERVER_HOST`, `SERVER_USER`, and `SERVER_SSH_KEY`).*

---

## 6. How to Use CI/CD in Daily Development

1. **Working on Features**:
   - Create a feature branch: `git checkout -b feature/sangeet-dance-effects`
   - Make your changes and test locally: `python manage.py test cards`
2. **Pushing & Pull Requests**:
   - Push your branch to GitHub and open a Pull Request.
   - GitHub Actions will automatically start running your 94 unit tests.
   - You will see a live status box in GitHub:
     - 🟡 **Yellow Circle**: Tests are running.
     - 🔴 **Red Cross**: A test failed! Click "Details" to see the exact line of code that broke.
     - 🟢 **Green Checkmark**: All 94 tests passed!
3. **Merging to Production**:
   - Once the green checkmark appears, click **Merge pull request**.
   - The CD pipeline automatically deploys the updated code and reloads the production server in seconds!

---

## 7. Safety & Security Rules

1. **Never Commit Passwords or Secret Keys**:
   - Your production `SECRET_KEY`, database passwords, and API keys (`MAILBUSTER_API_KEY`, `GEMINI_API_KEY`) must always stay in environment variables or GitHub Secrets—never in git files.
2. **Never Commit the SQLite Database File (`db.sqlite3`)**:
   - The production database contains real customer orders and user accounts. Keep `db.sqlite3` in `.gitignore`.
3. **Zero Downtime Reloads**:
   - PythonAnywhere and Gunicorn support graceful reloads without terminating in-flight visitor connections.
