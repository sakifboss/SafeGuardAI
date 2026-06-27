"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { motion } from "framer-motion";
import { Loader2, Send, CheckCircle2, Power } from "lucide-react";
import { api, Incident } from "@/lib/api";
import { Card, Badge } from "@/components/ui";
import { severityBadge } from "@/lib/utils";

const DEPARTMENTS = ["Operations", "Production", "Maintenance", "Mechanical", "Electrical", "Quality", "Safety"];

interface FormData {
  title: string; description: string; department: string;
  machine_name: string; location: string; reported_severity: string;
}

export default function ReportPage() {
  const { register, handleSubmit, reset, formState: { errors } } = useForm<FormData>({
    defaultValues: { department: "Operations", reported_severity: "" },
  });
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Incident | null>(null);

  async function onSubmit(form: FormData) {
    setLoading(true);
    setResult(null);
    try {
      const created = await api.createIncident({
        ...form,
        reported_severity: form.reported_severity || null,
      });
      // Agent runs in background — poll until analyzed.
      let inc = created;
      for (let i = 0; i < 20 && inc.status !== "RESPONDED"; i++) {
        await new Promise((r) => setTimeout(r, 600));
        inc = await api.incident(created.id);
      }
      setResult(inc);
      reset();
    } catch (e) {
      alert("Failed to submit: " + e);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card>
        <h1 className="text-xl font-bold">Report an Incident</h1>
        <p className="mt-1 text-sm text-slate-400">
          Describe what happened. The AI agent does the rest.
        </p>
        <form onSubmit={handleSubmit(onSubmit)} className="mt-5 space-y-4">
          <Field label="Incident Title" error={errors.title?.message}>
            <input className={input} placeholder="Oil leak near Machine A12"
              {...register("title", { required: "Title is required" })} />
          </Field>
          <Field label="Description" error={errors.description?.message}>
            <textarea rows={4} className={input}
              placeholder="Oil is leaking from Machine A12 and workers almost slipped…"
              {...register("description", { required: "Description is required" })} />
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Department">
              <select className={input} {...register("department")}>
                {DEPARTMENTS.map((d) => <option key={d}>{d}</option>)}
              </select>
            </Field>
            <Field label="Machine Name">
              <input className={input} placeholder="A12" {...register("machine_name")} />
            </Field>
            <Field label="Location">
              <input className={input} placeholder="Line 3 - Bay B" {...register("location")} />
            </Field>
            <Field label="Severity (optional)">
              <select className={input} {...register("reported_severity")}>
                <option value="">Let AI decide</option>
                {["LOW", "MEDIUM", "HIGH", "CRITICAL"].map((s) => <option key={s}>{s}</option>)}
              </select>
            </Field>
          </div>
          <button type="submit" disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-brand-600 px-4 py-3 font-semibold text-white transition hover:bg-brand-500 disabled:opacity-60">
            {loading ? <><Loader2 className="h-4 w-4 animate-spin" /> Agent analyzing…</>
                     : <><Send className="h-4 w-4" /> Submit to AI Agent</>}
          </button>
        </form>
      </Card>

      <div>
        {!result && !loading && (
          <Card className="flex h-full items-center justify-center text-center text-slate-500">
            <p>The agent&apos;s analysis will appear here after you submit.</p>
          </Card>
        )}
        {loading && (
          <Card className="flex h-full flex-col items-center justify-center gap-3 text-slate-400">
            <Loader2 className="h-8 w-8 animate-spin text-brand-500" />
            <p>Identifying hazards, scoring risk, generating actions…</p>
          </Card>
        )}
        {result && (
          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
            <Card className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-2 font-semibold text-green-400">
                  <CheckCircle2 className="h-5 w-5" /> Analysis complete
                </span>
                <Badge className={severityBadge(result.severity)}>
                  {result.severity} · {result.risk_score}/100
                </Badge>
              </div>
              {result.requires_shutdown && (
                <div className="flex items-center gap-2 rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-2 text-sm text-red-300">
                  <Power className="h-4 w-4" /> Immediate equipment shutdown recommended.
                </div>
              )}
              <Detail title="Category" text={result.category} />
              <Detail title="Assigned Department" text={result.assigned_department} />
              <Detail title="Executive Summary" text={result.executive_summary} />
              <ListDetail title="Hazards" items={result.hazards} />
              <ListDetail title="Corrective Actions" items={result.corrective_actions} />
              <ListDetail title="Recommended PPE" items={result.ppe_recommendations} />
              <a href={`/api/incident/${result.id}/report`} target="_blank"
                className="inline-block rounded-lg border border-brand-500/40 px-4 py-2 text-sm text-brand-400 transition hover:bg-brand-600/10">
                Download PDF Report
              </a>
              <p className="text-xs text-slate-600">Engine: {result.analysis_engine}</p>
            </Card>
          </motion.div>
        )}
      </div>
    </div>
  );
}

const input = "w-full rounded-lg border border-slate-700 bg-slate-900/60 px-3 py-2 text-sm outline-none transition focus:border-brand-500";

function Field({ label, error, children }: { label: string; error?: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-sm text-slate-400">{label}</span>
      {children}
      {error && <span className="mt-1 block text-xs text-red-400">{error}</span>}
    </label>
  );
}

function Detail({ title, text }: { title: string; text: string | null }) {
  return (
    <div>
      <p className="text-xs uppercase tracking-wide text-slate-500">{title}</p>
      <p className="text-sm text-slate-200">{text || "—"}</p>
    </div>
  );
}

function ListDetail({ title, items }: { title: string; items: string[] | null }) {
  return (
    <div>
      <p className="text-xs uppercase tracking-wide text-slate-500">{title}</p>
      <ul className="mt-1 list-inside list-disc space-y-0.5 text-sm text-slate-300">
        {(items || ["—"]).map((x, i) => <li key={i}>{x}</li>)}
      </ul>
    </div>
  );
}
