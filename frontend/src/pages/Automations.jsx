import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

const emptyForm = {
  google_connection_id: "",
  instagram_connection_id: "",
  spreadsheet_id: "",
  sheet_name: "Sheet1",
  idea_column: "A",
  status_column: "B",
  link_column: "C",
  brand_voice_prompt: "",
};

export default function Automations() {
  const [automations, setAutomations] = useState([]);
  const [google, setGoogle] = useState([]);
  const [instagram, setInstagram] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [runningId, setRunningId] = useState("");

  async function load() {
    try {
      const [a, g, i] = await Promise.all([
        api.listAutomations(),
        api.googleConnections(),
        api.instagramConnections(),
      ]);
      setAutomations(a);
      setGoogle(g);
      setInstagram(i);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
  }

  async function handleCreate(e) {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      await api.createAutomation(form);
      setForm(emptyForm);
      setShowForm(false);
      await load();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleToggle(id) {
    await api.toggleAutomation(id);
    load();
  }

  async function handleRunNow(id) {
    setRunningId(id);
    try {
      await api.runNow(id);
    } catch (err) {
      setError(err.message);
    } finally {
      setRunningId("");
    }
  }

  const noConnections = google.length === 0 || instagram.length === 0;

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">الأتمتة</h1>
          <p className="page-subtitle">كل أتمتة تربط شيت أفكار واحد بحساب Instagram واحد.</p>
        </div>
        {!noConnections && (
          <button className="btn btn-accent" onClick={() => setShowForm((v) => !v)}>
            {showForm ? "إغلاق" : "+ أتمتة جديدة"}
          </button>
        )}
      </div>

      {error && <div className="error-box">{error}</div>}

      {noConnections && (
        <div className="card" style={{ marginBottom: 24 }}>
          <div className="empty-state" style={{ padding: "30px 10px" }}>
            <div className="empty-state-icon">⛓</div>
            <h3>اربط حساباتك أولاً</h3>
            <p>تحتاج ربط حساب Google وحساب Instagram قبل إنشاء أي أتمتة.</p>
            <Link to="/integrations" className="btn btn-primary btn-sm">
              الذهاب لصفحة الربط
            </Link>
          </div>
        </div>
      )}

      {showForm && (
        <form className="card form-grid" onSubmit={handleCreate} style={{ marginBottom: 28 }}>
          <div className="field-row">
            <div className="field">
              <label>حساب Google</label>
              <select
                required
                value={form.google_connection_id}
                onChange={(e) => update("google_connection_id", e.target.value)}
              >
                <option value="">اختر حسابًا</option>
                {google.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.google_account_email || g.id}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label>حساب Instagram</label>
              <select
                required
                value={form.instagram_connection_id}
                onChange={(e) => update("instagram_connection_id", e.target.value)}
              >
                <option value="">اختر حسابًا</option>
                {instagram.map((i) => (
                  <option key={i.id} value={i.id}>
                    @{i.ig_username || i.id}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label>اسم الشيت (Tab)</label>
              <input value={form.sheet_name} onChange={(e) => update("sheet_name", e.target.value)} />
            </div>
          </div>

          <div className="field">
            <label>معرّف الشيت (Spreadsheet ID)</label>
            <input
              required
              placeholder="من رابط الشيت: docs.google.com/spreadsheets/d/【هذا الجزء】/edit"
              value={form.spreadsheet_id}
              onChange={(e) => update("spreadsheet_id", e.target.value)}
            />
          </div>

          <div className="field-row">
            <div className="field">
              <label>عمود الفكرة</label>
              <input value={form.idea_column} onChange={(e) => update("idea_column", e.target.value)} />
            </div>
            <div className="field">
              <label>عمود الحالة</label>
              <input value={form.status_column} onChange={(e) => update("status_column", e.target.value)} />
            </div>
            <div className="field">
              <label>عمود الرابط</label>
              <input value={form.link_column} onChange={(e) => update("link_column", e.target.value)} />
            </div>
          </div>

          <div className="field">
            <label>أسلوب الكتابة (اختياري)</label>
            <textarea
              rows={2}
              placeholder="مثال: أسلوب ودّي وقريب من الناس، مع لمسة فكاهة خفيفة."
              value={form.brand_voice_prompt}
              onChange={(e) => update("brand_voice_prompt", e.target.value)}
            />
            <div className="hint">يترك فارغًا لاستخدام أسلوب احترافي عام.</div>
          </div>

          <button className="btn btn-primary" disabled={saving} type="submit">
            {saving && <span className="spinner" />}
            حفظ الأتمتة
          </button>
        </form>
      )}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>الشيت</th>
              <th>الحالة</th>
              <th>آخر صف تمت معالجته</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {automations.length === 0 && (
              <tr>
                <td colSpan={4}>
                  <div className="empty-state">
                    <div className="empty-state-icon">⚙</div>
                    <h3>ما فيه أتمتة بعد</h3>
                    <p>أنشئ أول أتمتة وابدأ النشر التلقائي من شيتك.</p>
                  </div>
                </td>
              </tr>
            )}
            {automations.map((a) => (
              <tr key={a.id}>
                <td>
                  <Link to={`/automations/${a.id}`} style={{ fontWeight: 600, textDecoration: "none" }}>
                    {a.spreadsheet_id.slice(0, 18)}… / {a.sheet_name}
                  </Link>
                </td>
                <td>
                  <button
                    className={"toggle-switch" + (a.is_active ? " on" : "")}
                    onClick={() => handleToggle(a.id)}
                    title={a.is_active ? "إيقاف" : "تفعيل"}
                  />
                </td>
                <td style={{ fontFamily: "var(--font-data)" }}>صف {a.last_processed_row}</td>
                <td>
                  <button
                    className="btn btn-ghost btn-sm"
                    onClick={() => handleRunNow(a.id)}
                    disabled={runningId === a.id}
                  >
                    {runningId === a.id && <span className="spinner" />}
                    تشغيل فوري
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
