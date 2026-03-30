# Database Connection String Guide

## 1) What is a DB connection string?
A DB connection string is one line that tells your backend how to connect to your database server.
It includes:
- database type
- username
- password
- host
- port
- database name

Example for this project:

mysql+pymysql://username:password@localhost:3306/pothole_db

## 2) Where to get these values?

### MySQL Workbench
- Host is usually `localhost`
- Port is usually `3306`
- Username is often `root`
- Password is the password you set during MySQL installation
- Database name is what you created (`pothole_db`)

### XAMPP (MySQL/MariaDB)
- Open XAMPP and start MySQL
- Default host: `localhost`
- Default port: `3306`
- Username: `root`
- Password: often empty by default (set one for safety)

### PostgreSQL (if you prefer Postgres)
- Format would be `postgresql://username:password@localhost:5432/db_name`
- For this codebase you would also switch SQLAlchemy driver package and URL prefix

## 3) Where to paste it in code?
1. Go to backend folder
2. Copy `.env.example` and create a new file named `.env`
3. Put your final value in `DATABASE_URL`

Example `.env`:

DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/pothole_db
MODEL_PATH=../ml_model/artifacts/best.pt
UPLOAD_DIR=storage/uploads
OUTPUT_DIR=storage/outputs
DEFAULT_CONFIDENCE_THRESHOLD=0.30

## 4) Quick test
After setting `.env`, run backend and open:
- `http://localhost:8000/health`
If you get `{ "status": "ok" }`, backend is running.
