import { useEffect, useState } from "react";
import { api } from "../api";

export default function Integrations() {
  const [google, setGoogle] = useState([]);
  const [instagram, setInstagram] = useState([]);
  const [error, setError] = useState("");
  const [connecting, setConnecting] = useState("");

  async function load() {
    try {
      const [g, i] = await Promise.all([api.googleConnections(), api.instagramConnections()]);
      setGoogle(g);
      setInstagram(i);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
    // لو رجع المستخدم من صفحة الموافقة (Google/Instagram) نحدّث القائمة
    const params = new URLSearchParams(window.location.search);
    if (params.get("google") || params.get("instagram")) {
      window.history.replaceState({}, "", "/integrations");
    }
  }, []);

  async function connectGoogle() {
    setConnecting("google");
    setError("");
    try {
      const { authorization_url } = await api.googleConnectUrl();
      window.location.href = authorization_url;
    } catch (err) {
      setError(err.message);
      setConnecting("");
    }
  }

  async function connectInstagram() {
    setConnecting("instagram");
    setError("");
    try {
      const { authorization_url } = await api.instagramConnectUrl();
      window.location.href = authorization_url;
    } catch (err) {
      setError(err.message);
      setConnecting("");
    }
  }

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">الحسابات المرتبطة</h1>
          <p className="page-subtitle">اربط حساب Google Sheets وحساب Instagram Business قبل إنشاء أي أتمتة.</p>
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      <div className="integration-grid">
        <div className="integration-card">
          <div className="integration-head">
            <div className="integration-icon google">G</div>
            <div>
              <div className="integration-name">Google Sheets</div>
            </div>
          </div>
          <p className="integration-desc">
            يقرأ الأفكار الجديدة من شيتاتك ويكتب رجوعًا حالة النشر ورابط المنشور تلقائيًا.
          </p>

          {google.length > 0 && (
            <div className="connected-list">
              {google.map((c) => (
                <div className="connected-row" key={c.id}>
                  <span>{c.google_account_email || "حساب Google مرتبط"}</span>
                  <span className="dot" />
                </div>
              ))}
            </div>
          )}

          <button className="btn btn-primary btn-sm" onClick={connectGoogle} disabled={connecting === "google"}>
            {connecting === "google" && <span className="spinner" />}
            {google.length > 0 ? "ربط حساب Google آخر" : "ربط حساب Google"}
          </button>
        </div>

        <div className="integration-card">
          <div className="integration-head">
            <div className="integration-icon instagram">◎</div>
            <div>
              <div className="integration-name">Instagram Business</div>
            </div>
          </div>
          <p className="integration-desc">
            ينشر الصورة والكابشن مباشرة على حساب Instagram Business المرتبط بصفحة فيسبوك.
          </p>

          {instagram.length > 0 && (
            <div className="connected-list">
              {instagram.map((c) => (
                <div className="connected-row" key={c.id}>
                  <span>@{c.ig_username || "حساب مرتبط"}</span>
                  <span className="dot" />
                </div>
              ))}
            </div>
          )}

          <button
            className="btn btn-primary btn-sm"
            onClick={connectInstagram}
            disabled={connecting === "instagram"}
          >
            {connecting === "instagram" && <span className="spinner" />}
            {instagram.length > 0 ? "ربط حساب Instagram آخر" : "ربط حساب Instagram"}
          </button>
        </div>
      </div>
    </>
  );
}
