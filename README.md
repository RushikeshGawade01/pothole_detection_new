# AI-Based Pothole Detection & Smart Assignment System

This project detects potholes from uploaded road images, estimates severity, and assigns the best contractor based on distance and workload.

## Project Structure

- `backend/` FastAPI API, detection flow, assignment engine, DB integration
- `frontend/` React + Vite UI for User, Contractor, and Admin panels
- `ml_model/` YOLOv8 dataset prep, training, evaluation, and artifacts
- `dataset/` raw images and VOC XML annotations
- `sql/` database schema
- `docs/` extra guides for DB setup, testing, and explanations
- `postman/` sample API collection

## Prerequisites

- Python `3.12` recommended
- Node.js `18+`
- npm
- Optional: NVIDIA GPU + CUDA for faster training
- Optional: MySQL if you want to use MySQL instead of local SQLite

## Quick Start On A Fresh Laptop

Use this path if the repo already contains `ml_model/artifacts/best.pt` and you want to run the app without retraining.

### 1. Clone or pull the repo

```powershell
git clone <repo-url>
cd pothole_detection_new
```

Or, if you already cloned it:

```powershell
git pull
```

### 2. Run the backend in a virtual environment

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

If PowerShell activation is blocked, you can still use the venv directly:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Backend health check:

- `http://localhost:8000/health`

### 3. Run the frontend

Open a second terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Frontend URL:

- `http://localhost:5173`

### 4. Use the app

- User panel: upload image and view detection verdict/submission history
- Contractor panel: see assigned potholes and update status
- Admin panel: see stats, add contractors, and override assignments

## Backend Configuration

The backend reads values from `backend/.env`.

Default `backend/.env.example`:

- `DATABASE_URL=sqlite:///./pothole.db`
- `MODEL_PATH=../ml_model/artifacts/best.pt`
- `UPLOAD_DIR=storage/uploads`
- `OUTPUT_DIR=storage/outputs`
- `DEFAULT_CONFIDENCE_THRESHOLD=0.30`
- `CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174`

Notes:

- SQLite is the default so the API can boot without MySQL.
- If you want MySQL, update `DATABASE_URL` and make sure MySQL is running before starting the backend.
- The backend expects the trained model at `ml_model/artifacts/best.pt`.

## Frontend Configuration

The frontend reads values from `frontend/.env`.

Default `frontend/.env.example`:

- `VITE_API_BASE_URL=http://localhost:8000`

## ML Workflow

Run this if you want to regenerate the YOLO dataset, retrain the model, or evaluate it.

### 1. Create an ML virtual environment

```powershell
cd ml_model
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Prepare the YOLO dataset

This converts VOC XML annotations into YOLO labels and creates train/val/test splits under `ml_model/data/`.

```powershell
python scripts/prepare_dataset.py
```

### 3. Train the model

```powershell
python scripts/train.py
```

Training writes to:

- `ml_model/runs/`
- `ml_model/artifacts/best.pt`
- `ml_model/artifacts/training_logs.csv`

### 4. Evaluate the model

```powershell
python scripts/evaluate.py
```

Evaluation writes to:

- `ml_model/artifacts/confusion_matrix.png`
- `ml_model/artifacts/evaluation_metrics.json`

## Assignment Logic

Implemented rule:

- If severity is `HIGH`, assign the nearest active contractor directly
- Otherwise use this score:

`score = (distance * 0.7) + (workload * 0.3)`

Distance is calculated with the Haversine formula.

## Database

### SQLite

- Default local-development option
- No extra service required
- Backend creates tables automatically on startup

### MySQL

- Preferred if you want to use the SQL schema and a dedicated DB server
- Schema file: `sql/schema.sql`
- Guide: `docs/DB_CONNECTION_GUIDE.md`

Example MySQL connection string:

`mysql+pymysql://username:password@localhost:3306/pothole_db`

## Testing

- API testing guide: `docs/API_TESTING.md`
- Postman collection: `postman/sample_requests.json`

## Extra Documentation

- `docs/DB_CONNECTION_GUIDE.md`
- `docs/API_TESTING.md`
- `docs/FILE_EXPLANATIONS.md`
- `docs/ML_RESULTS_EXPLANATION.md`

## Notes For Sharing With A Teammate

- Commit `ml_model/artifacts/best.pt` if you want others to run detection without retraining
- Commit `frontend/package-lock.json` so frontend installs stay consistent across laptops
- Do not commit local venvs, logs, SQLite DB files, upload/output files, or training cache files
- A fresh laptop still needs dependency installation even after `git pull`

## License

For educational use.
