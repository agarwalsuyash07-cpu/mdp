import { useStore } from "../../state/store";
import { GlassPanel } from "../layout/GlassPanel";
import { ContributionBar } from "../charts/ContributionBar";
import { useState } from "react";

export function ExplainabilityPanel() {
  const { latestWQI } = useStore();
  const [mode, setMode] = useState<"penalty" | "contribution">("penalty");

  if (!latestWQI) {
    return (
      <GlassPanel title="Explainability" className="h-full">
        <p className="text-slate-500 text-xs">Awaiting data...</p>
      </GlassPanel>
    );
  }

  const { explanation } = latestWQI;

  return (
    <GlassPanel title="Explainability" className="h-full">
      <div className="p-3 rounded-lg bg-[rgba(34,211,238,0.05)] border border-[rgba(34,211,238,0.15)]">
        <p className="text-xs text-slate-200 leading-relaxed font-sans">
          {explanation.narrative}
        </p>
      </div>

      <div className="flex gap-1.5">
        {(["penalty", "contribution"] as const).map((m) => (
          <button
            key={m}
            onClick={() => setMode(m)}
            className={`px-2.5 py-0.5 rounded-full text-[10px] font-mono border transition-all ${
              mode === m
                ? "border-[#22D3EE] text-[#22D3EE] bg-[rgba(34,211,238,0.1)]"
                : "border-slate-700 text-slate-500"
            }`}
          >
            {m === "penalty" ? "Penalty Share" : "WQI Contribution"}
          </button>
        ))}
      </div>

      <ContributionBar contributions={explanation.contributions} mode={mode} />

      <div className="grid grid-cols-2 gap-2 text-xs">
        {explanation.contributions.map((c) => (
          <div key={c.parameter} className="flex items-center gap-2 p-2 rounded-lg bg-white/5">
            <div
              className="w-2 h-2 rounded-full flex-shrink-0"
              style={{
                backgroundColor:
                  c.band === "ideal" ? "#4ADE80" : c.band === "safe" ? "#F59E0B" : "#F43F5E",
              }}
            />
            <div className="flex-1 min-w-0">
              <div className="text-slate-300 truncate">{c.display_name}</div>
              <div className="font-mono text-[10px] text-slate-500">
                {c.value.toFixed(3)} {c.unit} · q={c.q.toFixed(0)}
              </div>
            </div>
          </div>
        ))}
      </div>
    </GlassPanel>
  );
}
