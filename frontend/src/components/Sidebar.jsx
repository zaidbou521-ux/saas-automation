import { NavLink, useNavigate } from "react-router-dom";
import { clearToken } from "../api";

const links = [
  { to: "/", icon: "◧", label: "نظرة عامة", end: true },
  { to: "/automations", icon: "⚙", label: "الأتمتة" },
  { to: "/integrations", icon: "⛓", label: "الحسابات المرتبطة" },
];

export default function Sidebar({ orgName, email }) {
  const navigate = useNavigate();

  function handleLogout() {
    clearToken();
    navigate("/login");
  }

  const initial = (orgName || email || "؟").trim().charAt(0).toUpperCase();

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">أت</div>
        <div className="brand-name">
          محطّة الأتمتة
          <small>فكرة → منشور</small>
        </div>
      </div>

      <nav className="nav">
        {links.map((l) => (
          <NavLink
            key={l.to}
            to={l.to}
            end={l.end}
            className={({ isActive }) => "nav-item" + (isActive ? " active" : "")}
          >
            <span className="nav-icon">{l.icon}</span>
            {l.label}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="org-chip">
          <span className="org-avatar">{initial}</span>
          <div>
            <div style={{ color: "var(--text-on-ink)", fontWeight: 600 }}>
              {orgName || "منظمتي"}
            </div>
            <div>{email}</div>
          </div>
        </div>
        <button className="logout-btn" onClick={handleLogout}>
          تسجيل الخروج
        </button>
      </div>
    </aside>
  );
}
