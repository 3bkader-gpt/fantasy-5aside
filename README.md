<div align="center">

# ⚽🏆 5-a-side Fantasy Football SaaS

### Multi-Tenant Community Football League Management & Tournament Engine

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1.svg?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-D71F00.svg)](https://www.sqlalchemy.org/)
[![Supabase](https://img.shields.io/badge/Supabase-Storage-3ECF8E.svg?logo=supabase&logoColor=white)](https://supabase.com/)
[![Render](https://img.shields.io/badge/Render-Deploy%20Ready-black.svg?logo=render&logoColor=white)](https://render.com/)
[![Pytest](https://img.shields.io/badge/Tests-Pytest%20Passing-brightgreen.svg?logo=pytest&logoColor=white)](tests/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**True Multi-Tenancy • Knockout Tournament Generator • Triple-Layer Anti-Cheat Voting • Background Workers**

[Features](#-core-gameplay-features) • [Architecture](#-architecture--system-design) • [Anti-Cheat Engine](#-anti-cheat-voting-pipeline) • [Deployment](#-deploying-to-production-render) • [Local Development](#-running-locally-development)

</div>

---

## 🎯 Overview

**5-a-side Fantasy Football SaaS** is a comprehensive, production-grade multi-tenant platform built specifically for amateur, 5-a-side community matches, friend groups, local clubs, and company tournaments.

It transforms informal matches into a structured competitive ecosystem by automating:
- Instant player profile creation & dynamic stats aggregation.
- Head-to-Head (H2H) knockout cup brackets that resolve automatically based on live match participant rosters.
- MVP voting protected by hardware fingerprinting and rate-limited claim locks.
- Isolated multi-tenant league environments served dynamically under custom URL slugs (`/l/your-league`).

---

## 🏗 Architecture & System Design

```mermaid
flowchart TD
    User["👥 Community Players & League Admins"]
    AppGateway["🌐 FastAPI Application Router"]
    
    subgraph Multi-Tenant Isolation
        TenantResolver["🔑 Tenant Resolver & Context Middleware (/l/{slug})"]
        TenantDB[("🐘 PostgreSQL / SQLite DB<br/>Tenant-scoped schemas & claim-locks")]
    end
    
    subgraph Core Domain Engines
        MatchEngine["⚽ Dynamic Player Scoring & Stats Engine"]
        CupEngine["🏆 Knockout Cup Auto-Resolution"]
        AntiCheat["🛡️ Triple-Layer MVP Voting Engine"]
    end
    
    subgraph Async Infrastructure
        Workers["⚙️ BackgroundTasks Worker Pool"]
        SupabaseBucket["☁️ Supabase Cloud Media (Match Galleries)"]
        NotificationQueue["📬 WebPush (VAPID) & Transactional Emails"]
    end

    User -->|HTTP / Form Submissions| AppGateway
    AppGateway --> TenantResolver
    TenantResolver --> MatchEngine
    TenantResolver --> CupEngine
    TenantResolver --> AntiCheat

    MatchEngine --> TenantDB
    CupEngine --> TenantDB
    AntiCheat --> TenantDB

    MatchEngine -->|Trigger Notifications| Workers
    Workers --> NotificationQueue
    Workers -->|Sync Match Photos| SupabaseBucket
```

---

## 🛡️ Anti-Cheat Voting Pipeline

To preserve fairness during community MVP voting, the application implements a deterministic triple-layer verification mechanism:

```mermaid
sequenceDiagram
    autonumber
    actor Voter as Voter (Mobile / Web)
    participant Edge as Edge Middleware
    participant Validator as Anti-Cheat Guard
    participant DB as League Database

    Voter->>Edge: POST /matches/{id}/vote-mvp (player_id)
    Edge->>Validator: Inspect Request Metadata
    Validator->>Validator: Compute SHA-256 (Client IP + User-Agent Fingerprint)
    Validator->>Validator: Inspect LocalStorage Session Claim Token
    Validator->>DB: Query Recent Vote Claims (Match ID + Fingerprint)
    
    alt Duplicate Vote Detected
        DB-->>Validator: Existing Vote Found
        Validator-->>Voter: 403 Forbidden ("Cheating detected! One vote per device.")
    else Verified Unique
        Validator->>DB: Atomically Increment Player MVP Tally
        Validator->>DB: Store Hash & Issue Signed Claim Token
        Validator-->>Voter: 200 OK ("Vote Registered Successfully")
    end
```

---

## 🌟 Core Gameplay Features

- **Dynamic Players:** No pre-registration required. Simply input a name during match score entry, and the player is automatically created, matched, and indexed across all seasons.
- **Advanced Scoring Engine:** Calculates points automatically using goals, assists, saves, MVP awards, clean sheets, and match outcomes (including integer-division formulas for Goalkeeper saves and penalty deductions).
- **H2H Monthly Cup:** Automatically generates a knockout bracket for the top 10 ranked players. Matchups resolve automatically when both players participate in the same match, with full support for a co-op final rule.
- **Player Analytics:** Deep-dive statistics showing Win Rates, Goal Contribution ratios, historical form trajectories (🔥 Hot / ❄️ Cold), and all-time records.
- **Automated Seasons & Hall of Fame:** Seasons auto-reset on a configurable cadence (default: every 4 matches). Crowned champions are immortalized in the Hall of Fame while career stats persist into All-Time records.

---

## 🚀 Enterprise SaaS Capabilities (v3.0)

- **True Multi-Tenancy:** Automated Onboarding Wizard allowing any organizer to spin up an isolated League instance with custom branding and a dedicated URL slug (`/l/my-league`).
- **Superadmin Dashboard:** Protected operational control center for platform owners to audit active leagues, review platform metrics, and execute soft deletes.
- **Non-Blocking Background Workers:** Transactional emails (Account verification and password resets) and VAPID Web Push notifications are dispatched asynchronously with database claim-locking.
- **Cloud Media Storage:** Native integration with **Supabase Storage** for Match Galleries, featuring automated cleanup routines for orphaned files.
- **Robust Data Integrity:** Timezone-aware token expirations, soft-deletions, and strict SQLAlchemy transactional boundaries.

---

## 📖 Deep Architecture & Documentation

Comprehensive architectural design records and domain rules are preserved in the documentation directory:
- 📚 **[Domain Documentation Index](docs/README.md)** — Complete specifications for Auth, League Lifecycle, Scoring Formulas, and Tournament Algorithms.
- 🏗️ **[System Architecture & Technical Context](docs/project/context.md)** — Deep architectural decisions, data models, and trade-offs.
- 🗺️ **[SaaS Master Plan & Roadmap](docs/project/saas_plan.md)** — Detailed milestone track and architectural roadmap.

---

## 🛠️ Tech Stack

- **Backend Framework:** Python 3.10+, [FastAPI](https://fastapi.tiangolo.com/)
- **Database & ORM:** 
  - Production: PostgreSQL via [SQLAlchemy 2.0](https://www.sqlalchemy.org/) (Row locking & ACID transactions)
  - Local/Testing: SQLite with zero-dependency fallback
- **Frontend & Rendering:** Server-Side Rendered Jinja2 templates, HTML5, Modern CSS3, Vanilla JavaScript
- **Cloud Integrations:** Supabase Storage (Match Media), Brevo (SMTP/Transactional Email), PyWebPush (VAPID)

---

## 💻 Running Locally (Development)

```bash
# 1. Clone the repository
git clone https://github.com/3bkader-gpt/fantasy-5aside.git
cd fantasy-5aside

# 2. Configure Python virtual environment
python -m venv .venv

# On Linux/macOS:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start local development server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open your browser at `http://127.0.0.1:8000` to access the platform.

---

## 🧪 Running Automated Tests

The application features a test suite covering league lifecycles, voting integrity, and scoring formulas:

```bash
# Run all tests with pytest
pytest -v
```

---

## ☁️ Deploying to Production (Render Blueprint)

This repository includes a native `render.yaml` Blueprint for 1-click deployments to [Render.com](https://render.com/).

### Quick Deploy:
1. Create a **PostgreSQL Database** on Render.
2. Under **Blueprints**, connect this repository and attach the `DATABASE_URL`.
3. Provide the production environment variables:
   - `ENV=production`
   - `SECRET_KEY` = Strong 256-bit cryptographic string for session security.
   - `BASE_URL` = Production domain (e.g., `https://fantasy.example.com`).

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
