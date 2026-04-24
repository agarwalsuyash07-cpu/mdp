import { useState } from "react";
import { useStore } from "../../state/store";
import { GlassPanel } from "../layout/GlassPanel";
import { NeonBadge } from "../ui/NeonBadge";
import type { AlertEvent } from "../../types";

const sevVariant: Record<string, "info" | "warning" | "critical"> = {
  info: "info", warning: "warning", critical: "critical",
};

const sevBorder: Record<string, string> = {
  info: "border-[rgba(34,211,238,0.2)]",
  warning: "border-[rgba(245,158,11,0.2)]",
  critical: "border-[rgba(244,63,94,0.3)] animate-pulse",
};

function AlertRow({ alert }: { alert: AlertEvent }) {
  const time = new Date(alert.ts).toLocaleTimeString("en", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  return (
    <div className={`p-2 rounded-lg border bg-white/5 flex flex-col gap-1 ${sevBorder[alert.severity] ?? ""}`}>
      <div className="flex items-center justify-between gap-2">
        <span className="text-[10px] font-mono text-slate-500">{time}</span>
        <NeonBadge label={alert.severity} variant={sevVariant[alert.severity] ?? "info"} />
      </div>
      <p className="text-xs text-slate-300 leading-snug">{alert.message}</p>
      {alert.parameter && (
        <div className="text-[10px] font-mono text-slate-500">
          {alert.parameter.toUpperCase()}: {alert.value?.toFixed(3)} · threshold {alert.threshold?.toFixed(1)}
        </div>
      )}
    </div>
  );
}

export function AlertPanel() {
  const { alerts } = useStore();
  const [filter, setFilter] = useState<"all" | "critical" | "warning" | "info">("all");

  const filtered = alerts.filter((a) => filter === "all" || a.severity === filter);
  const critCount = alerts.filter((a) => a.severity === "critical").length;
  const warnCount = alerts.filter((a) => a.severity === "warning").length;

  return (
    <GlassPanel
      title="Alerts"
      className="h-full"
      accent={critCount > 0 ? "rose" : warnCount > 0 ? "amber" : "cyan"}
    >
      <div className="flex items-center gap-2 flex-wrap">
        <NeonBadge label={`${critCount} Critical`} variant="critical" />
        <NeonBadge label={`${warnCount} Warning`} variant="warning" />
        <span className="text-[10px] text-slate-500 font-mono ml-auto">{alerts.length} total</span>
      </div>

      <div className="flex gap-1">
        {(["all", "critical", "warning", "info"] as const).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-2 py-0.5 rounded-full text-[10px] font-mono border transition-all ${
              filter === f
                ? "border-[#22D3EE] text-[#22D3EE] bg-[rgba(34,211,238,0.1)]"
                : "border-slate-700 text-slate-500"
            }`}
          >
            {f}
          </button>
        ))}
      </div>

      <div className="flex flex-col gap-2 overflow-y-auto max-h-64">
        {filtered.length === 0 ? (
          <p className="text-slate-500 text-xs text-center py-4">No alerts</p>
        ) : (
          filtered.map((a, i) => <AlertRow key={`${a.ts}-${i}`} alert={a} />)
        )}
      </div>

      <div className="flex gap-2 pt-1">
        <a
          href="/api/reports/alerts.csv"
          target="_blank"
          className="flex-1 text-center py-1.5 rounded-full text-[10px] font-mono border border-slate-700 text-slate-400 hover:border-[#22D3EE] hover:text-[#22D3EE] transition-all"
        >
          Export CSV
        </a>
        <a
          href="/api/reports/daily.pdf"
          target="_blank"
          className="flex-1 text-center py-1.5 rounded-full text-[10px] font-mono border border-slate-700 text-slate-400 hover:border-[#22D3EE] hover:text-[#22D3EE] transition-all"
        >
          Download Report
        </a>
      </div>
    </GlassPanel>
  );
}
