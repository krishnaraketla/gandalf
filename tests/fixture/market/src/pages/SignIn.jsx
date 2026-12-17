import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useStore } from "../store.jsx";

async function post(url, data) {
  const reply = await fetch(url, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(data) });
  const said = await reply.json();
  if (!reply.ok) throw new Error(said.error || "Something went wrong.");
  return said;
}

export default function SignIn() {
  const { dispatch, toast } = useStore();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const next = params.get("next")?.startsWith("/") ? params.get("next") : "/account";
  const [step, setStep] = useState("password"), [hint, setHint] = useState("");
  const [email, setEmail] = useState(""), [password, setPassword] = useState(""), [code, setCode] = useState("");
  const [shown, setShown] = useState(false), [problem, setProblem] = useState(""), [busy, setBusy] = useState(false);

  const first = async event => {
    event.preventDefault();
    setBusy(true); setProblem("");
    try {
      const said = await post("/api/signin", { email, password });
      setHint(said.hint); setStep("code");
    } catch (error) {
      setProblem(error.message);
    }
    setBusy(false);
  };
  const second = async event => {
    event.preventDefault();
    setBusy(true); setProblem("");
    try {
      const user = await post("/api/verify", { email, code });
      dispatch({ type: "signin", user });
      toast(`Welcome back, ${user.name.split(" ")[0]}`);
      navigate(next);
    } catch (error) {
      setProblem(error.message);
      setBusy(false);
    }
  };

  return (
    <div className="signin-page">
      <div className="box narrow">
        <h1>{step === "password" ? "Sign in" : "Two-step verification"}</h1>
        {problem && <p className="problem" role="alert">{problem}</p>}
        {step === "password" ? (
          <form onSubmit={first}>
            <label className="field">Email <input type="email" autoComplete="username" value={email} onChange={event => setEmail(event.target.value)} /></label>
            <label className="field">Password <input type={shown ? "text" : "password"} autoComplete="current-password" value={password} onChange={event => setPassword(event.target.value)} /></label>
            <label className="check"><input type="checkbox" checked={shown} onChange={event => setShown(event.target.checked)} /> Show password</label>
            <label className="check"><input type="checkbox" defaultChecked /> Keep me signed in</label>
            <button type="submit" className="button primary wide" disabled={busy}>{busy ? "Signing in…" : "Continue"}</button>
            <p className="muted small">Demo account: shopper@example.com / correct-horse</p>
          </form>
        ) : (
          <form onSubmit={second}>
            <div className="notice" role="status">📱 {hint}</div>
            <p>We sent a 6-digit code to the phone on your account. Enter it to finish signing in.</p>
            <label className="field">Verification code <input inputMode="numeric" autoComplete="one-time-code" maxLength={6} value={code} onChange={event => setCode(event.target.value)} /></label>
            <button type="submit" className="button primary wide" disabled={busy}>{busy ? "Checking…" : "Verify"}</button>
            <button type="button" className="link-button" onClick={() => { setStep("password"); setCode(""); setProblem(""); }}>Use a different account</button>
          </form>
        )}
      </div>
      <p className="center small">New to Mirkwood Market? <Link to="/help#account">How accounts work</Link></p>
    </div>
  );
}
