import { useEffect, useState } from "react";
import { useStore } from "../../state/store";
import { useWhatIf } from "../../hooks/useWhatIf";
import { GlassPanel } from "../layout/GlassPanel";
import { Slider } from "../ui/Slider";
import { NeonBadge, classToVariant } from "../ui/NeonBadge";
import { ContributionBar } from "../charts/ContributionBar";
import type { WQIClass } from "../../types";

export function WhatIfPanel() {
  const { latestReading } = useStore();
  const initial = {
    ph: latestReading?.ph ?? 7.0,
    turbidity: latestReading?.turbidity ?? 1.0,
    tds: latestReading?.tds ?? 200,
    temperature: latestReading?.temperature ?? 20,
  };

  const { params, result, suggestions, loading, compute, suggest } = useWhatIf(initial);
  const [localParams, setLocalParams] = useState(initial);
  const [showSuggestions, setShowSuggestions] = useState(false);

  useEffect(() => {
    compute(localParams);
  }, [localParams]);

  const handleChange = (key: keyof typeof localParams, val: number) => {
    const next = { ...localParams, [key]: val };
    setLocalParams(next);
  };

  const handleSuggest = async () => {
    await suggest(localParams);
    setShowSuggestions(true);
  };

  const sliders = [
    { key: "ph" as const, label: "pH", unit: "pH", min: 4, max: 11, step: 0.1, color: "#22D3EE" },
    { key: "turbidity" as const, label: "Turbidity", unit: "NTU", min: 0, max: 30, step: 0.1, color: "#F59E0B" },
    { key: "tds" as const, label: "TDS", unit: "ppm", min: 0, max: 1000, step: 5, color: "#A78BFA" },
    { key: "temperature" as const, label: "Temperature", unit: "°C", min: 0, max: 45, step: 0.5, color: "#FB923C" },
  ];

  return (
    <GlassPanel title="What-If Simulator" className="h-full overflow-y-auto">
      <div className="flex flex-col gap-3">
        {sliders.map((s) => (
          <Slider
            key={s.key}
            label={s.label}
            unit={s.unit}
            min={s.min}
            max={s.max}
            step={s.step}
            value={localParams[s.key]}
            onChange={(v) => handleChange(s.key, v)}
            color={s.color}
          />
        ))}
      </div>

      {result && (
        <div className="p-3 rounded-xl bg-white/5 border border-[rgba(34,211,238,0.1)] flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400">Projected WQI</span>
            <NeonBadge label={result.classification} variant={classToVariant(result.classification as WQIClass)} size="md" />
          </div>
          <div className="text-3xl font-mono font-bold" style={{
            color: result.classification === "Safe" ? "#4ADE80" : result.classification === "Moderate" ? "#F59E0B" : "#F43F5E",
          }}>
            {result.wqi.toFixed(1)}
          </div>
          <p className="text-[10px] text-slate-500 leading-relaxed">{result.narrative}</p>
          <ContributionBar contributions={result.contributions} mode="penalty" />
        </div>
      )}

      <button
        onClick={handleSuggest}
        disabled={loading}
        className="w-full py-2 rounded-full text-xs font-mono border border-[#22D3EE] text-[#22D3EE] hover:bg-[rgba(34,211,238,0.08)] transition-all disabled:opacity-40"
      >
        {loading ? "Computing..." : "Suggest Optimal Adjustments"}
      </button>

      {showSuggestions && suggestions.length > 0 && (
        <div className="flex flex-col gap-2">
          <span className="label-xs">Suggested Adjustments</span>
          {suggestions.map((s, i) => (
            <div key={i} className="flex items-center justify-between p-2 rounded-lg bg-white/5 text-xs font-mono">
              <span className="text-slate-300 capitalize">{s.parameter}</span>
              <div className="flex items-center gap-2">
                <span className="text-slate-500">{s.from.toFixed(2)}</span>
                <span className="text-[#22D3EE]">→</span>
                <span className="text-slate-200">{s.to.toFixed(2)}</span>
                <span style={{ color: s.delta < 0 ? "#4ADE80" : "#F43F5E" }}>
                  ({s.delta > 0 ? "+" : ""}{s.delta.toFixed(2)})
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {showSuggestions && suggestions.length === 0 && (
        <p className="text-xs text-[#4ADE80]">Already optimal — no adjustments needed.</p>
      )}
    </GlassPanel>
  );
}
