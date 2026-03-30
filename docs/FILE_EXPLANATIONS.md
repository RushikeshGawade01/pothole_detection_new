# File-by-File Explanation (Student Friendly)

This document explains every file created in this project.
For each file: what it does, why needed, and how it works.

## Root

### `README.md`
- What: Main setup and usage guide.
- Why: Gives one place to understand and run the full project.
- How: Lists project structure, commands for ML/backend/frontend, and testing flow.

## Backend

### `backend/requirements.txt`
- What: Python package list for backend.
- Why: Ensures FastAPI, DB, and model inference dependencies are installed.
- How: `pip install -r requirements.txt` installs exact versions.

### `backend/.env.example`
- What: Template environment variables file.
- Why: Keeps secrets/config out of code.
- How: You copy it to `.env` and fill real values.

### `backend/app/__init__.py`
- What: Marks app folder as Python package.
- Why: Allows imports like `from app.api.routes import router`.
- How: Empty file used by Python import system.

### `backend/app/api/__init__.py`
- What: Marks API folder as package.
- Why: Cleaner module imports.
- How: Empty package marker.

### `backend/app/core/__init__.py`
- What: Package marker for core config module.
- Why: Keeps project modular.
- How: Empty package marker.

### `backend/app/db/__init__.py`
- What: Package marker for DB folder.
- Why: Supports importing session setup.
- How: Empty package marker.

### `backend/app/models/__init__.py`
- What: Package marker for SQLAlchemy models.
- Why: Organizes data-layer code.
- How: Empty package marker.

### `backend/app/schemas/__init__.py`
- What: Package marker for request/response schemas.
- Why: Keeps API contracts structured.
- How: Empty package marker.

### `backend/app/services/__init__.py`
- What: Package marker for business logic services.
- Why: Separates logic from API routes.
- How: Empty package marker.

### `backend/app/core/config.py`
- What: Reads environment variables using Pydantic settings.
- Why: Centralized config for DB URL, model path, thresholds, folders.
- How: `Settings` class maps `.env` keys into Python attributes.

### `backend/app/db/session.py`
- What: SQLAlchemy engine, session factory, and `Base` model class.
- Why: All DB operations need reusable connection/session code.
- How: Creates engine from `DATABASE_URL`, provides `get_db()` dependency for FastAPI.

### `backend/app/models/entities.py`
- What: Defines DB tables (`users`, `contractors`, `potholes`).
- Why: Represents project data structure and relationships in Python.
- How: SQLAlchemy ORM classes map class fields to SQL columns and foreign keys.

### `backend/app/schemas/common.py`
- What: Pydantic models for API input/output.
- Why: Validates incoming JSON and formats outgoing responses.
- How: Classes like `ContractorCreate` and `PotholeResponse` enforce field types.

### `backend/app/services/assignment_service.py`
- What: Assignment engine logic.
- Why: Implements smart contractor assignment requirement.
- How:
  - Calculates distance using Haversine formula.
  - Calculates workload from open assigned potholes.
  - Uses score: `(distance * 0.7) + (workload * 0.3)`.
  - If severity is HIGH, score becomes only distance (nearest contractor).

### `backend/app/services/inference_service.py`
- What: Runs YOLO model on uploaded image.
- Why: Needed for pothole detection during upload API.
- How:
  - Loads model once (global cache).
  - Predicts bounding boxes.
  - If no box: no pothole.
  - If box exists: computes confidence and area ratio.
  - Saves rendered detection image in output folder.

### `backend/app/api/routes.py`
- What: All REST API endpoints.
- Why: This is the main backend interface for frontend/Postman.
- How:
  - `/upload` accepts image + location + user, runs detection, calculates severity, assigns contractor.
  - Admin routes add/update contractors, list potholes, override assignment.
  - Contractor routes view tasks and update status.
  - User route fetches user submissions.

### `backend/app/main.py`
- What: FastAPI app entry point.
- Why: Starts backend server and binds all routes.
- How:
  - Creates app object.
  - Creates DB tables at startup.
  - Adds health endpoint.
  - Includes API router.

## Frontend

### `frontend/package.json`
- What: Frontend dependencies and scripts.
- Why: Required by npm to run/build React app.
- How: Defines `dev`, `build`, `preview` commands and package versions.

### `frontend/vite.config.js`
- What: Vite configuration.
- Why: Enables React plugin and sets dev server behavior.
- How: Exports config with React plugin and port 5173.

### `frontend/index.html`
- What: HTML shell for React app.
- Why: Browser entry point where React mounts.
- How: Contains `#root` div and includes font links and main script.

### `frontend/.env.example`
- What: Frontend env template.
- Why: Lets you configure backend base URL without changing code.
- How: `VITE_API_BASE_URL` is read by Axios client.

### `frontend/src/main.jsx`
- What: React bootstrap file.
- Why: Renders app into the DOM.
- How: Uses `ReactDOM.createRoot(...).render(<App />)`.

### `frontend/src/api/client.js`
- What: Shared Axios HTTP client.
- Why: Prevents repeating base URL and timeout settings.
- How: Reads API URL from env and creates configured Axios instance.

### `frontend/src/components/StatCard.jsx`
- What: Reusable dashboard stat card component.
- Why: Cleaner and consistent UI for admin KPIs.
- How: Accepts `label` and `value` props.

### `frontend/src/pages/UserPanel.jsx`
- What: User-facing page.
- Why: Handles upload and submission history requirements.
- How:
  - Builds multipart form for `/upload`.
  - Sends request with image + geo fields.
  - Displays response and user submission list.

### `frontend/src/pages/ContractorPanel.jsx`
- What: Contractor-facing page.
- Why: Lets contractors view assigned potholes and update status.
- How:
  - Fetches tasks from `/contractor/{id}/potholes`.
  - Sends status updates to `/contractor/potholes/{id}/status`.

### `frontend/src/pages/AdminDashboard.jsx`
- What: Admin page.
- Why: Covers contractor management, assignment override, and summary stats.
- How:
  - Loads all pothole records.
  - Computes total/in-progress/completed counts.
  - Supports add contractor and override API calls.

### `frontend/src/App.jsx`
- What: Top-level frontend component.
- Why: Controls role-based panel switching.
- How: Keeps selected role in state and renders corresponding page.

### `frontend/src/styles.css`
- What: Full app styling.
- Why: Makes UI modern and responsive on desktop/mobile.
- How: Uses CSS variables, gradients, cards, responsive layout, and simple load animation.

## ML Model

### `ml_model/requirements.txt`
- What: Python dependencies for training/evaluation.
- Why: Required for YOLOv8, plotting, and metrics.
- How: Installed via pip.

### `ml_model/scripts/prepare_dataset.py`
- What: Converts XML annotations to YOLO labels and splits dataset.
- Why: YOLO needs label txt files and train/val/test folders.
- How:
  - Reads XML files.
  - Converts bounding box to normalized YOLO format.
  - Splits into train/val/test (70/20/10).
  - Writes `ml_model/data/pothole.yaml`.

### `ml_model/scripts/train.py`
- What: Trains YOLOv8 model.
- Why: Produces pothole detector weights from your dataset.
- How:
  - Loads `yolov8n.pt` base model.
  - Trains using prepared dataset YAML.
  - Copies best model to `ml_model/artifacts/best.pt`.
  - Copies logs to `ml_model/artifacts/training_logs.csv`.

### `ml_model/scripts/evaluate.py`
- What: Evaluates trained model and creates confusion matrix.
- Why: Required to report model quality.
- How:
  - Runs model on test images.
  - Converts output to image-level binary predictions.
  - Computes confusion matrix, accuracy, precision, recall, F1.
  - Saves matrix image and metrics JSON.

### `ml_model/scripts/predict_single.py`
- What: Quick single-image inference script.
- Why: Easy way to verify model after training.
- How: Loads best model, predicts one image, prints confidence.

## SQL

### `sql/schema.sql`
- What: SQL schema creation script.
- Why: Creates required database/tables and relationships.
- How:
  - Creates `users`, `contractors`, `potholes`.
  - Adds foreign keys: pothole -> user and pothole -> contractor.
  - Inserts sample users.

## Docs

### `docs/DB_CONNECTION_GUIDE.md`
- What: Beginner-friendly DB connection explanation.
- Why: You explicitly requested clear connection-string guidance.
- How: Explains format, where to find credentials, and where to paste in `.env`.

### `docs/API_TESTING.md`
- What: API testing instructions.
- Why: Helps test quickly using Postman.
- How: Lists each endpoint, method, payload, and expected response shape.

### `docs/ML_RESULTS_EXPLANATION.md`
- What: Simple explanation of confusion matrix and metrics.
- Why: Helps understand what model outputs mean.
- How: Defines TP/TN/FP/FN and metric formulas in plain language.

### `docs/FILE_EXPLANATIONS.md`
- What: This file.
- Why: Satisfies “explain every created file” requirement.
- How: Provides purpose and internal working details file-by-file.

## Postman

### `postman/sample_requests.json`
- What: Importable Postman collection.
- Why: Speeds up API testing without manual request setup.
- How: Includes ready-made sample requests for key endpoints.
