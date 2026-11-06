# 🏔️ Trekking Management Application (V2)

<p align="center">
  <strong>A modern, full-stack expedition scheduling, reservation, and management platform.</strong><br>
  Built with <strong>Vue 3</strong>, <strong>Flask</strong>, <strong>Redis</strong>, <strong>Celery</strong>, and <strong>Bootstrap 5</strong>.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.8+" />
  <img src="https://img.shields.io/badge/Flask-3.1-black?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/Vue.js-3.5-4FC08D?style=for-the-badge&logo=vue.js&logoColor=white" alt="Vue 3" />
  <img src="https://img.shields.io/badge/Vite-8.0-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Redis-8.0-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis" />
  <img src="https://img.shields.io/badge/Celery-5.6-37814A?style=for-the-badge&logo=celery&logoColor=white" alt="Celery" />
  <img src="https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white" alt="Bootstrap 5" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
</p>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [System Architecture](#-system-architecture)
- [Key Features by Role](#-key-features-by-role)
  - [🛡️ Administrator](#-administrator)
  - [🧭 Trek Staff](#-trek-staff)
  - [🎒 Trekker / User](#-trekker--user)
- [⚡ Asynchronous Tasks & Caching](#-asynchronous-tasks--caching)
- [💻 Tech Stack](#-tech-stack)
- [📂 Project Structure](#-project-structure)
- [🔌 API Endpoints](#-api-endpoints)
- [🚀 Quickstart & Installation](#-quickstart--installation)
  - [Prerequisites](#prerequisites)
  - [Backend Setup](#backend-setup)
  - [Frontend Setup](#frontend-setup)
  - [Running the Services](#running-the-services)
- [🔑 Default Credentials](#-default-credentials)
- [📸 Screenshots & Preview](#-screenshots--preview)
- [🗺️ Roadmap](#-roadmap)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)
- [👤 Author](#-author)

---

## 🌟 Overview

The **Trekking Management Application (V2)** is a role-based web platform designed to streamline outdoor trek planning, bookings, participant coordination, and administrative reporting. 

It solves real-world operational challenges for trekking organizations by providing:
- **Low-Latency Browsing**: In-memory Redis caching with automated cache invalidation on booking mutations.
- **Background Job Offloading**: Celery task workers for automated transactional emails, daily trek departure reminders, async CSV export with live status polling, and monthly HTML analytics digests.
- **Granular Access Control**: Token-based security powered by Flask-JWT-Extended and Vue Router navigation guards.
- **Interactive Visualizations**: Dynamic Chart.js analytics for trek popularity and trekker participation metrics.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Client["Frontend Client (Port 5173)"]
        UI["Vue 3 + Bootstrap 5 UI"]
        Router["Vue Router Guards (JWT)"]
        Charts["Chart.js Analytics"]
        UI --> Router
        UI --> Charts
    end

    subgraph Server["Backend API (Port 5001)"]
        Flask["Flask RESTful API"]
        JWT["JWT Authentication"]
        SQLA["SQLAlchemy ORM"]
        Flask --> JWT
        Flask --> SQLA
    end

    subgraph Data["Storage & Caching"]
        DB[("SQLite Database")]
        Cache[("Redis Cache (Port 6379)")]
    end

    subgraph WorkerLayer["Asynchronous Worker Engine"]
        Broker[("Redis Message Broker")]
        CeleryWorker["Celery Worker"]
        CeleryBeat["Celery Beat Scheduler"]
        SMTP["SMTP Mail Service (Gmail TLS)"]
    end

    UI <-->|HTTP / REST JSON| Flask
    Flask <--> DB
    Flask <-->|Trek Feed Cache (TTL 60s)| Cache
    Flask -->|Enqueue Tasks| Broker
    CeleryBeat -->|Scheduled Cron| Broker
    Broker --> CeleryWorker
    CeleryWorker --> SQLA
    CeleryWorker --> SMTP
    CeleryWorker -->|Export CSV & HTML Reports| Flask
```

---

## 🎯 Key Features by Role

### 🛡️ Administrator
- **Trek Route Operations**: Create, edit, and delete trek packages with difficulty ratings (`Easy`, `Moderate`, `Hard`, `Very Hard`), slot caps, dates, and descriptions.
- **Staff Provisioning & Assignment**: Register dedicated staff members and assign them to specific upcoming expeditions.
- **User & Staff Moderation**: Search, audit, toggle active/inactive status, or blacklist abusive accounts.
- **Live Analytics Dashboard**: Visual Chart.js bar and doughnut charts illustrating popular treks and booking conversion trends.
- **Manual & Scheduled Job Triggers**: Directly dispatch batch daily email reminders and generate monthly HTML activity digests from the admin console.

### 🧭 Trek Staff
- **Assigned Expeditions**: Dedicated overview of all treks assigned by the administration.
- **Participant Roster**: Instant access to real-time attendee lists with full booking statuses and dates.
- **Lifecycle Management**: Adjust available slot capacity, toggle trek visibility (`Available` / `Closed`), and mark expeditions as `Completed`.

### 🎒 Trekker / User
- **Search & Discovery**: Browse catalog with multi-attribute filtering (location, difficulty, duration, availability).
- **Seamless Booking**: One-click booking with instant slot decrementing and validation.
- **Cancellation & Booking Ledger**: View past and upcoming itineraries with real-time cancellation capability.
- **Async CSV Export**: Export comprehensive booking history to CSV via background Celery tasks with interactive frontend polling.
- **Profile Management**: Update contact numbers, email addresses, and security credentials.

---

## ⚡ Asynchronous Tasks & Caching

| Component | Technology | Trigger / Interval | Description |
|---|---|---|---|
| **Trek Feed Caching** | Redis | 60s TTL / On Mutation | Caches public trek catalogs to minimize database reads; automatically purged when treks or slots are modified. |
| **Booking CSV Export** | Celery Worker | User On-Demand | Generates user booking archives asynchronously; front-end displays live progress polling and download alerts. |
| **Upcoming Trek Reminders** | Celery + Beat | Daily @ 19:30 IST | Scans for treks departing within 3 days and automatically delivers preparation instructions via SMTP email. |
| **Monthly Activity Report** | Celery + Beat | 1st of every month @ 00:00 IST | Compiles monthly booking metrics, top-performing treks, and emails a stylized HTML report to the administrator. |

---

## 💻 Tech Stack

### Frontend
- **Framework**: [Vue.js 3](https://vuejs.org/) (Composition API)
- **Bundler & Tooling**: [Vite 8](https://vitejs.dev/)
- **Routing**: [Vue Router 4](https://router.vuejs.org/) with meta auth guards
- **Styling**: [Bootstrap 5.3](https://getbootstrap.com/)
- **Charts & Data Viz**: [Chart.js 4](https://www.chartjs.org/)

### Backend
- **Framework**: [Flask 3.1](https://flask.palletsprojects.com/)
- **ORM & Database**: [Flask-SQLAlchemy 3.1](https://flask-sqlalchemy.palletsprojects.com/) & [SQLite](https://www.sqlite.org/)
- **Authentication**: [Flask-JWT-Extended 4.7](https://flask-jwt-extended.readthedocs.io/)
- **Cross-Origin**: [Flask-CORS 6.0](https://flask-cors.readthedocs.io/)
- **Task Queue**: [Celery 5.6](https://docs.celeryq.dev/)
- **Caching & Broker**: [Redis 8.0](https://redis.io/)
- **Mailing**: Python `smtplib` + MIME HTML templates via TLS

---

## 📂 Project Structure

```text
Trekking-Management-Application-V2/
├── backend/
│   ├── app.py                   # Main Flask API entrypoint & auto-seeder
│   ├── celery_app.py            # Celery instance & Celery Beat crontab schedules
│   ├── tasks.py                 # Async task implementations (Email, CSV, Reports)
│   ├── requirements.txt         # Backend Python dependencies
│   ├── instance/
│   │   └── trekking.sqlite3     # SQLite persistent database
│   ├── models/
│   │   └── models.py            # SQLAlchemy models (User, Trek, Booking)
│   ├── routes/
│   │   ├── auth.py              # Login, registration, JWT dispatch
│   │   ├── admin.py             # Administrative endpoints & Chart.js data feed
│   │   ├── staff.py             # Staff controls & participant inspection
│   │   ├── user.py              # User portal, Redis cached trek retrieval
│   │   └── jobs.py              # Celery background job endpoints & polling
│   └── static/
│       ├── exports/             # Generated CSV user booking archives
│       └── reports/             # Rendered monthly HTML analytics reports
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── HomeView.vue     # Public landing showcase
│   │   │   ├── LoginView.vue    # Unified authentication page
│   │   │   ├── RegisterView.vue # Trekker onboarding form
│   │   │   ├── AdminView.vue    # Admin dashboard with Chart.js charts
│   │   │   ├── StaffView.vue    # Staff expedition panel
│   │   │   └── UserView.vue     # Trekker booking catalog & CSV export modal
│   │   ├── routers/
│   │   │   └── index.js         # Client-side routing & JWT role guards
│   │   ├── App.vue              # Main Vue application frame
│   │   └── main.js              # Vue initialization & Bootstrap loader
│   ├── package.json             # NPM dependencies & scripts
│   └── vite.config.js           # Vite server configuration
├── .gitignore                   # Git ignore policies
├── requirements.txt             # Root requirements pointer
└── README.md                    # Project documentation
```

---

## 🔌 API Endpoints

### 🔐 Authentication (`/api`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/login` | Public | Authenticates credentials and returns JWT bearer token + role. |
| `POST` | `/api/register` | Public | Registers a new user (`role='user'`). |

### 🛡️ Admin Services (`/api/admin`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/admin/stats` | Admin | Fetches system stats & aggregation data for Chart.js. |
| `GET` / `POST` | `/api/admin/treks` | Admin | Lists all treks or creates a new trek expedition. |
| `PUT` / `DELETE`| `/api/admin/treks/<id>` | Admin | Modifies or deletes an existing trek route. |
| `GET` / `POST` | `/api/admin/staff` | Admin | Retrieves staff members or provisions a new staff user. |
| `GET` | `/api/admin/users` | Admin | Searches and audits registered platform users. |
| `PUT` | `/api/admin/users/<id>/toggle-status` | Admin | Suspends, activates, or blacklists user accounts. |

### 🧭 Staff Services (`/api/staff`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/staff/treks` | Staff | Fetches treks assigned to the authenticated staff member. |
| `GET` | `/api/staff/treks/<id>/participants` | Staff | Lists enrolled participants for an assigned trek. |
| `PUT` | `/api/staff/treks/<id>/status` | Staff | Updates status (`Available`, `Closed`, `Completed`). |

### 🎒 User Services (`/api/user`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/user/treks` | User | Fetches available treks (backed by 60s Redis caching). |
| `POST` | `/api/user/book/<id>` | User | Reserves a slot on a selected trek. |
| `GET` | `/api/user/bookings` | User | Retrieves user's personal booking ledger. |
| `POST` | `/api/user/cancel/<id>`| User | Cancels an active booking and reclaims the slot. |
| `GET` / `PUT` | `/api/user/profile` | User | Reads or updates user profile and credentials. |

### ⚙️ Asynchronous Batch Jobs (`/api/jobs`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/jobs/export-bookings` | User | Triggers async Celery worker to compile booking history CSV. |
| `GET` | `/api/jobs/task-status/<task_id>` | User | Polls Celery task status (`PENDING`, `SUCCESS`, `FAILURE`). |
| `POST` | `/api/jobs/trigger-daily-reminders` | Admin | Manually triggers the daily trek departure reminder job. |
| `POST` | `/api/jobs/trigger-monthly-report` | Admin | Manually generates and emails the monthly HTML digest. |

---

## 🚀 Quickstart & Installation

Follow these steps to run the complete environment locally.

### Prerequisites
- **Python**: `3.8+` (Tested on Python 3.10 / 3.11 / 3.12)
- **Node.js**: `v22.x` or `>= v24.x`
- **NPM**: `v10+`
- **Redis Server**: Installed and running locally on port `6379`

---

### Backend Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/pushkarajiitm/Trekking-Management-Application-V2.git
   cd Trekking-Management-Application-V2/backend
   ```

2. **Initialize Python Virtual Environment**:
   ```bash
   # Create virtual environment
   python3 -m venv venv

   # Activate virtual environment
   # On macOS / Linux:
   source venv/bin/activate

   # On Windows (Command Prompt):
   venv\Scripts\activate.bat

   # On Windows (PowerShell):
   venv\Scripts\Activate.ps1
   ```

3. **Install Dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

---

### Frontend Setup

1. **Open a new terminal** and navigate to the frontend folder:
   ```bash
   cd Trekking-Management-Application-V2/frontend
   ```

2. **Install Node Packages**:
   ```bash
   npm install
   ```

---

### Running the Services

To run the complete system with background tasks and caching, launch the following 4 services in separate terminal windows:

#### 1️⃣ Terminal 1: Redis Server
```bash
# macOS (Homebrew)
brew services start redis
# or manually:
redis-server

# Verify Redis is healthy:
redis-cli ping
# Response should be: PONG
```

#### 2️⃣ Terminal 2: Celery Worker
```bash
cd backend
source venv/bin/activate
celery -A celery_app worker --loglevel=info
```

*(Windows users: if execution blocks, add `-P solo`: `celery -A celery_app worker --loglevel=info -P solo`)*

#### 3️⃣ Terminal 3: Celery Beat Scheduler
```bash
cd backend
source venv/bin/activate
celery -A celery_app beat --loglevel=info
```

#### 4️⃣ Terminal 4: Flask Backend API
```bash
cd backend
source venv/bin/activate
python app.py
```
> The database tables and default admin account will automatically initialize on first launch.  
> **API Server Running At**: `http://127.0.0.1:5001`

#### 5️⃣ Terminal 5: Vite Development Frontend
```bash
cd frontend
npm run dev
```
> **Application Running At**: `http://localhost:5173`

---

## 🔑 Default Credentials

The platform seeds a default superuser account upon first initialization:

| Attribute | Default Value | Notes |
|---|---|---|
| **Role** | `admin` | Full system governance |
| **Username** | `admin` | Case-sensitive |
| **Password** | `admin@123` | Can be updated post-login |
| **Email** | `admin@trek.com` | Receives monthly reports |

> *Staff accounts can be registered directly by the Admin via the Staff Management modal. Trekkers can self-register on `/register`.*

---

## 📸 Screenshots & Preview

<div align="center">
  <table width="100%">
    <tr>
      <td width="50%" align="center">
        <strong>📊 Admin Analytics & Chart.js Metrics</strong><br>
        <sub>Visualizing trek popularity and participant distributions</sub>
      </td>
      <td width="50%" align="center">
        <strong>🎒 Trekker Discovery & Booking Console</strong><br>
        <sub>Real-time catalog with dynamic filter and slot updates</sub>
      </td>
    </tr>
    <tr>
      <td width="50%" align="center">
        <strong>🧭 Staff Operations Console</strong><br>
        <sub>Participant roster and expedition status control</sub>
      </td>
      <td width="50%" align="center">
        <strong>⚙️ Celery Asynchronous Job Manager</strong><br>
        <sub>Live polling CSV generator & notification logs</sub>
      </td>
    </tr>
  </table>
</div>

---

## 🗺️ Roadmap

- [x] JWT-based role authentication (Admin, Staff, Trekker)
- [x] Redis caching layer with selective invalidation
- [x] Celery background jobs (CSV export, reminders, reports)
- [x] Interactive Chart.js dashboard integration
- [ ] Payment gateway integration (Stripe / Razorpay)
- [ ] Real-time push notifications using WebSockets
- [ ] GPS route mapping and elevation visualizer
- [ ] Docker & Docker Compose single-command orchestrator

---

## 🤝 Contributing

Contributions, feedback, and pull requests are warmly welcomed!

1. **Fork** the repository
2. **Create** your feature branch (`git checkout -b feature/AmazingFeature`)
3. **Commit** your changes (`git commit -m 'Add some AmazingFeature'`)
4. **Push** to the branch (`git push origin feature/AmazingFeature`)
5. **Open** a Pull Request

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.

---

## 👤 Author

**Pushkaraj Joshi**  
- **GitHub**: [@pushkarajiitm](https://github.com/pushkarajiitm)  
- **Project Repository**: [Trekking-Management-Application-V2](https://github.com/pushkarajiitm/Trekking-Management-Application-V2)

<p align="center">
  ⭐ <em>If you find this project helpful, please consider starring the repository!</em> ⭐
</p>
