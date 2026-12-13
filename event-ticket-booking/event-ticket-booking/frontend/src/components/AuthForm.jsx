import { useState } from "react";
import { api } from "../api.js";

export default function AuthForm({ onAuth }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      const body = mode === "login" ? { email: form.email, password: form.password } : form;
      onAuth(await api(`/api/auth/${mode}`, { method: "POST", body }));
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  };

  return (
    <div className="grid min-h-screen md:grid-cols-2">
      <section className="flex flex-col justify-between bg-ink p-10 text-paper">
        <h1 className="font-display text-3xl font-extrabold">Stubly</h1>
        <div>
          <p className="font-display text-5xl font-extrabold leading-tight">Find the night worth leaving the house for.</p>
          <p className="mt-4 max-w-md text-paper/70">Browse concerts, conferences, matches and plays. Book in seconds, cancel any time before the doors open.</p>
        </div>
        <div className="relative my-8 h-24 max-w-sm rounded-xl bg-stub text-white">
          <span className="absolute -left-3 top-1/2 h-6 w-6 -translate-y-1/2 rounded-full bg-ink" />
          <span className="absolute -right-3 top-1/2 h-6 w-6 -translate-y-1/2 rounded-full bg-ink" />
          <div className="flex h-full items-center justify-between px-8">
            <span className="font-display text-xl font-extrabold">ADMIT ONE</span>
            <span className="border-l border-dashed border-white/60 pl-4 text-sm">Row A · Seat 12</span>
          </div>
        </div>
      </section>
      <section className="flex items-center justify-center p-8">
        <form onSubmit={submit} className="w-full max-w-sm space-y-4">
          <h2 className="font-display text-3xl font-extrabold">{mode === "login" ? "Welcome back" : "Create your account"}</h2>
          {mode === "register" && (
            <label className="block text-sm font-medium">Name
              <input className="field mt-1" required value={form.name} onChange={set("name")} autoComplete="name" /></label>
          )}
          <label className="block text-sm font-medium">Email
            <input className="field mt-1" type="email" required value={form.email} onChange={set("email")} autoComplete="email" /></label>
          <label className="block text-sm font-medium">Password
            <input className="field mt-1" type="password" required minLength={6} value={form.password} onChange={set("password")}
              autoComplete={mode === "login" ? "current-password" : "new-password"} /></label>
          {error && <p role="alert" className="rounded-lg bg-stub/10 px-3 py-2 text-sm text-stub">{error}</p>}
          <button className="btn w-full" disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}</button>
          <p className="text-sm">
            {mode === "login" ? "New here?" : "Already registered?"}{" "}
            <button type="button" className="font-semibold text-teal underline" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
              {mode === "login" ? "Create an account" : "Sign in"}
            </button>
          </p>
        </form>
      </section>
    </div>
  );
}
