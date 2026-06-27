"use client";
import { useEffect, useState } from "react";
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, Legend, CartesianGrid, ResponsiveContainer,
} from "recharts";
import { api } from "@/lib/api";
import { Card } from "@/components/ui";
import { SEVERITY_COLORS } from "@/lib/utils";

const PIE = ["#3b82f6", "#8b5cf6", "#06b6d4", "#f59e0b", "#ef4444", "#10b981", "#ec4899"];
const tip = { background: "#0f172a", border: "1px solid #334155", borderRadius: 8 };

export default function AnalyticsPage() {
  const [d, setD] = useState<any>(null);
  useEffect(() => { api.analytics().then(setD).catch(() => setD({ error: true })); }, []);

  if (!d) return <p className="text-slate-400">Loading analytics…</p>;
  if (d.error) return <Card><p className="text-red-400">Backend unavailable.</p></Card>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Risk Analytics</h1>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h3 className="mb-4 font-semibold">Monthly Incidents &amp; Critical Trend</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={d.monthly_incidents}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="month" tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <YAxis allowDecimals={false} tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <Tooltip contentStyle={tip} />
              <Legend />
              <Line type="monotone" dataKey="incidents" stroke="#3b82f6" strokeWidth={2} />
              <Line type="monotone" dataKey="critical" stroke="#ef4444" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </Card>

        <Card>
          <h3 className="mb-4 font-semibold">Incident Categories</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={d.incident_categories} dataKey="value" nameKey="name"
                cx="50%" cy="50%" outerRadius={95} label>
                {d.incident_categories.map((_: any, i: number) => (
                  <Cell key={i} fill={PIE[i % PIE.length]} />
                ))}
              </Pie>
              <Tooltip contentStyle={tip} />
            </PieChart>
          </ResponsiveContainer>
        </Card>

        <Card>
          <h3 className="mb-4 font-semibold">Risk by Department</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={d.risk_by_department}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="department" tick={{ fill: "#94a3b8", fontSize: 10 }} />
              <YAxis allowDecimals={false} tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <Tooltip contentStyle={tip} cursor={{ fill: "#1e293b55" }} />
              <Legend />
              {["LOW", "MEDIUM", "HIGH", "CRITICAL"].map((s) => (
                <Bar key={s} dataKey={s} stackId="a" fill={SEVERITY_COLORS[s]} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </Card>

        <Card>
          <h3 className="mb-4 font-semibold">Open vs Closed Tickets</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={d.ticket_status} dataKey="value" nameKey="name"
                cx="50%" cy="50%" innerRadius={55} outerRadius={95} label>
                <Cell fill="#f59e0b" />
                <Cell fill="#10b981" />
              </Pie>
              <Tooltip contentStyle={tip} />
            </PieChart>
          </ResponsiveContainer>
        </Card>
      </div>
    </div>
  );
}
