# MediNexus AI 💊
### AI-Powered Medicine Supply Intelligence & Inventory Optimization Platform

MediNexus AI is an intelligent medicine supply management platform designed to help healthcare facilities prevent medicine stockouts, reduce overstocking, minimize expiry-related wastage, and make smarter procurement and redistribution decisions.

By combining inventory management, demand forecasting, expiry monitoring, procurement intelligence, and facility-level coordination, MediNexus AI transforms traditional medicine inventory management into a data-driven decision-making system.

---

## 🚨 Problem Statement

Healthcare facilities often face two critical inventory problems:

- **Medicine stockouts:** Essential medicines become unavailable when demand exceeds available stock.
- **Medicine wastage:** Medicines expire because of overstocking, poor demand estimation, or inefficient distribution.

Traditional inventory systems primarily record stock quantities but often lack predictive intelligence and actionable recommendations.

MediNexus AI addresses this gap by providing a unified platform for inventory visibility, predictive insights, and intelligent supply decisions.

## 💡 Our Solution

MediNexus AI helps healthcare networks make informed supply decisions through:

- Real-time medicine inventory visibility.
- Batch-level expiry tracking.
- Stock availability and reservation awareness.
- Demand and stockout forecasting.
- Intelligent procurement recommendations.
- Inter-facility redistribution support.
- Inventory simulation and decision support.
- Role-based access and auditability.

## ✨ Key Features

### 1. Inventory Management
- Manage medicine inventory across healthcare facilities.
- Track medicine batches, quantities, expiry dates, and storage locations.
- Record stock receipts and adjustments.
- Monitor available, reserved, and transferable stock.
- Maintain inventory transaction history.

### 2. Expiry Intelligence
- Monitor batch-level expiry information.
- Identify medicines approaching expiry.
- Highlight potentially wasted inventory.
- Support better stock rotation and redistribution decisions.

### 3. AI-Powered Forecasting
- Analyze medicine consumption patterns.
- Estimate future medicine demand.
- Identify potential stockout risks.
- Generate actionable inventory insights.

### 4. Intelligent Procurement
- Calculate inventory position using available, reserved, and incoming stock.
- Estimate reorder requirements.
- Consider demand, lead time, review period, and safety stock.
- Generate procurement recommendations.

### 5. Inter-Facility Redistribution
- Support inventory transfer workflows between facilities.
- Identify transferable medicine quantities.
- Help reduce unnecessary procurement when another facility has usable surplus stock.

### 6. Simulation & Decision Support
- Explore hypothetical inventory scenarios.
- Evaluate the impact of demand and supply changes.
- Support data-driven operational decisions.

### 7. Role-Based Access Control
The platform supports distinct operational roles:

| Role               | Responsibility                  |
|--------------------|---------------------------------|
| Network Admin | Network-wide oversight and management |
| Facility Manager | Facility operations and inventory oversight |
| Inventory Officer | Inventory and stock operations |
| Procurement Officer | Procurement-related operations |

### 8. Security & Auditability
- Supabase authentication and database integration.
- Role-based authorization.
- Facility-level access restrictions.
- Inventory transaction records.
- Auditable stock adjustments.
- Backend-controlled demo access.

---

## 🏗️ System Architecture

MediNexus AI follows a full-stack architecture:

```text
             ┌────────────────────────┐
             │      React Frontend    │
             │    TypeScript + Vite   │
             └───────────┬────────────┘
                         │ REST API
                         ▼
             ┌────────────────────────┐
             │      FastAPI Backend   │
             │     Python Services    │
             ├────────────────────────┤
             │ Authentication         │
             │ Authorization          │
             │ Inventory Services     │
             │ Forecasting & Analytics│
             │ Procurement Engine     │
             │ Simulation             │
             └───────────┬────────────┘
                         │
                         ▼
             ┌────────────────────────┐
             │       Supabase         │
             │ PostgreSQL + Auth      │
             │ Database & Storage     │
             └────────────────────────┘
```

## 🛠️ Technology Stack

| Layer      | Technologies |
|----------|----------------------|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Authentication | Supabase Auth |
| Backend Integration | Supabase Python Client |
| Data Processing | Python |
| API Testing | Pytest, FastAPI TestClient |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Version Control | Git, GitHub |

---

## 🧠 Intelligence & Decision Logic

MediNexus AI combines inventory calculations and demand-based decision logic to generate useful operational insights.


## 🔐 Data Integrity & Security

Inventory operations are designed around consistency and traceability.

Important backend safeguards include:

- Input validation for inventory quantities.
- Expiry validation for stock receipts.
- Facility access validation.
- Database-level constraints.
- Atomic database operations for inventory receipts and stock adjustments.
- Transaction and audit record creation.
- Protection against invalid stock adjustments and negative inventory.

Sensitive credentials are stored in environment variables and must never be committed to the repository.

---

## 🚀 Live Deployment

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend API | Render |
| Database & Authentication | Supabase |

**Live Application:**  
https://medi-nexus-hfx3rcxkf-mdfaizanansari1187-1533s-projects.vercel.app/

**GitHub Repository:**  
https://github.com/mdfaizan1187/medi-nexus-ai

---

## 💻 Local Setup

### Prerequisites

- Python 3.11+
- Node.js and npm
- Git
- Supabase project

### 1. Clone the repository

```bash
git clone https://github.com/mdfaizan1187/medi-nexus-ai.git
cd medi-nexus-ai
```

### 2. Configure the Backend

```bash
cd backend
python -m venv venv
```

Activate the environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using the required backend environment variables.

Example configuration:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

DEMO_MODE_ENABLED=True
DEMO_TOKEN_SECRET=your_private_demo_secret
DEMO_TOKEN_TTL_SECONDS=7200
```

Use the actual environment variable names expected by your backend configuration. Never expose service-role credentials or demo token secrets in frontend variables or GitHub.

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Configure the Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at the local URL displayed by Vite, usually:

```text
http://localhost:5173
```

---

## 🧪 Testing

The backend uses Pytest for automated testing.

Run the backend test suite:

```bash
cd backend
python -m pytest -v
```

The test suite covers important application logic and API behavior, including inventory operations and procurement functionality.

---

## 📂 Project Structure

```text
MediNexus-AI/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── engines/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── supabase/
│   └── migrations/
│
├── README.md
└── .gitignore
```

*The structure above represents the major project areas; individual filenames may vary.*

---

## 🌍 Impact

MediNexus AI aims to improve medicine supply operations by:

- Reducing preventable medicine stockouts.
- Minimizing expiry-related inventory wastage.
- Improving medicine availability across facilities.
- Supporting more efficient procurement decisions.
- Encouraging collaboration between healthcare facilities.
- Enabling data-driven inventory management.

The broader vision is a connected healthcare supply network where essential medicines reach the facilities that need them, when they need them.

---

## 🔮 Future Scope

Potential future enhancements include:

- Advanced time-series forecasting models.
- Multi-facility demand prediction.
- Automated surplus and shortage matching.
- Optimized redistribution route planning.
- Supplier performance analytics.
- Explainable AI recommendations.
- Integration with healthcare supply-chain systems.

---

## 👨‍💻 Project

**MediNexus AI**  
AI-Powered Medicine Supply Intelligence Platform

Developed for **PromptWar-X Technical Community Hackathon**.

**Repository:** https://github.com/mdfaizan1187/medi-nexus-ai

---

## 📜 License

Add an appropriate open-source license before distributing this project under an open-source license. Until then, all rights are reserved by the project owner.
