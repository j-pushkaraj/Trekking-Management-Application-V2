<div align="center">

<img src="https://capsule-render.vercel.app/api?type=soft&color=0:090a0f,55:111827,100:1e293b&height=175&section=header&text=Trekking%20Management%20V2&fontSize=38&fontColor=f8fafc&fontAlignY=42&desc=Full-Stack%20Expedition%20Platform%20%7C%20Vue%203%20%2B%20Flask%20%2B%20Redis%20%2B%20Celery&descColor=94a3b8&descAlignY=66&descSize=15&animation=fadeIn" width="100%" alt="Trekking Management Application V2 Banner" />

<p>
  <img src="https://img.shields.io/github/stars/j-pushkaraj/Trekking-Management-Application-V2?style=flat-square&labelColor=090A0F&color=1E293B" alt="Stars" />
  <img src="https://img.shields.io/github/forks/j-pushkaraj/Trekking-Management-Application-V2?style=flat-square&labelColor=090A0F&color=1E293B" alt="Forks" />
  <img src="https://img.shields.io/github/repo-size/j-pushkaraj/Trekking-Management-Application-V2?style=flat-square&labelColor=090A0F&color=1E293B" alt="Repo Size" />
  <img src="https://img.shields.io/github/last-commit/j-pushkaraj/Trekking-Management-Application-V2?style=flat-square&labelColor=090A0F&color=1E293B" alt="Last Commit" />
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.8+-1E293B?logo=python&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Python" />
  <img src="https://img.shields.io/badge/Flask-3.1-1E293B?logo=flask&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Flask" />
  <img src="https://img.shields.io/badge/Vue.js-3.5-1E293B?logo=vuedotjs&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Vue 3" />
  <img src="https://img.shields.io/badge/Vite-8.0-1E293B?logo=vite&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Vite" />
  <img src="https://img.shields.io/badge/Redis-8.0-1E293B?logo=redis&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Redis" />
  <img src="https://img.shields.io/badge/Celery-5.6-1E293B?logo=celery&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Celery" />
  <img src="https://img.shields.io/badge/Bootstrap-5.3-1E293B?logo=bootstrap&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Bootstrap" />
  <img src="https://img.shields.io/badge/Chart.js-4.5-1E293B?logo=chartdotjs&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="Chart.js" />
  <img src="https://img.shields.io/badge/SQLite-1E293B?logo=sqlite&style=flat-square&labelColor=090A0F&logoColor=E2E8F0" alt="SQLite" />
</p>

<p>
  <a href="#overview"><strong>Overview</strong></a> •
  <a href="#features"><strong>Features</strong></a> •
  <a href="#architecture"><strong>Architecture</strong></a> •
  <a href="#tech-stack"><strong>Tech Stack</strong></a> •
  <a href="#getting-started"><strong>Getting Started</strong></a> •
  <a href="#api-reference"><strong>API Reference</strong></a> •
  <a href="#structure"><strong>Structure</strong></a>
</p>

</div>

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

<a id="overview"></a>
## Overview

**Trekking Management Application (V2)** is a full-stack, role-based expedition planning, booking, and operations platform engineered with a decoupled **Vue 3 SPA** frontend and a **Flask RESTful API** backend backed by **SQLite**, **Redis**, and **Celery**.

Designed to orchestrate end-to-end trekking workflows across three distinct portals—**Administrator**, **Trek Staff**, and **Trekker**—the platform delivers:

- **⚡ Sub-Second Trek Discovery**: Public open-trek feeds are cached in **Redis** (`open_treks` key with a `60s` TTL) and automatically invalidated on every trek creation, update, deletion, booking, or cancellation.
- **⚙️ Distributed Background Workers**: **Celery Worker + Celery Beat** offload asynchronous CSV booking-history exports (with live status polling), daily upcoming-departure email reminders (`19:30 IST`), and monthly HTML executive activity digests (`1st of every month @ 00:00 IST`).
- **🔐 Role-Based JWT Security**: Token-based authentication via **Flask-JWT-Extended** (24-hour token lifecycle with embedded `role` claims) paired with **Vue Router** navigation guards.
- **📊 Real-Time Executive Analytics**: **Chart.js** visualizations tracking top booked expeditions and active participant engagement directly inside the Admin console.

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

<a id="features"></a>
## Role-Based Features Showcase

| Role | Core Capabilities | Operational Highlights |
|---|---|---|
| **🛡️ Administrator** | • Full CRUD on trek routes (difficulty: `Easy`, `Moderate`, `Hard`, `Very Hard`, dates, slots, status)<br>• Provision & assign Trek Staff to expeditions<br>• Search & audit users, staff, and global booking history | • Toggle user `is_active` status to suspend/blacklist accounts<br>• Live **Chart.js** popularity & participation analytics<br>• Manually trigger Celery daily reminders & monthly HTML reports |
| **🧭 Trek Staff** | • Dedicated dashboard of assigned expeditions<br>• Live participant roster with contact & booking status details<br>• Real-time slot capacity adjustments | • Manage trek lifecycle states (`Pending`, `Approved`, `Open`, `Closed`, `Started`, `Completed`)<br>• Marking a trek `Completed` automatically transitions all `Booked` participants to `Completed` |
| **🎒 Trekker / User** | • Multi-criteria catalog filtering (`search`, `difficulty`, `location`, `duration`)<br>• Instant booking with overbooking & duplicate-booking protection<br>• Booking ledger with one-click cancellation & slot reclamation | • Async **CSV Booking Export** via Celery with live frontend task polling & download link<br>• Self-service profile & password updates |

### Asynchronous Jobs & Caching Matrix

| Workflow | Engine | Schedule / Trigger | Behavior |
|---|---|---|---|
| **Open Trek Catalog Cache** | Redis (`db=0`) | `60s` TTL + Write-Through Invalidation | Caches `Approved` / `Open` treks under key `open_treks`; purged immediately on admin/staff/user mutations. |
| **Booking History CSV Export** | Celery Worker | On-Demand (`POST /api/jobs/export-bookings`) | Generates `<task_id>.csv` in `backend/static/exports/` and returns a downloadable static URL via status polling. |
| **Upcoming Trek Reminders** | Celery Beat + SMTP | Daily @ `19:30 IST` (or Admin Trigger) | Scans active `Booked` treks starting within the next 3 days and dispatches preparation reminders over TLS SMTP. |
| **Monthly Activity Digest** | Celery Beat + SMTP | 1st of Month @ `00:00 IST` (or Admin Trigger) | Compiles total treks, completed participations, and top 3 popular treks into a styled HTML report saved & emailed to Admin. |

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

<a id="architecture"></a>
## System Architecture

```mermaid
flowchart LR
    subgraph Client["Frontend SPA - Vite + Vue 3 (Port 5173)"]
        UI["Vue 3 + Bootstrap 5 Views"]
        Router["Vue Router Role Guards"]
        Charts["Chart.js Analytics"]
        UI --> Router
        UI --> Charts
    end

    subgraph API["Backend REST API - Flask (Port 5001)"]
        Flask["Flask Blueprints (/api/*)"]
        JWT["Flask-JWT-Extended Auth"]
        ORM["SQLAlchemy ORM"]
        Flask --> JWT
        Flask --> ORM
    end

    subgraph Storage["Data & Cache Layer"]
        SQLite[("SQLite - trekking.sqlite3")]
        Redis[("Redis Cache & Broker - Port 6379")]
    end

    subgraph Async["Celery Async Engine (Asia/Kolkata)"]
        Beat["Celery Beat Scheduler"]
        Worker["Celery Task Worker"]
        SMTP["Gmail SMTP TLS Mailer"]
        Files["Static CSV Exports & HTML Reports"]
    end

    UI <-->|REST JSON + Bearer JWT| Flask
    ORM <--> SQLite
    Flask <-->|Cache open_treks - 60s TTL| Redis
    Flask -->|Enqueue Async Tasks| Redis
    Beat -->|Crontab Schedules| Redis
    Redis --> Worker
    Worker --> ORM
    Worker --> SMTP
    Worker --> Files
    Files -.->|/api/static/*| UI

    style UI fill:#0f172a,stroke:#64748b,stroke-width:1.5px,color:#f8fafc
    style Router fill:#111827,stroke:#818cf8,stroke-width:1.5px,color:#f8fafc
    style Charts fill:#1e293b,stroke:#94a3b8,stroke-width:1.5px,color:#f8fafc
    style Flask fill:#0b1120,stroke:#38bdf8,stroke-width:1.5px,color:#f8fafc
    style JWT fill:#171c2b,stroke:#a5b4fc,stroke-width:1.5px,color:#f8fafc
    style ORM fill:#0f172a,stroke:#64748b,stroke-width:1.5px,color:#f8fafc
    style SQLite fill:#111827,stroke:#818cf8,stroke-width:1.5px,color:#f8fafc
    style Redis fill:#1e293b,stroke:#94a3b8,stroke-width:1.5px,color:#f8fafc
    style Beat fill:#0b1120,stroke:#38bdf8,stroke-width:1.5px,color:#f8fafc
    style Worker fill:#171c2b,stroke:#a5b4fc,stroke-width:1.5px,color:#f8fafc
    style SMTP fill:#0f172a,stroke:#64748b,stroke-width:1.5px,color:#f8fafc
    style Files fill:#111827,stroke:#818cf8,stroke-width:1.5px,color:#f8fafc
```

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

<a id="tech-stack"></a>
## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend Framework** | ![Vue 3](https://img.shields.io/badge/Vue.js-3.5-1E293B?logo=vuedotjs&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) ![Vite](https://img.shields.io/badge/Vite-8.0-1E293B?logo=vite&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | Reactive Single-Page Application with fast HMR bundling |
| **Routing & UI** | ![Vue Router](https://img.shields.io/badge/Vue_Router-4.6-1E293B?logo=vuedotjs&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) ![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-1E293B?logo=bootstrap&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | Role-guarded client routes and responsive component layout |
| **Data Visualization** | ![Chart.js](https://img.shields.io/badge/Chart.js-4.5-1E293B?logo=chartdotjs&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | Interactive Admin dashboard charts for trek popularity & participation |
| **Backend API** | ![Flask](https://img.shields.io/badge/Flask-3.1-1E293B?logo=flask&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) ![Flask-CORS](https://img.shields.io/badge/Flask--CORS-6.0-1E293B?logo=flask&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | Modular Blueprint REST API (`auth`, `admin`, `staff`, `user`, `jobs`) |
| **Authentication** | ![JWT](https://img.shields.io/badge/Flask--JWT--Extended-4.7-1E293B?logo=jsonwebtokens&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | Stateless Bearer JWTs with role claims and Werkzeug password hashing |
| **Database & ORM** | ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-1E293B?logo=sqlalchemy&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) ![SQLite](https://img.shields.io/badge/SQLite-3-1E293B?logo=sqlite&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | Relational schema (`User`, `Trek`, `Booking`) with cascading deletes |
| **Caching & Queue** | ![Redis](https://img.shields.io/badge/Redis-8.0-1E293B?logo=redis&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) ![Celery](https://img.shields.io/badge/Celery-5.6-1E293B?logo=celery&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | 60s catalog caching, message broker, async workers, and Beat cron scheduler |
| **Email Delivery** | ![SMTP](https://img.shields.io/badge/Python_smtplib-TLS-1E293B?logo=gmail&style=flat-square&labelColor=090A0F&logoColor=E2E8F0) | Automated plain-text reminders and styled HTML monthly digests |

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

<a id="getting-started"></a>
## Getting Started

### Prerequisites
- **Python** `3.8+`
- **Node.js** `^22.18.0` or `>=24.12.0` & **npm**
- **Redis Server** running locally on `localhost:6379`

### 1. Clone & Set Up the Backend

```bash
git clone https://github.com/j-pushkaraj/Trekking-Management-Application-V2.git
cd Trekking-Management-Application-V2/backend

python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Set Up the Frontend

```bash
cd ../frontend
npm install
```

### 3. Run All Services

Open **5 terminals** to run the full stack with live caching and scheduled jobs:

| Service | Directory | Command | Endpoint / Port |
|---|---|---|---|
| **1. Redis Server** | Any | `redis-server` *(verify with `redis-cli ping` → `PONG`)* | `localhost:6379` |
| **2. Celery Worker** | `backend/` | `celery -A celery_app worker --loglevel=info` *(Windows: add `-P solo`)* | Redis Broker |
| **3. Celery Beat** | `backend/` | `celery -A celery_app beat --loglevel=info` | Cron (`Asia/Kolkata`) |
| **4. Flask API** | `backend/` | `python app.py` *(auto-creates tables & seeds admin)* | `http://127.0.0.1:5001` |
| **5. Vue Frontend** | `frontend/` | `npm run dev` | `http://localhost:5173` |

### Default Admin Credentials

Automatically seeded on first startup of `backend/app.py`:

| Role | Username | Password | Email |
|---|---|---|---|
| `admin` | `admin` | `admin@123` | `admin@trek.com` |

> **Tip**: Provision Staff accounts from the **Admin Dashboard**, and self-register Trekker accounts at `/register`. Update SMTP credentials in `backend/tasks.py` before deploying email jobs to production.

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

<a id="api-reference"></a>
## API Reference

<details open>
<summary><strong>Click to expand / collapse all REST API Endpoints (Base prefix: <code>/api</code>)</strong></summary>

### Authentication
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/register` | Public | Register a new Trekker account (`username`, `email`, `password`, `phone_number`). |
| `POST` | `/api/login` | Public | Authenticate credentials and receive a JWT `access_token` with role claims. |

### Administrator Operations
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/admin/stats` | Admin | System totals + top 5 popular treks & participation datasets for Chart.js. |
| `GET` / `POST` | `/api/admin/treks` | Admin | Search/list all treks (`?search=`) or create a new trek (invalidates Redis cache). |
| `PUT` / `DELETE` | `/api/admin/treks/<trek_id>` | Admin | Update or delete an existing trek (invalidates Redis cache). |
| `GET` / `POST` | `/api/admin/staff` | Admin | List all staff accounts or create a new staff member. |
| `GET` | `/api/admin/users` | Admin | List and search non-admin users (`?search=`). |
| `PUT` | `/api/admin/users/<user_id>/status` | Admin | Activate or deactivate/blacklist a user (`{"is_active": true/false}`). |
| `GET` | `/api/admin/bookings` | Admin | Audit global booking history ordered newest-first (`?search=`). |

### Staff Operations
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/staff/treks` | Staff | Retrieve treks assigned to the logged-in staff member with active counts. |
| `GET` | `/api/staff/treks/<trek_id>/participants` | Staff | List participant bookings and contact details for an assigned trek. |
| `PUT` | `/api/staff/treks/<trek_id>` | Staff | Update `trek_available_slots` and `trek_status` (`Pending`/`Approved`/`Open`/`Closed`/`Started`/`Completed`). |

### Trekker / User Operations
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` / `PUT` | `/api/user/profile` | Auth | View or update email, phone number, and password. |
| `GET` | `/api/user/treks` | Auth | List `Approved`/`Open` treks from 60s Redis cache with `?search=`, `?difficulty=`, `?location=`, `?duration=`. |
| `POST` | `/api/user/bookings` | Auth | Book an `Open` trek (`{"trek_id": <id>}`) with slot decrement & cache invalidation. |
| `GET` | `/api/user/bookings` | Auth | Fetch the authenticated user's booking ledger. |
| `PUT` | `/api/user/bookings/<booking_id>/cancel` | Auth | Cancel an active booking and reclaim the slot. |

### Async Batch Jobs & Artifacts
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/jobs/export-bookings` | Auth | Queue Celery CSV export task; returns `202` with `task_id`. |
| `GET` | `/api/jobs/task-status/<task_id>` | Auth | Poll Celery task status and retrieve `download_url` upon `SUCCESS`. |
| `POST` | `/api/jobs/trigger-reminders` | Admin | Manually dispatch daily upcoming-trek departure reminders. |
| `POST` | `/api/jobs/trigger-monthly-report` | Admin | Manually generate & email the monthly HTML activity digest. |
| `GET` | `/api/static/<filename>` | Public | Serve generated CSV exports and HTML activity reports. |

</details>

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

<a id="structure"></a>
## Project Structure

```text
Trekking-Management-Application-V2/
├── backend/
│   ├── app.py                     # Flask entrypoint, blueprint registration & admin seeder (Port 5001)
│   ├── celery_app.py              # Celery broker/backend config & Beat crontab schedules
│   ├── tasks.py                   # Async tasks: CSV export, daily reminders, monthly HTML report, SMTP
│   ├── requirements.txt           # Pinned backend Python dependencies
│   ├── instance/
│   │   └── trekking.sqlite3       # SQLite database file
│   ├── models/
│   │   └── models.py              # SQLAlchemy ORM models (User, Trek, Booking)
│   └── routes/
│       ├── auth.py                # Registration & JWT login endpoints
│       ├── admin.py               # Admin CRUD, user status, bookings & Chart.js stats
│       ├── staff.py               # Staff trek management & participant rosters
│       ├── user.py                # Redis-cached trek browsing, booking, cancellation & profile
│       ├── jobs.py                # Celery job dispatch & async status polling
│       └── trek.py                # Reserved trek blueprint module
├── frontend/
│   ├── index.html                 # SPA HTML shell
│   ├── package.json               # Vue 3, Vite 8, Bootstrap 5, Chart.js dependencies
│   ├── vite.config.js             # Vite dev server & plugin configuration
│   └── src/
│       ├── main.js                # App bootstrap & Bootstrap CSS/JS imports
│       ├── App.vue                # Root Vue layout
│       ├── routers/
│       │   └── index.js           # Client routes & JWT role navigation guards
│       ├── assets/
│       │   └── trekking_bg.png    # Background artwork
│       └── components/
│           ├── HomeView.vue       # Public landing page
│           ├── LoginView.vue      # Unified login interface
│           ├── RegisterView.vue   # Trekker sign-up form
│           ├── AdminView.vue      # Admin console + Chart.js analytics + job triggers
│           ├── StaffView.vue      # Staff expedition & roster manager
│           └── UserView.vue       # Trekker catalog, booking ledger & CSV exporter
├── requirements.txt               # Root requirements file
└── README.md
```

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg" width="100%" alt="" />
</div>

## Author & License

<div align="center">

Crafted by **[Pushkaraj Joshi](https://github.com/j-pushkaraj)** · Distributed under the **MIT License**.

<img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/footer.svg" width="100%" alt="Footer Wave" />

</div>
