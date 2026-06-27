import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export const SEVERITY_COLORS: Record<string, string> = {
  LOW: "#16a34a",
  MEDIUM: "#d97706",
  HIGH: "#ea580c",
  CRITICAL: "#dc2626",
  PENDING: "#64748b",
};

export function severityBadge(sev?: string | null) {
  const s = sev || "PENDING";
  const map: Record<string, string> = {
    LOW: "bg-green-500/15 text-green-400 border-green-500/30",
    MEDIUM: "bg-amber-500/15 text-amber-400 border-amber-500/30",
    HIGH: "bg-orange-500/15 text-orange-400 border-orange-500/30",
    CRITICAL: "bg-red-500/15 text-red-400 border-red-500/30",
    PENDING: "bg-slate-500/15 text-slate-400 border-slate-500/30",
  };
  return map[s] || map.PENDING;
}
