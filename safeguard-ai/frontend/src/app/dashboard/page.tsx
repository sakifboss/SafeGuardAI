"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid,
} from "recharts";
import {
  AlertTriangle, ShieldAlert, Ticket, CheckCircle2, Power,
} from "lucide-react";
import { api } from "@/lib/api";
import { Card, StatCard, Badge } from "@/components/ui";
import { SEVERITY_COLORS, severityBadge } from "@/lib/utils";

export default function Dashboard() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.dashboard().then(setData).catch((e) => setError(String(e)));
  }, []);

  if (error) return <ErrorBox msg={error} />;
  if (!data) return <p className="text-slate-400">Loading dashboard…</p>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Safety Operations Dashboard</h1>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <StatCard label="Total Incidents" value={data.total_incidents}
          icon={<AlertTriangle className="h-8 w-8" />} />
        <StatCard label="Critical" value={data.critical_incidents} accent="text-red-400"
          icon={<ShieldAlert className="h-8 w-8" />} />
        <StatCard label="Open Tickets" value={data.open_tickets} accent="text-amber-400"
          icon={<Ticket className="h-8 w-8" />} />
        <StatCard label="Closed Tickets" value={data.closed_tickets} accent="text-green-400"
          icon={<CheckCircle2 className="h-8 w-8" />} />
        <StatCard label="Shutdowns" value={data.shutdowns_recommended} accent="text-orange-400"
          icon={<Power className="h-8 w-8" />} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h3 className="mb-4 font-semibold">Risk Distribution</h3>
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie data={data.risk_distribution} dataKey="value" nameKey="name"
                cx="50%" cy="50%" outerRadius={90} label>
                {data.risk_distribution.map((d: any, i: number) => (
                  <Cell key={i} fill={SEVERITY_COLORS[d.name] || "#64748b"} />
                ))}
              </Pie>
              <Tooltip contentStyle={tooltipStyle} />
            </PieChart>
          </ResponsiveContainer>
        </Card>

        <Card>
          <h3 className="mb-4 font-semibold">Incidents by Department</h3>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={data.department_stats}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <YAxis allowDecimals={false} tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <Tooltip contentStyle={tooltipStyle} cursor={{ fill: "#1e293b55" }} />
              <Bar dataKey="value" fill="#3b82f6" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>
      </div>

      <Card>
        <h3 className="mb-4 font-semibold">Recent Incidents</h3>
        <div className="divide-y divide-slate-800">
          {data.recent_incidents.map((i: any) => (
            <Link key={i.id} href={`/incidents`}
              className="flex items-center justify-between py-3 transition hover:bg-slate-800/30 -mx-2 px-2 rounded-lg">
              <div>
                <p className="font-medium">{i.title}</p>
                <p className="text-xs text-slate-500">{i.category} · {i.status}</p>
              </div>
              <Badge className={severityBadge(i.severity)}>{i.severity || "PENDING"}</Badge>
            </Link>
          ))}
          {data.recent_incidents.length === 0 && (
            <p className="py-6 text-center text-slate-500">No incidents yet.</p>
          )}
        </div>
      </Card>
    </div>
  );
}

const tooltipStyle = {
  background: "#0f172a", border: "1px solid #334155", borderRadius: 8, color: "#e2e8f0",
};

function ErrorBox({ msg }: { msg: string }) {
  return (
    <Card className="border-red-500/30">
      <p className="font-semibold text-red-400">Could not reach the backend.</p>
      <p className="mt-1 text-sm text-slate-400">{msg}</p>
      <p className="mt-2 text-sm text-slate-500">
        Start the API with <code className="text-brand-400">uvicorn app.main:app --reload</code> on port 8000.
      </p>
    </Card>
  );
}
