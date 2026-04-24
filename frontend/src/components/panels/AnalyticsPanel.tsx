import { useState } from "react";
import { useStore } from "../../state/store";
import { GlassPanel } from "../layout/GlassPanel";
import { TimeSeriesChart } from "../charts/TimeSeriesChart";

const PARAM_GROUPS = [
  { label: "WQI + pH", params: ["wqi", "ph"] },
  { label: "Turbidity + TDS", params: ["turbidity", "tds"] },
  { label: "All Parameters", params: ["ph", "turbidity", "tds", "temperature", "wqi"] },
  { label: "WQI Trend", params: ["wqi"] },
];

export function AnalyticsPanel() {
  const { readings } = useStore();
  const [group, setGroup] = useState(0);

  return (
    <GlassPanel title="Analytics" className="h-full">
      <div className="flex flex-wrap gap-1.5">
        {PARAM_GROUPS.map((g, i) => (
          <button
            key={g.label}
            onClick={() => setGroup(i)}
            className={`px-2.5 py-0.5 rounded-full text-[10px] font-mono border transition-all ${
              group === i
                ? "border-[#22D3EE] text-[#22D3EE] bg-[rgba(34,211,238,0.1)]"
                : "border-slate-700 text-slate-500 hover:border-slate-500"
            }`}
          >
            {g.label}
          </button>
        ))}
      </div>

      <TimeSeriesChart readings={readings} params={PARAM_GROUPS[group].params as any} />

      <div className="grid grid-cols-4 gap-2 text-center">
        {readings.length > 0 && (
          <>
            {[
              { label: "Readings", val: readings.length, color: "#22D3EE" },
              {
                label: "Avg WQI",
                val: (readings.reduce((s, r) => s + r.wqi, 0) / readings.length).toFixed(1),
                color: "#4ADE80",
              },
              {
                label: "Anomalies",
                val: readings.filter((r) => r.is_anomaly).length,
                color: "#F43F5E",
              },
              {
                label: "Unsafe %",
                val: `${((readings.filter((r) => r.classification === "Unsafe").length / readings.length) * 100).toFixed(0)}%`,
                color: "#F59E0B",
              },
            ].map((stat) => (
              <div key={stat.label} className="p-2 rounded-lg bg-white/5">
                <div className="text-sm font-mono font-bold" style={{ color: stat.color }}>
                  {stat.val}
                </div>
                <div className="label-xs mt-0.5">{stat.label}</div>
              </div>
            ))}
          </>
        )}
      </div>
    </GlassPanel>
  );
}
