"use client";
import { useEffect, useState, useCallback } from "react";
import { Search, ChevronDown, Power } from "lucide-react";
import { api } from "@/lib/api";
import { Card, Badge } from "@/components/ui";
import { severityBadge } from "@/lib/utils";

const SEVERITIES = ["", "LOW", "MEDIUM", "HIGH", "CRITICAL"];

export default function IncidentsPage() {
  const [items, setItems] = useState<any[]>([]);
  const [q, setQ] = useState("");
  const [severity, setSeverity] = useState("");
  const [sort, setSort] = useState("created_at");
  const [open, setOpen] = useState<number | null>(null);
  const [detail, setDetail] = useState<Record<number, any>>({});
  const [loading, setLoading] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (severity) params.set("severity", severity);
    params.set("sort", sort);
    try {
      setItems(await api.incidents(`?${params.toString()}`));
    } finally {
      setLoading(false);
    }
  }, [q, severity, sort]);

  useEffect(() => { load(); }, [load]);

  async function toggle(id: number) {
    if (open === id) { setOpen(null); return; }
    setOpen(id);
    if (!detail[id]) {
      const d = await api.incident(id);
      setDetail((prev) => ({ ...prev, [id]: d }));
    }
  }

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold">Incident History</h1>

      <Card className="flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
          <input value={q} onChange={(e) => setQ(e.target.value)}
            placeholder="Search title, machine, location…"
            className="w-full rounded-lg border border-slate-700 bg-slate-900/60 py-2 pl-9 pr-3 text-sm outline-none focus:border-brand-500" />
        </div>
        <select value={severity} onChange={(e) => setSeverity(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-900/60 px-3 py-2 text-sm">
          {SEVERITIES.map((s) => <option key={s} value={s}>{s || "All severities"}</option>)}
        </select>
        <select value={sort} onChange={(e) => setSort(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-900/60 px-3 py-2 text-sm">
          <option value="created_at">Newest</option>
          <option value="risk_score">Highest risk</option>
        </select>
      </Card>

      {loading && <p className="text-slate-500">Loading…</p>}

      <div className="space-y-3">
        {items.map((i) => (
          <Card key={i.id} className="p-0 overflow-hidden">
            <button onClick={() => toggle(i.id)}
              className="flex w-full items-center justify-between p-4 text-left transition hover:bg-slate-800/30">
              <div className="flex items-center gap-3">
                {i.requires_shutdown && <Power className="h-4 w-4 text-red-400" />}
                <div>
                  <p className="font-medium">{i.title}</p>
                  <p className="text-xs text-slate-500">
                    {i.category} · {i.machine_name || "—"} · {i.location || "—"}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Badge className={severityBadge(i.severity)}>{i.severity || "PENDING"}</Badge>
                <ChevronDown className={`h-4 w-4 text-slate-500 transition ${open === i.id ? "rotate-180" : ""}`} />
              </div>
            </button>
            {open === i.id && detail[i.id] && (
              <div className="border-t border-slate-800 bg-slate-900/40 p-4 text-sm">
                <p className="text-slate-300">{detail[i.id].description}</p>
                <div className="mt-3 grid gap-4 sm:grid-cols-2">
                  <Block title="Operational Impact" text={detail[i.id].operational_impact} />
                  <Block title="Safety Impact" text={detail[i.id].safety_impact} />
                  <ListBlock title="Corrective Actions" items={detail[i.id].corrective_actions} />
                  <ListBlock title="Preventive Actions" items={detail[i.id].preventive_actions} />
                </div>
                <a href={`/api/incident/${i.id}/report`} target="_blank"
                  className="mt-3 inline-block rounded-lg border border-brand-500/40 px-3 py-1.5 text-xs text-brand-400 hover:bg-brand-600/10">
                  Download PDF
                </a>
              </div>
            )}
          </Card>
        ))}
        {!loading && items.length === 0 && (
          <Card><p className="text-center text-slate-500">No incidents found.</p></Card>
        )}
      </div>
    </div>
  );
}

function Block({ title, text }: { title: string; text?: string }) {
  return (
    <div>
      <p className="text-xs uppercase tracking-wide text-slate-500">{title}</p>
      <p className="text-slate-300">{text || "—"}</p>
    </div>
  );
}
function ListBlock({ title, items }: { title: string; items?: string[] }) {
  return (
    <div>
      <p className="text-xs uppercase tracking-wide text-slate-500">{title}</p>
      <ul className="list-inside list-disc text-slate-300">
        {(items || ["—"]).map((x, i) => <li key={i}>{x}</li>)}
      </ul>
    </div>
  );
}
