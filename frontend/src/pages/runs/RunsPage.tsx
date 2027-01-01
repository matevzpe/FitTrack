import { useEffect, useState, type FormEvent } from "react";

type Run = {
  id: number;
  date: string;
  distance_km: number;
  duration_s: number;
  pace_s: number;
  note?: string;
  is_shared: boolean;
};
type Score = { username: string; distance_km: number };

/** Vmesnik za skupni odjemalec API, ki doda prijavni žeton in vrne JSON. */
export type RunRequest = <T>(path: string, init?: RequestInit) => Promise<T>;

const pad = (n: number) => String(n).padStart(2, "0");

/** Pretvori sekunde v minute in sekunde, tudi pri tempu nad eno uro. */
export function pace(seconds: number) {
  return Math.floor(seconds / 60) + ":" + pad(seconds % 60);
}

function today() {
  const d = new Date();
  return [d.getFullYear(), pad(d.getMonth() + 1), pad(d.getDate())].join("-");
}

/** Prikaže osebne teke in skupno lestvico. Ob menjavi uporabnika zamenjaj key. */
export default function RunsPage({ request }: { request: RunRequest }) {
  const [runs, setRuns] = useState<Run[]>([]);
  const [scores, setScores] = useState<Score[] | null>(null);
  const [km, setKm] = useState<number>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [version, reload] = useState(0);
  const day = today();

  useEffect(() => {
    let active = true;
    Promise.all([
      request<Run[]>("/runs"),
      request<{ distance_km: number }>("/runs/weekly?day=" + day),
      request<Score[]>("/runs/leaderboard?day=" + day).catch(() => null),
    ]).then(([items, weekly, board]) => {
      if (!active) return;
      setRuns(items);
      setKm(weekly.distance_km);
      setScores(board);
      setError("");
    }).catch(() => {
      if (active) setError("Podatkov ni bilo mogoče osvežiti. Preveri prijavo.");
    });
    return () => { active = false; };
  }, [request, version, day]);

  async function save(path: string, body: object, form?: HTMLFormElement) {
    setBusy(true);
    try {
      await request(path, {
        method: form ? "POST" : "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      form?.reset();
      reload(v => v + 1);
    } catch {
      setError("Shranjevanje ni uspelo. Preveri podatke in prijavo.");
    } finally {
      setBusy(false);
    }
  }

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const values = new FormData(form);
    const [h, m, s] = String(values.get("time")).split(":").map(Number);
    const duration_s = h * 3600 + m * 60 + s;
    if (!duration_s) return setError("Čas mora biti daljši od nič sekund.");
    void save("/runs", {
      date: values.get("date"), distance_km: Number(values.get("km")),
      duration_s, note: values.get("note") || null,
    }, form);
  }

  const field = "block w-full rounded-lg border p-2";
  const card = "space-y-3 rounded-2xl border p-5";
  return <main className="mx-auto max-w-4xl space-y-5 p-4">
    <header className="flex items-center justify-between">
      <h1 className="text-3xl font-bold">Tek</h1>
      <strong>Ta teden · {km ?? "–"} km</strong>
    </header>
    {error && <div role="alert">{error} <button className="underline"
      onClick={() => reload(v => v + 1)}>Osveži</button></div>}
    <div className="grid gap-5 md:grid-cols-2">
      <form className={card} onSubmit={submit}>
        <h2 className="text-xl font-semibold">Nov tek</h2>
        <label className="block">Datum<input className={field} name="date" type="date" defaultValue={day} required /></label>
        <label className="block">Razdalja (km)<input className={field} name="km" type="number" min="0.001" max="100000" step="0.001" required /></label>
        <label className="block">Čas (ure:minute:sekunde)<input className={field} name="time" pattern="[0-9]{1,3}:[0-5][0-9]:[0-5][0-9]" placeholder="00:25:00" required /></label>
        <label className="block">Opomba<textarea className={field} name="note" maxLength={500} /></label>
        <button className="rounded-lg bg-slate-900 px-4 py-2 text-white" disabled={busy}>Shrani zasebno</button>
      </form>
      <section className={card}>
        <h2 className="text-xl font-semibold">Tedenska lestvica</h2>
        <p>Samo deljeni teki tebe in potrjenih prijateljev.</p>
        {!scores ? <p>Lestvica trenutno ni na voljo.</p> : !scores.length ?
          <p>Ta teden še ni deljenih tekov.</p> :
          <ol>{scores.map((s, i) => <li key={s.username} className="flex justify-between border-b py-3">
            <span>{i + 1}. {s.username}</span><strong>{s.distance_km} km</strong>
          </li>)}</ol>}
      </section>
    </div>
    <section className={card}>
      <h2 className="text-xl font-semibold">Zgodovina</h2>
      {km !== undefined && !runs.length && <p>Vpiši svoj prvi tek.</p>}
      {runs.map(r => <article key={r.id} className="border-t py-3">
        <time>{r.date}</time>
        <p>{r.distance_km} km · {Math.floor(r.duration_s / 3600)}:{pad(Math.floor(r.duration_s / 60) % 60)}:{pad(r.duration_s % 60)} · {pace(r.pace_s)} min/km</p>
        <p className="break-words">{r.note}</p>
        <button className="underline" disabled={busy}
          onClick={() => save("/runs/" + r.id + "/share", { is_shared: !r.is_shared })}>
          {r.is_shared ? "Prekliči deljenje" : "Deli s prijatelji"}
        </button>
      </article>)}
    </section>
  </main>;
}
