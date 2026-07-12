import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, saveToken } from "../api";

export default function Auth() {
  const navigate = useNavigate();
  const [mode, setMode] = useState("login"); // login | signup
  const [form, setForm] = useState({ organization_name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload =
        mode === "signup"
          ? { organization_name: form.organization_name, email: form.email, password: form.password }
          : { email: form.email, password: form.password };

      const data = mode === "signup" ? await api.signup(payload) : await api.login(payload);
      saveToken(data.access_token);
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-screen">
      <div className="auth-card">
        <div className="auth-brand">
          <div className="brand-mark">أت</div>
          <div style={{ fontWeight: 700 }}>محطّة الأتمتة</div>
        </div>

        <h1 className="auth-title">{mode === "login" ? "تسجيل الدخول" : "إنشاء حساب جديد"}</h1>
        <p className="auth-subtitle">
          {mode === "login"
            ? "ادخل لمتابعة أتمتة نشر المحتوى الخاصة بمنظمتك."
            : "خلال دقيقة، جهّز منظمتك وابدأ ربط حساباتك."}
        </p>

        {error && <div className="error-box">{error}</div>}

        <form className="form-grid" onSubmit={handleSubmit}>
          {mode === "signup" && (
            <div className="field">
              <label>اسم المنظمة</label>
              <input
                required
                placeholder="مثال: متجر ريحان"
                value={form.organization_name}
                onChange={(e) => update("organization_name", e.target.value)}
              />
            </div>
          )}

          <div className="field">
            <label>البريد الإلكتروني</label>
            <input
              type="email"
              required
              placeholder="you@example.com"
              value={form.email}
              onChange={(e) => update("email", e.target.value)}
            />
          </div>

          <div className="field">
            <label>كلمة المرور</label>
            <input
              type="password"
              required
              minLength={8}
              placeholder="8 أحرف على الأقل"
              value={form.password}
              onChange={(e) => update("password", e.target.value)}
            />
          </div>

          <button className="btn btn-primary" disabled={loading} type="submit">
            {loading && <span className="spinner" />}
            {mode === "login" ? "دخول" : "إنشاء الحساب"}
          </button>
        </form>

        <div className="auth-switch">
          {mode === "login" ? "ما عندك حساب؟" : "عندك حساب مسبقًا؟"}{" "}
          <button onClick={() => setMode(mode === "login" ? "signup" : "login")}>
            {mode === "login" ? "أنشئ واحد" : "سجّل دخولك"}
          </button>
        </div>
      </div>
    </div>
  );
}
