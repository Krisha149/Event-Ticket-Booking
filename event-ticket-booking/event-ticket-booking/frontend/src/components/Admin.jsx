import { useCallback, useEffect, useState } from "react";
import { api, fmtDate, money, parseUtc } from "../api.js";

const BLANK = { code: "", name: "", venue: "", category: "concert", starts_at: "", price: "", seats_available: "" };
// <input type="datetime-local"> expects local "YYYY-MM-DDTHH:mm".
const toLocalInput = (s) => {
  const d = parseUtc(s);
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
};

export default function Admin({ token, notify }) {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(BLANK);
  const [editingId, setEditingId] = useState(null);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const load = useCallback(async () => {
    try { setEvents(await api("/api/events?include_past=true", { token })); } catch (e) { notify(e.message, "err"); }
  }, [token, notify]);
  useEffect(() => { load(); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const save = async (e) => {
    e.preventDefault();
    const body = { ...form, starts_at: new Date(form.starts_at).toISOString(), price: Number(form.price), seats_available: Number(form.seats_available) };
    try {
      if (editingId) await api(`/api/events/${editingId}`, { method: "PUT", token, body });
      else await api("/api/events", { method: "POST", token, body });
      notify(editingId ? "Event updated." : "Event created.");
      setForm(BLANK); setEditingId(null); load();
    } catch (err) { notify(err.message, "err"); }
  };
  const edit = (ev) => { setEditingId(ev.id); setForm({ ...ev, starts_at: toLocalInput(ev.starts_at) }); window.scrollTo({ top: 0, behavior: "smooth" }); };
  const remove = async (ev) => {
    if (!window.confirm(`Delete "${ev.name}" and all its bookings?`)) return;
    try { await api(`/api/events/${ev.id}`, { method: "DELETE", token }); notify("Event deleted."); load(); } catch (e) { notify(e.message, "err"); }
  };
  const addSeats = async (ev) => {
    const n = window.prompt(`How many seats should be added to "${ev.name}"?`, "10");
    if (n === null) return;
    try { await api(`/api/events/${ev.id}/add-seats`, { method: "POST", token, body: { seats: Number(n) } }); notify("Seats added."); load(); }
    catch (e) { notify(e.message, "err"); }
  };

  return (
    <>
      <h2 className="font-display text-4xl font-extrabold">Manage events</h2>
      <form onSubmit={save} className="mt-5 grid gap-3 rounded-xl border border-ink/10 bg-white p-5 sm:grid-cols-2 lg:grid-cols-4">
        <h3 className="font-display text-xl font-extrabold sm:col-span-2 lg:col-span-4">{editingId ? "Edit event" : "Add an event"}</h3>
        <input className="field" required placeholder="Event code (unique)" value={form.code} onChange={set("code")} />
        <input className="field" required placeholder="Name" value={form.name} onChange={set("name")} />
        <input className="field" required placeholder="Venue" value={form.venue} onChange={set("venue")} />
        <select className="field" value={form.category} onChange={set("category")} aria-label="Category">
          {["concert", "conference", "sports", "theatre"].map((c) => <option key={c}>{c}</option>)}
        </select>
        <input className="field" required type="datetime-local" aria-label="Date and time" value={form.starts_at} onChange={set("starts_at")} />
        <input className="field" required type="number" min="0" step="0.01" placeholder="Ticket price" value={form.price} onChange={set("price")} />
        <input className="field" required type="number" min="0" step="1" placeholder="Seats available" value={form.seats_available} onChange={set("seats_available")} />
        <div className="flex gap-2">
          <button className="btn">{editingId ? "Save changes" : "Add event"}</button>
          {editingId && <button type="button" className="btn-ghost" onClick={() => { setEditingId(null); setForm(BLANK); }}>Cancel</button>}
        </div>
      </form>
      <div className="mt-6 overflow-x-auto rounded-xl border border-ink/10 bg-white">
        <table className="w-full text-left text-sm">
          <thead className="bg-mist"><tr>{["Code", "Event", "When", "Price", "Seats", ""].map((h) => <th key={h} className="px-4 py-3 font-semibold">{h}</th>)}</tr></thead>
          <tbody>
            {events.map((ev) => (
              <tr key={ev.id} className="border-t border-ink/10">
                <td className="px-4 py-3 font-mono">{ev.code}</td>
                <td className="px-4 py-3">{ev.name}<div className="text-xs text-ink/60">{ev.venue} · {ev.category}</div></td>
                <td className="px-4 py-3">{fmtDate(ev.starts_at)}</td>
                <td className="px-4 py-3">{money(ev.price)}</td>
                <td className="px-4 py-3">{ev.seats_available}</td>
                <td className="flex gap-2 px-4 py-3">
                  <button className="btn-ghost" onClick={() => edit(ev)}>Edit</button>
                  <button className="btn-ghost" onClick={() => addSeats(ev)}>Add seats</button>
                  <button className="btn-danger" onClick={() => remove(ev)}>Delete</button>
                </td>
              </tr>
            ))}
            {events.length === 0 && <tr><td className="px-4 py-6" colSpan="6">No events yet. Add your first one above.</td></tr>}
          </tbody>
        </table>
      </div>
    </>
  );
}
