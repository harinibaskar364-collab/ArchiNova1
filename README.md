# ArchiNova (ANXSHOP) — Where Materials Meet Intelligence

> **AI-Assisted Construction Material Marketplace & Decision-Support Platform**  
> Engineered for residential developers, structural engineers, contractors, and building owners.

---

## 🌟 Key Architecture & Modules

### 1. 🏗️ Verified Construction Material Catalog
- **Categories:** Cement, TMT Steel, Aggregates & Sand, Bricks & AAC Blocks, Waterproofing, Paints & Coatings, Tiles & Stone, Plumbing, Electrical, and Structural Admixtures.
- **Dimensional Filtering:** Category, verified brand, budget tier (Budget, Mid-Range, Premium), dispatch speed (Standard, Express, Urgent), stock availability, and **EcoSmart low-carbon footprints**.
- **Side-by-Side Comparison:** Multi-parameter comparison matrix (up to 3 products) with neutral observations and compliance verification without declaring single absolute winners.

### 2. 🧠 AI Material Advisor & What-If Studio
- Evaluates project parameters:
  - **Building Typology:** Residential House, Villa, Commercial Low/Mid-Rise, High-Rise Apartment, Industrial Warehouse.
  - **Site Environmental Context:** Black cotton soil, coastal salinity, seismic zones, heavy rainfall vs arid climates.
  - **Construction Stage:** Foundation/Substructure, RCC Superstructure, Masonry, Waterproofing.
- **What-If Scenario Simulators:**
  - *Reduce Budget (15–25%):* Evaluates value-tier IS-certified alternatives and trade-offs.
  - *Expedite Delivery:* Finds depot-ready stock with dedicated rapid freight.
  - *Premium Durability:* High-ductility Fe550D rebar & corrosion inhibitors.
- **Interactive AI Chat Assistant:** Ask questions in natural language, explore trade-offs, and receive recommended product references and safety disclaimers.

### 3. 📐 Precision Estimators
- **Material Quantity Estimator:** Calculates thumb-rule material volume ranges (e.g. Cement bags, TMT steel metric tons, sand CFT) with recommended **3–5% site wastage buffers**.
- **Project Budget Cost Planner:** Itemized financial expenditure breakdown (Foundation, Superstructure, Masonry, Finishing, Freight) with progress tracking.

### 4. 🛡️ Building Care & Maintenance Diagnostics
- **AI Symptom Diagnoser:** Symptom classification for active roof seepage, diagonal wall/beam cracks, hairline plaster settlement, concrete cover spalling, and efflorescence salt leaching.
- **What to Check Checklist:** Step-by-step on-site inspection protocol.
- **Property Maintenance Audit Log:** Auditable record of structural repairs, waterproofing reapplications, contractor notes, and costs.

### 5. 📦 Project Workspace & Consignment Logistics
- Multi-project workspace with real-time Bill of Materials (BOM) management.
- Live budget consumption gauge against target estimates.
- **Real-Time Consignment Tracking:** Step-by-step progress tracking (Order Confirmed → Quality Inspection & Allocation → Dispatched Heavy Vehicle → In-Transit GPS → Site Unloaded with Weight Slips).

---

## 💻 How to Run Locally on Any Computer

### Prerequisites
- **Python 3.10+** (Python 3.11 recommended)
- **Node.js 18+** & **npm**

### Step-by-Step Local Setup

#### 1. Extract the Project
Extract the ZIP archive to any directory on your computer:
```bash
cd ArchiNova-Project
```

#### 2. Backend Setup
Create and activate a virtual environment, then install Python dependencies:
```bash
# On Windows (Command Prompt / PowerShell):
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt

# On macOS / Linux:
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

*(Optional) Seed default catalog data if starting with a brand new database:*
```bash
python -m backend.seed
```

#### 3. Frontend Setup
Install frontend npm packages:
```bash
cd frontend
npm install
cd ..
```

#### 4. Run the Application
You can run the application in two ways:

##### Option A: Development Mode (Hot Reloading)
- **Terminal 1 (Backend):**
  ```bash
  uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
  ```
- **Terminal 2 (Frontend):**
  ```bash
  cd frontend
  npm run dev
  ```
  Open **http://localhost:5173** in your browser.

##### Option B: Unified Production Server (Single Port)
Build the frontend, then start FastAPI (which automatically serves both the API and the React frontend):
```bash
cd frontend
npm run build
cd ..
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
Open **http://localhost:8000** in your browser. All pages, estimators, AI Assistant, and backend APIs will be active on that single address.

---

## 🐳 Running with Docker

You can run the entire application using Docker and Docker Compose without installing Node.js or Python locally:

```bash
# Build and run container
docker-compose up --build
```
Access the application at **http://localhost:8000**. Database data is saved persistently in the `archinova_data` Docker volume.

---

## ☁️ Production Deployment Guide

### Deploying to Render.com (Recommended Free/Low-Cost)
1. Push this repository to **GitHub** or **GitLab**.
2. Log in to [Render.com](https://render.com) and click **New +** → **Blueprint** (or **Web Service**).
3. Connect your repository.
4. Render will read `render.yaml` automatically:
   - **Runtime:** Python
   - **Build Command:** `cd frontend && npm install && npm run build && cd .. && pip install -r backend/requirements.txt`
   - **Start Command:** `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
   - **Disk:** 1 GB persistent disk mounted at `/app/backend/data` (preserves your SQLite database across restarts).
5. Click **Deploy**. Within 2–3 minutes, you will receive a public HTTPS URL (e.g. `https://archinova.onrender.com`).

### Deploying to Railway.app
1. Install Railway CLI or log in at [Railway.app](https://railway.app).
2. Create a new project and select **Deploy from GitHub repo**.
3. Railway automatically detects the included `Dockerfile` and deploys both frontend and backend.
4. In **Settings** → **Networking**, generate a public domain (e.g. `https://archinova.up.railway.app`).

### Database Options
- **SQLite (Default):** Ready out-of-the-box. Persistent on disk.
- **PostgreSQL:** Fully supported. Simply set the `DATABASE_URL` environment variable:
  ```env
  DATABASE_URL=postgresql://user:password@hostname:5432/archinova_db
  ```

---

## 🔒 Environment Variables Reference

See `.env.example` for all configurable variables:
| Variable | Description | Default |
|---|---|---|
| `PORT` | HTTP port for backend server | `8000` |
| `DATABASE_URL` | SQLite or PostgreSQL connection string | `sqlite:///./backend/data/anxshop.db` |
| `ALLOWED_ORIGINS` | Permitted CORS origins (comma-separated or `*`) | `*` |
| `VITE_API_URL` | Optional external API URL if frontend is hosted separately | *(empty / relative `/api`)* |

---

## 📄 License & Credits
ArchiNova (ANXSHOP) — AI-Assisted Construction Material Marketplace & Decision-Support Platform.
