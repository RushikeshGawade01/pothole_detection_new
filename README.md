# AI-Based Pothole Detection & Smart Assignment System

This project detects potholes from uploaded road images and automatically assigns the best contractor based on distance and workload.

## Project Structure

- `backend/` FastAPI application + assignment engine + DB integration
- `frontend/` React app for User, Contractor, Admin panels
- `ml_model/` YOLOv8 training/evaluation scripts and model artifacts
- `dataset/` source images and XML annotations
- `sql/` schema creation SQL
- `docs/` setup, DB, testing, and learning guides
- `postman/` sample API collection

## Part 1: ML Model (YOLOv8)

### Step 1: Install ML dependencies

```bash
cd ml_model
pip install -r requirements.txt
```

### Step 2: Prepare dataset (VOC XML -> YOLO + train/val/test split)

```bash
python scripts/prepare_dataset.py
```

### Step 3: Train YOLOv8

```bash
python scripts/train.py
```

### Step 4: Evaluate and generate confusion matrix

```bash
python scripts/evaluate.py
```

Generated outputs:
- `ml_model/artifacts/best.pt`
- `ml_model/artifacts/training_logs.csv`
- `ml_model/artifacts/confusion_matrix.png`
- `ml_model/artifacts/evaluation_metrics.json`

## Part 2: Backend (FastAPI)

### Install and run backend

```bash
cd backend
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set your DB credentials.

Run API:

```bash
uvicorn app.main:app --reload --port 8000
```

Health check:
- `GET http://localhost:8000/health`

## Part 3: Assignment Engine

Implemented rule:

- If severity is `HIGH`: assign nearest contractor directly
- Else use score:

$score = (distance * 0.7) + (workload * 0.3)$

Distance uses Haversine formula.

## Part 4: Database

- Preferred DB: MySQL
- SQL file: `sql/schema.sql`
- Connection guide: `docs/DB_CONNECTION_GUIDE.md`

Connection string example:

`mysql+pymysql://username:password@localhost:3306/pothole_db`

## Part 5: Frontend (React)

### Install and run frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open:
- `http://localhost:5173`

Panels included:
- User panel: upload image + view submissions
- Contractor panel: view assigned potholes + update status
- Admin dashboard: stats + add contractors + override assignment

## Part 6: Testing with Postman

- Guide: `docs/API_TESTING.md`
- Collection: `postman/sample_requests.json`

## Part 7: Error Handling and Env Usage

- Backend validates missing records and invalid states with proper HTTP errors.
- DB and model configuration are controlled through environment variables in `backend/.env`.

## Part 8: Notes

- Train/evaluate steps require GPU for faster execution (CPU also works but slower).
- The current evaluation script computes image-level binary metrics and confusion matrix.

## License

For educational use.
