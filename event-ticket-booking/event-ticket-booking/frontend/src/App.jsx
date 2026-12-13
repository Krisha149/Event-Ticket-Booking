import { useState } from "react";
import AuthForm from "./components/AuthForm.jsx";
import Events from "./components/Events.jsx";
import Bookings from "./components/Bookings.jsx";
import Admin from "./components/Admin.jsx";

const load = () => {
  try { return JSON.parse(localStorage.getItem("session")) || null; } catch { return null; }
};

export default function App() {
  const [session, setSession] = useState(load);
  const [view, setView] = useState("events");
  const [toast, setToast] = useState(null);

  const notify = (text, type = "ok") => {
    setToast({ text, type });
    setTimeout(() => setToast(null), 4000);
  };
  const signIn = (data) => {
    const s = { token: data.access_token, user: data.user };
    localStorage.setItem("session", JSON.stringify(s));
    setSession(s);
    setView("events");
  };
  const signOut = () => { localStorage.removeItem("session"); setSession(null); };

  if (!session) return <AuthForm onAuth={signIn} />;
  const { token, user } = session;
  const tabs = [["events", "Events"], ["bookings", "My bookings"], ...(user.role === "admin" ? [["admin", "Manage events"]] : [])];

  return (
    <div className="min-h-screen">
      <header className="border-b border-ink/10 bg-ink text-paper">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <h1 className="font-display text-2xl font-extrabold tracking-tight">Stubly</h1>
          <nav className="flex flex-wrap gap-1" aria-label="Main">
            {tabs.map(([key, label]) => (
              <button key={key} onClick={() => setView(key)} aria-current={view === key}
                className={`rounded-md px-3 py-1.5 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-paper ${view === key ? "bg-paper text-ink" : "hover:bg-white/10"}`}>
                {label}
              </button>
            ))}
          </nav>
          <div className="flex items-center gap-3 text-sm">
            <span>{user.name}{user.role === "admin" && <em className="ml-1 not-italic text-stub">(admin)</em>}</span>
            <button className="rounded-md border border-paper/40 px-3 py-1 hover:bg-white/10" onClick={signOut}>Sign out</button>
          </div>
        </div>
      </header>
      {toast && (
        <div role="status" className={`fixed right-4 top-4 z-50 max-w-sm rounded-lg px-4 py-3 text-sm font-medium text-white shadow-lg ${toast.type === "ok" ? "bg-teal" : "bg-stub"}`}>
          {toast.text}
        </div>
      )}
      <main className="mx-auto max-w-6xl px-4 py-8">
        {view === "events" && <Events token={token} notify={notify} />}
        {view === "bookings" && <Bookings token={token} notify={notify} />}
        {view === "admin" && user.role === "admin" && <Admin token={token} notify={notify} />}
      </main>
    </div>
  );
}
