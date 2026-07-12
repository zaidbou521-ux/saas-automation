import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import PipelineFlow from "../components/PipelineFlow";
import StatusBadge from "../components/StatusBadge";

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      const data = await api.summary();
      setSummary(data);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 15000); // تحديث تلقائي كل 15 ثانية
    return () => clearInterval(interval);
  }, []);

  if (error) return <div className="error-box">{error}</div>;
  if (!summary) return <span className="spinner" style={{ color: "var(--ink)" }} />;

  const counts = {
    ideas: summary.posts_total,
    writing: summary.posts_pending,
    published: summary.posts_published,
    failed: summary.posts_failed,
  };

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">نظرة عامة</h1>
          <p className="page-subtitle">آخر تحديث تلقائي كل 15 ثانية — كل الأرقام حقيقية من قاعدة بياناتك.</p>
        </div>
        <Link to="/automations" className="btn btn-accent">
          + أتمتة جديدة
        </Link>
      </div>

      <PipelineFlow counts={counts} />

      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">الأتمتات النشِطة</div>
          <div className="kpi-value">
            {summary.automations_active}
            <span style={{ fontSize: 15, color: "var(--text-on-paper-dim)" }}> / {summary.automations_total}</span>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">إجمالي المنشورات</div>
          <div className="kpi-value">{summary.posts_total}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">تم نشرها بنجاح</div>
          <div className="kpi-value teal">{summary.posts_published}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">بحاجة مراجعة</div>
          <div className="kpi-value coral">{summary.posts_failed}</div>
        </div>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>الفكرة</th>
              <th>الحالة</th>
              <th>رابط المنشور</th>
              <th>التاريخ</th>
            </tr>
          </thead>
          <tbody>
            {summary.recent_posts.length === 0 && (
              <tr>
                <td colSpan={4}>
                  <div className="empty-state">
                    <div className="empty-state-icon">▤</div>
                    <h3>ما فيه منشورات بعد</h3>
                    <p>أنشئ أول أتمتة واربطها بشيت فيه أفكارك.</p>
                    <Link to="/automations" className="btn btn-primary btn-sm">
                      إنشاء أتمتة
                    </Link>
                  </div>
                </td>
              </tr>
            )}
            {summary.recent_posts.map((p) => (
              <tr key={p.id}>
                <td className="idea-cell">{p.idea_text}</td>
                <td>
                  <StatusBadge status={p.status} />
                </td>
                <td>
                  {p.instagram_permalink ? (
                    <a href={p.instagram_permalink} target="_blank" rel="noreferrer">
                      عرض المنشور ↗
                    </a>
                  ) : (
                    <span style={{ color: "var(--text-on-paper-dim)" }}>—</span>
                  )}
                </td>
                <td style={{ fontFamily: "var(--font-data)", fontSize: 12.5 }}>
                  {new Date(p.created_at).toLocaleString("ar")}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
