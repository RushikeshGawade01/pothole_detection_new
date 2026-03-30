import { useState } from "react";
import { api } from "../api/client";

export default function ContractorPanel() {
  const [contractorId, setContractorId] = useState(1);
  const [tasks, setTasks] = useState([]);
  const [potholeId, setPotholeId] = useState(0);
  const [status, setStatus] = useState("IN_PROGRESS");

  const loadTasks = async () => {
    const response = await api.get(`/contractor/${contractorId}/potholes`);
    setTasks(response.data);
  };

  const updateStatus = async () => {
    if (!potholeId) return;
    await api.put(`/contractor/potholes/${potholeId}/status`, {
      contractor_id: contractorId,
      status
    });
    await loadTasks();
  };

  return (
    <div className="panel">
      <h2>Contractor Panel</h2>
      <div className="card form-grid">
        <label>
          Contractor ID
          <input type="number" value={contractorId} onChange={(e) => setContractorId(Number(e.target.value))} />
        </label>
        <button onClick={loadTasks}>Load Assigned Potholes</button>
      </div>

      <div className="card form-grid">
        <label>
          Pothole ID
          <input type="number" value={potholeId} onChange={(e) => setPotholeId(Number(e.target.value))} />
        </label>
        <label>
          Status
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="IN_PROGRESS">IN_PROGRESS</option>
            <option value="COMPLETED">COMPLETED</option>
          </select>
        </label>
        <button onClick={updateStatus}>Update Status</button>
      </div>

      <div className="card">
        <h3>Assigned Tasks</h3>
        <pre>{JSON.stringify(tasks, null, 2)}</pre>
      </div>
    </div>
  );
}
