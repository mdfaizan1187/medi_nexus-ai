import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { ArrowRight, HeartPulse, ShieldCheck, Eye } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../api/client";

export default function Login() {
 const { signIn, startDemo, profile, session, loading, configured } = useAuth();
 const navigate = useNavigate();
 const [email, setEmail] = useState("");
 const [password, setPassword] = useState("");
 const [busy, setBusy] = useState(false);
 const [demoBusy, setDemoBusy] = useState(false);
 const [error, setError] = useState("");

 if ((session || profile) && !loading) return <Navigate to="/" replace />;

 async function submit(e: React.FormEvent) {
  e.preventDefault();
  setBusy(true);
  setError("");
  try {
   await signIn(email, password);
   navigate("/", { replace: true });
  } catch (err) {
   setError(getErrorMessage(err));
  } finally {
   setBusy(false);
  }
 }

 async function exploreDemo() {
  setDemoBusy(true);
  setError("");
  try {
   await startDemo();
   navigate("/", { replace: true });
  } catch (err) {
   setError(getErrorMessage(err));
  } finally {
   setDemoBusy(false);
  }
 }

 return <main className="login-screen">
  <div className="login-art">
   <div className="login-brand"><div className="brand-mark"><HeartPulse /></div><strong>MediNexus<span>AI</span></strong></div>
   <div className="login-copy">
    <div className="eyebrow light">HEALTHCARE SUPPLY INTELLIGENCE</div>
    <h1>Make every medicine<br />count.</h1>
    <p>Predict shortages. Prevent wastage. Connect healthcare facilities through actionable supply intelligence.</p>
    <div className="login-proof"><ShieldCheck size={18} /> Secure, role-based access</div>
   </div>
   <div className="login-art-footer">PREDICT · PREVENT · PROTECT</div>
  </div>
  <div className="login-panel">
   <form className="login-form" onSubmit={submit}>
    <div className="eyebrow">WELCOME BACK</div>
    <h2>Sign in to your workspace</h2>
    <p className="muted">Use your authorized MediNexus account to continue.</p>
    {!configured && <div className="notice warning">Staff sign-in requires Supabase configuration. You can still explore the guest demo below.</div>}
    {error && <div className="notice danger">{error}</div>}
    <label>Email address<input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@organization.org" required /></label>
    <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Enter your password" required /></label>
    <button className="button primary login-submit" disabled={busy || !configured}>
     {busy ? "Signing in…" : <>Sign in <ArrowRight size={17} /></>}
    </button>
    <div className="login-footnote">Access is managed by your network administrator.</div>
    <div className="login-divider"><span>OR</span></div>
    <button type="button" className="button secondary demo-login-button" onClick={exploreDemo} disabled={demoBusy}>
     <Eye size={16} /> {demoBusy ? "Starting demo…" : "Explore Demo"}
    </button>
    <p className="demo-login-note">Guest access is read-only. Simulations are temporary and are not saved.</p>
   </form>
  </div>
 </main>;
}
