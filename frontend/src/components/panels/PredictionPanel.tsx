import { useEffect, useState } from "react";
import { api } from "../../api/client";
import { GlassPanel } from "../layout/GlassPanel";
import { RiskTimeline } from "../charts/RiskTimeline";
import { NeonBadge } from "../ui/NeonBadge";
import type { ForecastResult } from "../../types";

export function PredictionPanel() {
  const [forecast, setForecast] = useState<ForecastResult | null>(null);
  const [horizon, setHorizon] = useState(20);
  const [loading, setLoading] = useState(false);

  const refresh = async () => {
    setLoading(true);
    try {
      const r = await api.get<ForecastResult>(`/predict/wqi?horizon=${horizon}`);
      setForecast(r);
    } catch {}
    setLoading(false);
  };

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 5000);
    return () => clearInterval(id);
  }, [horizon]);

  const ttr = forecast?.time_to_risk_steps;

  return (
    <GlassPanel title="AI Prediction" className="h-full">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          {!forecast?.models_loaded && (
            <NeonBadge label="Fallback" variant="warning" />
          )}
          {forecast?.models_loaded && (
            <NeonBadge label="ML Active" variant="safe" />
          )}
        </div>
        <div className="flex items-center gap-2">
          <span className="label-xs">Horizon</span>
          <select
            value={horizon}
            onChange={(e) => setHorizon(Number(e.target.value))}
            className="bg-transparent border border-slate-700 text-xs text-slate-300 rounded px-2 py-0.5 font-mono"
          >
            {[10, 20, 30, 60].map((h) => (
              <option key={h} value={h}>{h} steps</option>
            ))}
          </select>
        </div>
      </div>

      {forecast ? (
        <>
          <div className="grid grid-cols-3 gap-2">
            <div className="p-2 rounded-lg bg-white/5 text-center">
              <div className="text-xs font-mono font-bold" style={{ color: ttr ? "#F59E0B" : "#4ADE80" }}>
                {ttr ? `t+${ttr}` : "—"}
              </div>
              <div className="label-xs">Time to Risk</div>
            </div>
            <div className="p-2 rounded-lg bg-white/5 text-center">
              <div className="text-xs font-mono font-bold text-[#22D3EE]">
                {forecast.points[0]?.toFixed(1)}
              </div>
              <div className="label-xs">Next WQI</div>
            </div>
            <div className="p-2 rounded-lg bg-white/5 text-center">
              <div className="text-xs font-mono font-bold text-[#A78BFA]">
                {forecast.history_length}
              </div>
              <div className="label-xs">History Pts</div>
            </div>
          </div>

          <RiskTimeline forecast={forecast} />
        </>
      ) : (
        <div className="flex items-center justify-center flex-1">
          <span className="text-slate-500 text-xs">
            {loading ? "Loading forecast..." : "No data"}
          </span>
        </div>
      )}
    </GlassPanel>
  );
}
