import { useState } from "react";
import AdminDashboard from "./pages/AdminDashboard";
import ContractorPanel from "./pages/ContractorPanel";
import UserPanel from "./pages/UserPanel";

const ROLES = ["USER", "CONTRACTOR", "ADMIN"];

export default function App() {
  const [role, setRole] = useState("USER");

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">AI-Based Pothole Detection & Smart Assignment System</p>
          <h1>RoadCare Command Center</h1>
        </div>
        <div className="role-switch">
          {ROLES.map((r) => (
            <button key={r} className={role === r ? "active" : ""} onClick={() => setRole(r)}>
              {r}
            </button>
          ))}
        </div>
      </header>

      {role === "USER" && <UserPanel />}
      {role === "CONTRACTOR" && <ContractorPanel />}
      {role === "ADMIN" && <AdminDashboard />}
    </div>
  );
}
