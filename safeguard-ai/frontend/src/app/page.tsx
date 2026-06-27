"use client";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ShieldCheck, Cpu, Bell, FileText, AlertTriangle, Activity,
  Workflow, ArrowRight, Wrench, Building2,
} from "lucide-react";
import { Card } from "@/components/ui";

const FEATURES = [
  { icon: Cpu, title: "Autonomous Reasoning", desc: "An LLM agent reads each report, identifies hazards and decides severity — no human triage needed." },
  { icon: AlertTriangle, title: "Safety-First Decisions", desc: "Recommends PPE, emergency actions and equipment shutdown whenever lives are at risk." },
  { icon: Wrench, title: "Auto Ticketing", desc: "Generates a prioritized maintenance ticket and routes it to the right department instantly." },
  { icon: Bell, title: "Smart Notifications", desc: "Managers, departments and maintenance are notified the moment an incident is logged." },
  { icon: FileText, title: "Instant PDF Reports", desc: "A professional compliance report is generated automatically for every incident." },
  { icon: Activity, title: "Live Analytics", desc: "Risk by department, trends and category breakdowns update in real time." },
];

const STEPS = [
  "Worker submits an incident",
  "Agent identifies hazards & category",
  "Severity & operational impact computed",
  "Corrective + preventive actions generated",
  "Ticket created & department assigned",
  "Manager notified, PDF report saved",
];

export default function Landing() {
  return (
    <div className="grid-bg -mt-6 -mx-4 px-4 pt-6">
      {/* Hero */}
      <section className="mx-auto max-w-5xl py-20 text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <span className="mb-4 inline-flex items-center gap-2 rounded-full border border-brand-500/30 bg-brand-600/10 px-4 py-1.5 text-sm text-brand-400">
            <ShieldCheck className="h-4 w-4" /> American Industrial Revolution · AI Agents
          </span>
          <h1 className="bg-gradient-to-b from-white to-slate-400 bg-clip-text text-5xl font-extrabold leading-tight text-transparent sm:text-6xl">
            Autonomous Safety<br />for the Modern Factory
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-400">
            SafeGuard AI turns a one-line incident report into a full safety response —
            hazard analysis, risk scoring, corrective actions, tickets, notifications
            and a compliance PDF. Automatically.
          </p>
          <div className="mt-8 flex justify-center gap-3">
            <Link href="/report" className="inline-flex items-center gap-2 rounded-xl bg-brand-600 px-6 py-3 font-semibold text-white shadow-lg shadow-brand-600/30 transition hover:bg-brand-500">
              Report an Incident <ArrowRight className="h-4 w-4" />
            </Link>
            <Link href="/dashboard" className="rounded-xl border border-slate-700 px-6 py-3 font-semibold text-slate-200 transition hover:bg-slate-800/60">
              View Dashboard
            </Link>
          </div>
        </motion.div>

        {/* Stats */}
        <div className="mt-16 grid grid-cols-2 gap-4 sm:grid-cols-4">
          {[
            { v: "11", l: "Hazard categories" },
            { v: "9", l: "Departments routed" },
            { v: "<1s", l: "To full analysis" },
            { v: "100%", l: "Reports automated" },
          ].map((s, i) => (
            <motion.div key={s.l}
              initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.1 * i }}>
              <Card className="text-center">
                <p className="text-3xl font-bold text-brand-400">{s.v}</p>
                <p className="mt-1 text-sm text-slate-400">{s.l}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="mx-auto max-w-6xl py-16">
        <h2 className="text-center text-3xl font-bold">What the agent does</h2>
        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f, i) => (
            <motion.div key={f.title}
              initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }} transition={{ delay: 0.05 * i }}>
              <Card className="h-full">
                <f.icon className="h-8 w-8 text-brand-500" />
                <h3 className="mt-3 font-semibold">{f.title}</h3>
                <p className="mt-1 text-sm text-slate-400">{f.desc}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="mx-auto max-w-5xl py-16">
        <h2 className="flex items-center justify-center gap-2 text-center text-3xl font-bold">
          <Workflow className="h-7 w-7 text-brand-500" /> How it works
        </h2>
        <div className="mt-10 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {STEPS.map((s, i) => (
            <Card key={s} className="flex items-start gap-3">
              <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-brand-600/20 text-sm font-bold text-brand-400">
                {i + 1}
              </span>
              <p className="text-sm text-slate-300">{s}</p>
            </Card>
          ))}
        </div>
      </section>

      <footer className="mx-auto max-w-6xl border-t border-slate-800/60 py-10 text-center text-sm text-slate-500">
        <p className="flex items-center justify-center gap-2">
          <Building2 className="h-4 w-4" /> SafeGuard AI — built for the 24h Hybrid Hackathon.
        </p>
        <p className="mt-1">Powered by FastAPI · LangGraph · Qwen2.5 · Next.js 15</p>
      </footer>
    </div>
  );
}
