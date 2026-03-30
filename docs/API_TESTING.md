# API Testing Guide (Postman)

## Base URL
http://localhost:8000

## 1) Upload API
- Method: POST
- URL: `/upload`
- Body: form-data
- Fields:
  - `image` (file)
  - `latitude` (text/float)
  - `longitude` (text/float)
  - `user_id` (text/int)

Expected response:

```json
{
  "status": "POTHOLE",
  "severity": "MEDIUM",
  "assigned_contractor": 2
}
```

or

```json
{
  "status": "NO_POTHOLE",
  "severity": "NONE",
  "assigned_contractor": null
}
```

## 2) Admin APIs

### Add contractor
- POST `/admin/contractors`
- JSON body:
```json
{
  "name": "RoadFix Team A",
  "phone": "9876543210",
  "latitude": 12.96,
  "longitude": 77.60,
  "active": true
}
```

### Update contractor
- PUT `/admin/contractors/{contractor_id}`

### Get all potholes
- GET `/admin/potholes`

### Override assignment
- PUT `/admin/potholes/{pothole_id}/override-assignment`
- JSON body:
```json
{
  "contractor_id": 1
}
```

## 3) Contractor APIs

### View assigned potholes
- GET `/contractor/{contractor_id}/potholes`

### Update status
- PUT `/contractor/potholes/{pothole_id}/status`
- JSON body:
```json
{
  "contractor_id": 1,
  "status": "COMPLETED"
}
```

## 4) User API

### View submissions
- GET `/users/{user_id}/submissions`

## Import Postman Collection
Import file: `postman/sample_requests.json`
