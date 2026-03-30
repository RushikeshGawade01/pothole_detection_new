import { useState } from "react";
import { api } from "../api/client";

export default function UserPanel() {
  const [userId, setUserId] = useState(1);
  const [latitude, setLatitude] = useState(12.9716);
  const [longitude, setLongitude] = useState(77.5946);
  const [image, setImage] = useState(null);
  const [result, setResult] = useState(null);
  const [submissions, setSubmissions] = useState([]);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!image) return;

    const form = new FormData();
    form.append("image", image);
    form.append("latitude", latitude);
    form.append("longitude", longitude);
    form.append("user_id", userId);

    const response = await api.post("/upload", form, {
      headers: { "Content-Type": "multipart/form-data" }
    });
    setResult(response.data);
  };

  const loadSubmissions = async () => {
    const response = await api.get(`/users/${userId}/submissions`);
    setSubmissions(response.data);
  };

  return (
    <div className="panel">
      <h2>User Panel</h2>
      <form onSubmit={handleUpload} className="card form-grid">
        <label>
          User ID
          <input type="number" value={userId} onChange={(e) => setUserId(Number(e.target.value))} />
        </label>
        <label>
          Latitude
          <input type="number" step="0.000001" value={latitude} onChange={(e) => setLatitude(Number(e.target.value))} />
        </label>
        <label>
          Longitude
          <input type="number" step="0.000001" value={longitude} onChange={(e) => setLongitude(Number(e.target.value))} />
        </label>
        <label>
          Image
          <input type="file" accept="image/*" onChange={(e) => setImage(e.target.files?.[0] || null)} />
        </label>
        <button type="submit">Upload and Detect</button>
      </form>

      {result && (
        <div className="card">
          <h3>Detection Result</h3>
          <pre>{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}

      <div className="card">
        <h3>Your Submissions</h3>
        <button onClick={loadSubmissions}>Load Submissions</button>
        <pre>{JSON.stringify(submissions, null, 2)}</pre>
      </div>
    </div>
  );
}
