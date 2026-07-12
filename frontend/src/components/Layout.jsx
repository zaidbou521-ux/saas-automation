import { useEffect, useState } from "react";
import { Outlet, useNavigate } from "react-router-dom";
import Sidebar from "./Sidebar";
import { api, isLoggedIn } from "../api";

export default function Layout() {
  const navigate = useNavigate();
  const [me, setMe] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isLoggedIn()) {
      navigate("/login");
      return;
    }
    api
      .me()
      .then(setMe)
      .catch(() => navigate("/login"))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div style={{ display: "flex", height: "100vh", alignItems: "center", justifyContent: "center" }}>
        <span className="spinner" style={{ color: "var(--ink)" }} />
      </div>
    );
  }

  return (
    <div className="app-shell">
      <Sidebar orgName={me?.organization_name} email={me?.email} />
      <main className="main">
        <Outlet context={{ me }} />
      </main>
    </div>
  );
}
