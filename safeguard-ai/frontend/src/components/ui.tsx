import { cn } from "@/lib/utils";

export function Card({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn("glass rounded-2xl p-5 shadow-lg", className)}>{children}</div>;
}

export function StatCard({
  label, value, accent = "text-brand-400", icon,
}: { label: string; value: React.ReactNode; accent?: string; icon?: React.ReactNode }) {
  return (
    <Card className="flex items-center justify-between">
      <div>
        <p className="text-sm text-slate-400">{label}</p>
        <p className={cn("mt-1 text-3xl font-bold", accent)}>{value}</p>
      </div>
      {icon && <div className="text-slate-600">{icon}</div>}
    </Card>
  );
}

export function Badge({ className, children }: { className?: string; children: React.ReactNode }) {
  return (
    <span className={cn("inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium", className)}>
      {children}
    </span>
  );
}
