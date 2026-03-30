import { useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import StatCard from "../components/StatCard";

const EMPTY_CONTRACTOR = {
  name: "",
  phone: "",
  latitude: 0,
  longitude: 0,
  active: true
};

export default function AdminDashboard() {
  const [potholes, setPotholes] = useState([]);
  const [contractor, setContractor] = useState(EMPTY_CONTRACTOR);
  const [overridePotholeId, setOverridePotholeId] = useState(0);
  const [overrideContractorId, setOverrideContractorId] = useState(0);

  const loadPotholes = async () => {
    const response = await api.get("/admin/potholes");
    setPotholes(response.data);
  };

  useEffect(() => {
    loadPotholes();
  }, []);

  const stats = useMemo(() => {
    const total = potholes.length;
    const inProgress = potholes.filter((p) => p.status === "IN_PROGRESS").length;
    const completed = potholes.filter((p) => p.status === "COMPLETED").length;
    return { total, inProgress, completed };
  }, [potholes]);

  const addContractor = async () => {
    await api.post("/admin/contractors", contractor);
    setContractor(EMPTY_CONTRACTOR);
  };

  const overrideAssignment = async () => {
    await api.put(`/admin/potholes/${overridePotholeId}/override-assignment`, {
      contractor_id: overrideContractorId
    });
    await loadPotholes();
  };

  return (
    <div className="panel">
      <h2>Admin Dashboard</h2>

      <div className="stats-grid">
        <StatCard label="Total Submissions" value={stats.total} />
        <StatCard label="In Progress" value={stats.inProgress} />
        <StatCard label="Completed" value={stats.completed} />
      </div>

      <div className="card form-grid">
        <h3>Add Contractor</h3>
        <label>
          Name
          <input value={contractor.name} onChange={(e) => setContractor((s) => ({ ...s, name: e.target.value }))} />
        </label>
        <label>
          Phone
          <input value={contractor.phone} onChange={(e) => setContractor((s) => ({ ...s, phone: e.target.value }))} />
        </label>
        <label>
          Latitude
          <input type="number" step="0.000001" value={contractor.latitude} onChange={(e) => setContractor((s) => ({ ...s, latitude: Number(e.target.value) }))} />
        </label>
        <label>
          Longitude
          <input type="number" step="0.000001" value={contractor.longitude} onChange={(e) => setContractor((s) => ({ ...s, longitude: Number(e.target.value) }))} />
        </label>
        <button onClick={addContractor}>Save Contractor</button>
      </div>

      <div className="card form-grid">
        <h3>Override Assignment</h3>
        <label>
          Pothole ID
          <input type="number" value={overridePotholeId} onChange={(e) => setOverridePotholeId(Number(e.target.value))} />
        </label>
        <label>
          Contractor ID
          <input type="number" value={overrideContractorId} onChange={(e) => setOverrideContractorId(Number(e.target.value))} />
        </label>
        <button onClick={overrideAssignment}>Override</button>
      </div>

      <div className="card">
        <h3>All Potholes</h3>
        <button onClick={loadPotholes}>Refresh</button>
        <pre>{JSON.stringify(potholes, null, 2)}</pre>
      </div>
    </div>
  );
}
