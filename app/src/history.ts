// Emotion history: seconds spent in each of the six detected states, per day, kept on this device only.
// The panel draws the last seven days as stacked bars, so a week of practice shows how your mix of states shifted.
import { STATES, STATE_LABEL, type StateName } from "./states";
import { fit, fonts, token } from "./charts";

const KEY = "emotif.week.v1";
type Day = Partial<Record<StateName, number>>;
export const STATE_COLOR: Record<StateName, string> = {
  calm: "#4fb3e8", stress: "#e8a23a", anxiety: "#9aa6b2", anger: "#e2553a", low_mood: "#8a74d6", drowsy: "#3f5fb4",
};

let data: Record<string, Day> = {};
try { const raw = JSON.parse(localStorage.getItem(KEY) ?? "{}"); if (raw && typeof raw === "object") data = raw; } catch { data = {}; }
let last = 0, unsaved = 0;
const listeners: (() => void)[] = [];

export function dayKey(d = new Date()): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
function save() {
  const keep = new Set(Array.from({ length: 60 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() - i); return dayKey(d); }));
  for (const k of Object.keys(data)) if (!keep.has(k)) delete data[k];
  try { localStorage.setItem(KEY, JSON.stringify(data)); } catch { /* storage unavailable */ }
  unsaved = 0; listeners.forEach(f => f());
}

/** Call whenever the detected state is updated. Time between calls (capped at 2 s) goes to the current state while it is live. */
export function tally(st: string | null, live: boolean, now = performance.now()): void {
  const dt = last ? Math.min(2, Math.max(0, (now - last) / 1000)) : 0; last = now;
  if (!live || !st || !(STATES as readonly string[]).includes(st) || dt <= 0) return;
  const k = dayKey(), d = (data[k] ??= {});
  d[st as StateName] = (d[st as StateName] ?? 0) + dt; unsaved += dt;
  if (unsaved >= 10) save();
}
export function onHistory(f: () => void): void { listeners.push(f); }
export function flush(): void { if (unsaved > 0) save(); }
addEventListener("pagehide", flush);

export function week(): { key: string; label: string; day: Day; total: number }[] {
  return Array.from({ length: 7 }, (_, i) => {
    const d = new Date(); d.setDate(d.getDate() - (6 - i));
    const key = dayKey(d), day = data[key] ?? {};
    return { key, label: i === 6 ? "Today" : d.toLocaleDateString(undefined, { weekday: "short" }), day, total: STATES.reduce((a, s) => a + (day[s] ?? 0), 0) };
  });
}

/** Seven stacked bars, each day's share of time in each state, with minutes on top. */
export function drawWeek(cv: HTMLCanvasElement): void {
  const f = fit(cv); if (!f) return;
  const { g, w, h, dpr } = f, F = fonts(), W = week();
  const top = 22 * dpr, bot = 22 * dpr, gap = 10 * dpr, bw = (w - gap * 8) / 7;
  g.font = `${11 * dpr}px ${F.mono}`; g.textAlign = "center";
  W.forEach((d, i) => {
    const x = gap + i * (bw + gap), H = h - top - bot;
    g.fillStyle = token("--line"); roundRect(g, x, top, bw, H, 4 * dpr); g.fill();
    if (d.total > 0) {
      let y = top + H;
      for (const s of STATES) {
        const v = d.day[s] ?? 0; if (!v) continue;
        const sh = (v / d.total) * H; y -= sh;
        g.fillStyle = STATE_COLOR[s]; g.fillRect(x, y, bw, sh);
      }
      g.fillStyle = token("--ink"); g.fillText(`${Math.max(1, Math.round(d.total / 60))}m`, x + bw / 2, top - 7 * dpr);
    }
    g.fillStyle = i === 6 ? token("--ink") : token("--muted"); g.fillText(d.label, x + bw / 2, h - 6 * dpr);
  });
}
function roundRect(g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}

/** One line on the week: the state you spent the most time in, and the one that shrank the most since the first half of the week. */
export function weekSummary(): string {
  const W = week(), tot: Record<string, number> = {}; let all = 0;
  for (const d of W) for (const s of STATES) { tot[s] = (tot[s] ?? 0) + (d.day[s] ?? 0); all += d.day[s] ?? 0; }
  if (all < 60) return "Wear the headset for a few sessions and your week fills in here. Nothing leaves this device.";
  const topS = STATES.slice().sort((a, b) => tot[b] - tot[a])[0];
  const share = (ds: typeof W, s: StateName) => { const t = ds.reduce((a, d) => a + d.total, 0); return t ? ds.reduce((a, d) => a + (d.day[s] ?? 0), 0) / t : 0; };
  const early = W.slice(0, 3), late = W.slice(4);
  let drop: StateName | null = null, best = 0.05;
  for (const s of STATES) { if (s === "calm") continue; const dd = share(early, s) - share(late, s); if (dd > best) { best = dd; drop = s; } }
  return `Most of your week: ${STATE_LABEL[topS].toLowerCase()} (${Math.round((tot[topS] / all) * 100)}%).` + (drop ? ` ${STATE_LABEL[drop]} went down by ${Math.round(best * 100)} points since the start of the week.` : "") + " Kept on this device only.";
}
