import { useCallback, useEffect, useState } from "react";
import { api, fmtDate, money } from "../api.js";

export default function Bookings({ token, notify }) {
  const [rows, setRows] = useState(null);
  const load = useCallback(async () => {
    try { setRows(await api("/api/bookings/me", { token })); } catch (e) { notify(e.message, "err"); setRows([]); }
  }, [token, notify]);
  useEffect(() => { load(); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const cancel = async (b) => {
    if (!window.confirm(`Cancel ${b.tickets} ticket(s) for ${b.event_name}?`)) return;
    try { await api(`/api/bookings/${b.id}/cancel`, { method: "POST", token }); notify("Booking cancelled. Your seats were released."); load(); }
    catch (e) { notify(e.message, "err"); }
  };

  return (
    <>
      <h2 className="font-display text-4xl font-extrabold">My bookings</h2>
      {rows === null ? <p className="mt-6">Loading…</p> : rows.length === 0 ? (
        <p className="mt-6 rounded-xl bg-mist p-6">You haven't booked anything yet. Pick an event from the Events tab.</p>
      ) : (
        <ul className="mt-6 space-y-4">
          {rows.map((b) => (
            <li key={b.id} className={`flex flex-wrap items-center justify-between gap-4 rounded-xl border border-ink/10 bg-white p-5 ${b.status === "cancelled" ? "opacity-60" : ""}`}>
              <div>
                <h3 className="font-display text-xl font-extrabold">{b.event_name}</h3>
                <p className="text-sm text-ink/70">{b.event_venue} · {fmtDate(b.event_starts_at)}</p>
                <p className="mt-1 text-sm">{b.tickets} ticket(s) · {money(b.total_price)} · booked {fmtDate(b.booked_at)}</p>
              </div>
              <div className="flex items-center gap-3">
                <span className={`rounded-full px-3 py-1 text-xs font-semibold ${b.status === "confirmed" ? "bg-teal/15 text-teal" : "bg-stub/15 text-stub"}`}>{b.status}</span>
                {b.can_cancel && <button className="btn-danger" onClick={() => cancel(b)}>Cancel booking</button>}
              </div>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
