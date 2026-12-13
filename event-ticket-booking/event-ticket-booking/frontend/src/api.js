// Thin fetch wrapper: attaches the JWT and surfaces backend error messages.
const BASE = import.meta.env.VITE_API_URL || "";

export async function api(path, { method = "GET", body, token } = {}) {
  const res = await fetch(BASE + path, {
    method,
    headers: {
      ...(body ? { "Content-Type": "application/json" } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Something went wrong. Please try again.");
  return data;
}

// Backend stores UTC without an offset; append Z so the browser converts to local time.
export const parseUtc = (s) => new Date(s.endsWith("Z") ? s : s + "Z");
export const fmtDate = (s) =>
  parseUtc(s).toLocaleString(undefined, { weekday: "short", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
export const money = (n) => `₹${Number(n).toLocaleString(undefined, { maximumFractionDigits: 2 })}`;
