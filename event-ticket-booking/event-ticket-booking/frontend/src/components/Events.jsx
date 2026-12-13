import { useCallback, useEffect, useState } from "react";
import { api, fmtDate, money, parseUtc } from "../api.js";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];
const EMPTY = { name: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "" };

function EventCard({ ev, token, notify, onBooked }) {
  const [qty, setQty] = useState(1);
  const [busy, setBusy] = useState(false);
  const started = parseUtc(ev.starts_at) <= new Date();
  const soldOut = ev.seats_available === 0;

  const book = async () => {
    setBusy(true);
    try {
      const b = await api(`/api/events/${ev.id}/book`, { method: "POST", token, body: { tickets: Number(qty) } });
      notify(`Booked ${b.tickets} ticket(s) for ${ev.name} — ${money(b.total_price)}`);
      onBooked();
    } catch (e) { notify(e.message, "err"); } finally { setBusy(false); }
  };

  return (
    <article className="flex flex-col overflow-hidden rounded-xl border border-ink/10 bg-white">
      <div className="flex items-start justify-between gap-3 bg-mist px-5 py-4">
        <div>
          <h3 className="font-display text-xl font-extrabold leading-tight">{ev.name}</h3>
          <p className="text-sm text-ink/70">{ev.venue}</p>
        </div>
        <span className="rounded-full bg-ink px-3 py-1 text-xs font-semibold capitalize text-paper">{ev.category}</span>
      </div>
      <div className="flex flex-1 flex-col gap-3 border-t border-dashed border-ink/25 px-5 py-4">
        <p className="text-sm">{fmtDate(ev.starts_at)}</p>
        <p className="flex items-baseline justify-between">
          <span className="font-display text-2xl font-extrabold">{money(ev.price)}</span>
          <span className={`text-sm font-medium ${soldOut ? "text-stub" : "text-teal"}`}>
            {soldOut ? "Sold out" : `${ev.seats_available} seats left`}
          </span>
        </p>
        <div className="mt-auto flex items-center gap-2">
          <label className="sr-only" htmlFor={`qty-${ev.id}`}>Number of tickets</label>
          <input id={`qty-${ev.id}`} className="field w-20" type="number" min="1" max={ev.seats_available} value={qty}
            onChange={(e) => setQty(e.target.value)} disabled={soldOut || started} />
          <button className="btn flex-1" disabled={soldOut || started || busy || !(Number(qty) >= 1)} onClick={book}>
            {started ? "Already started" : soldOut ? "Sold out" : busy ? "Booking…" : `Book · ${money(ev.price * (Number(qty) || 0))}`}
          </button>
        </div>
      </div>
    </article>
  );
}

export default function Events({ token, notify }) {
  const [filters, setFilters] = useState(EMPTY);
  const [events, setEvents] = useState(null);
  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });

  const load = useCallback(async (f) => {
    const params = new URLSearchParams(Object.entries(f).filter(([, v]) => v !== ""));
    try { setEvents(await api(`/api/events/search?${params}`, { token })); }
    catch (e) { notify(e.message, "err"); setEvents([]); }
  }, [token, notify]);

  useEffect(() => { load(EMPTY); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <>
      <h2 className="font-display text-4xl font-extrabold">Upcoming events</h2>
      <form onSubmit={(e) => { e.preventDefault(); load(filters); }} className="mt-5 grid gap-3 rounded-xl border border-ink/10 bg-white p-4 sm:grid-cols-2 lg:grid-cols-4">
        <input className="field" placeholder="Event name" aria-label="Event name" value={filters.name} onChange={set("name")} />
        <input className="field" placeholder="Venue" aria-label="Venue" value={filters.venue} onChange={set("venue")} />
        <select className="field" aria-label="Category" value={filters.category} onChange={set("category")}>
          <option value="">All categories</option>
          {CATEGORIES.map((c) => <option key={c} value={c} className="capitalize">{c}</option>)}
        </select>
        <div className="flex gap-2">
          <input className="field" type="number" min="0" placeholder="Min ₹" aria-label="Minimum price" value={filters.min_price} onChange={set("min_price")} />
          <input className="field" type="number" min="0" placeholder="Max ₹" aria-label="Maximum price" value={filters.max_price} onChange={set("max_price")} />
        </div>
        <label className="text-xs font-medium">From<input className="field mt-1" type="date" value={filters.date_from} onChange={set("date_from")} /></label>
        <label className="text-xs font-medium">To<input className="field mt-1" type="date" value={filters.date_to} onChange={set("date_to")} /></label>
        <div className="flex items-end gap-2 sm:col-span-2">
          <button className="btn">Search</button>
          <button type="button" className="btn-ghost" onClick={() => { setFilters(EMPTY); load(EMPTY); }}>Clear filters</button>
        </div>
      </form>
      {events === null ? <p className="mt-8">Loading events…</p> : events.length === 0 ? (
        <p className="mt-8 rounded-xl bg-mist p-6">No events match these filters. Try widening the dates or price range.</p>
      ) : (
        <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((ev) => <EventCard key={ev.id} ev={ev} token={token} notify={notify} onBooked={() => load(filters)} />)}
        </div>
      )}
    </>
  );
}
