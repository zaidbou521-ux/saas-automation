import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { api } from "../api";
import StatusBadge from "../components/StatusBadge";

export default function AutomationDetail() {
  const { id } = useParams();
  const [posts, setPosts] = useState(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      const data = await api.listPosts(id);
      setPosts(data);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 10000);
    return () => clearInterval(interval);
  }, [id]);

  return (
    <>
      <div className="page-header">
        <div>
          <Link to="/automations" style={{ fontSize: 13, color: "var(--text-on-paper-dim)" }}>
            ← رجوع للأتمتة
          </Link>
          <h1 className="page-title" style={{ marginTop: 8 }}>
            سجل المنشورات
          </h1>
          <p className="page-subtitle">كل صف من الشيت وما نتج عنه من كابشن وصورة ورابط نشر.</p>
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>الصف</th>
              <th>الفكرة</th>
              <th>الكابشن المُولَّد</th>
              <th>الحالة</th>
              <th>الرابط</th>
            </tr>
          </thead>
          <tbody>
            {posts && posts.length === 0 && (
              <tr>
                <td colSpan={5}>
                  <div className="empty-state">
                    <div className="empty-state-icon">▤</div>
                    <h3>ما فيه منشورات لهذي الأتمتة بعد</h3>
                    <p>أضف فكرة جديدة بالشيت أو اضغط "تشغيل فوري" من صفحة الأتمتة.</p>
                  </div>
                </td>
              </tr>
            )}
            {posts?.map((p) => (
              <tr key={p.id}>
                <td style={{ fontFamily: "var(--font-data)" }}>{p.source_row_number}</td>
                <td className="idea-cell">{p.idea_text}</td>
                <td className="idea-cell">{p.generated_caption || "—"}</td>
                <td>
                  <StatusBadge status={p.status} />
                  {p.status === "failed" && p.error_message && (
                    <div className="hint" style={{ color: "var(--coral)", marginTop: 4 }}>
                      {p.error_message}
                    </div>
                  )}
                </td>
                <td>
                  {p.instagram_permalink ? (
                    <a href={p.instagram_permalink} target="_blank" rel="noreferrer">
                      عرض ↗
                    </a>
                  ) : (
                    "—"
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
