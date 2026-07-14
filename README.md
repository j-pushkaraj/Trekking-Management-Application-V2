# Trekking Management Application - V2

A simple student-style Trekking Management Application (TMA) built with a **Flask API (Backend)** and a **VueJS + Bootstrap UI (Frontend)**, using **SQLite** for the database, **Redis** for caching, and **Celery** for asynchronous background tasks.

---

## Key Features

### 👤 Role-Based Functionalities
- **Admin**: Pre-seeded user (`admin`/`admin@123`). Can manage trek routes, register and assign staff, search accounts, deactivate/blacklist users or staff, trigger background jobs, and view stats and historical booking data. Includes dynamic **ChartJS analytics** for popular treks and user participation.
- **Trek Staff**: Registered by the Admin. Can log in to view assigned treks, manage slots, open/close status, view participant lists, and mark treks as completed.
- **User (Trekker)**: Can self-register and log in. Can search/filter open treks (by location, difficulty, duration), book treks, view booking logs, cancel bookings, edit their profile, and export booking history to CSV.

### ⚡ Performance & Caching
- Frequently accessed treks are cached in **Redis** with a 60-second expiration. The cache is automatically cleared on new trek creation, updates, and booking slots modifications.

### ⚙️ Asynchronous Batch Jobs (Celery)
- **CSV Export**: Asynchronously writes the user's booking history log to a downloadable CSV file. The frontend uses a polling UI to check status and alert when the file is ready.
- **Daily Reminders**: Scans upcoming treks starting in the next 3 days and logs simulated notification reminders for registered users.
- **Monthly Activity Report**: Generates an HTML report containing monthly stats and popular treks.

---

## Directory Structure

```text
Trekking-Management-Application-V2/
├── backend/
│   ├── app.py               # Main Flask entrypoint & DB seeder
│   ├── celery_app.py        # Celery initialization
│   ├── tasks.py             # Celery task implementations
│   ├── models/
│   │   └── models.py        # SQLAlchemy models (User, Trek, Booking)
│   ├── routes/
│   │   ├── auth.py          # Authentication (JWT token-based)
│   │   ├── admin.py         # Admin controls & ChartJS data endpoints
│   │   ├── staff.py         # Staff controls
│   │   ├── user.py          # Trekker console & Redis caching
│   │   └── jobs.py          # Celery task trigger endpoints
│   └── venv/                # Python virtual environment
└── frontend/
    ├── src/
    │   ├── routers/
    │   │   └── index.js     # Vue Router routes & route guards
    │   ├── components/
    │   │   ├── HomeView.vue # Minimal landing page
    │   │   ├── LoginView.vue# User login
    │   │   ├── RegisterView.vue # Trekker signup
    │   │   ├── AdminView.vue# Admin control panel (with ChartJS)
    │   │   ├── StaffView.vue# Staff control panel
    │   │   └── UserView.vue # Trekker dashboard & CSV exporter
    │   └── main.js          # App mounting & Bootstrap CSS import
    └── package.json         # Vue & Bootstrap dependencies
```

---

## Setup and Run Instructions

Follow these steps to set up and run the Trekking Management Application locally.

### 📋 Prerequisites

Ensure you have the following installed on your system:
- **Python** (version 3.8 or higher)
- **Node.js** (LTS version, e.g., v22.x or >= v24.x)
- **NPM** (comes with Node.js)
- **Redis Server** (running locally on the default port `6379`)

---

### 🛠️ Step 1: Initial Repository Setup

#### 🐍 Backend Setup (Virtual Environment & Dependencies)

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```

2. Create a Python virtual environment named `venv`:
   ```bash
   python3 -m venv venv
   ```

3. Activate the virtual environment:
   * **macOS / Linux**:
     ```bash
     source venv/bin/activate
     ```
   * **Windows (Command Prompt)**:
     ```cmd
     venv\Scripts\activate.bat
     ```
   * **Windows (PowerShell)**:
     ```powershell
     venv\Scripts\Activate.ps1
     ```

4. Upgrade `pip` and install all required Python packages:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. (Optional) Alternatively, if you are at the project root directory, you can run:
   ```bash
   pip install -r requirements.txt
   ```

#### 📦 Frontend Setup (Node Modules)

1. In a new terminal tab/window, navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```

2. Install the necessary node packages:
   ```bash
   npm install
   ```

---

### ⚡ Running the Application

To run the application, you need to start four separate services. Open a terminal window/tab for each of the following:

#### 1. Start Redis Server
Redis is required for caching and acts as the message broker for Celery.
* **Start Redis**:
  ```bash
  # On macOS (using Homebrew)
  brew services start redis
  
  # Or start manually:
  redis-server
  ```
* **Verify Redis is Running**:
  ```bash
  redis-cli ping
  # Output should be: PONG
  ```

#### 2. Start Celery Worker & Beat Scheduler
Open two separate terminal tabs to run the Celery worker and the Celery Beat scheduler for automated daily/monthly jobs.

* **Start Celery Worker** (to execute the background tasks):
  ```bash
  cd backend
  source venv/bin/activate  # Or your platform-specific activation command
  celery -A celery_app worker --loglevel=info
  ```

* **Start Celery Beat Scheduler** (to automatically trigger scheduled daily/monthly tasks):
  ```bash
  cd backend
  source venv/bin/activate  # Or your platform-specific activation command
  celery -A celery_app beat --loglevel=info
  ```

#### 3. Run Flask Backend
Start the Flask development server. This will automatically set up the SQLite database and seed the default admin account if not already present:
```bash
cd backend
source venv/bin/activate  # Or your platform-specific activation command
python app.py
```
* **Backend API URL**: `http://127.0.0.1:5001`
* **Default Admin Credentials**:
  * **Username**: `admin`
  * **Password**: `admin@123`

#### 4. Run Vue Frontend
Start the Vite development server to run the Vue user interface:
```bash
cd frontend
npm run dev
```
* **Frontend Web URL**: Open the URL printed by Vite in your terminal (typically `http://localhost:5173`).

