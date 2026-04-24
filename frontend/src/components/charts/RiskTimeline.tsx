import {
  Area,
  AreaChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { ForecastResult } from "../../types";

interface Props {
  forecast: ForecastResult;
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass-panel p-2 text-xs font-mono border border-[rgba(34,211,238,0.2)]">
      <p className="text-slate-400">t+{label}</p>
      <p className="text-[#22D3EE]">WQI: {Number(payload[0].value).toFixed(1)}</p>
    </div>
  );
};

export function RiskTimeline({ forecast }: Props) {
  const data = forecast.points.map((wqi, i) => ({
    step: i + 1,
    wqi,
    low: forecast.confidence_band[i]?.[0] ?? wqi - 5,
    high: forecast.confidence_band[i]?.[1] ?? wqi + 5,
  }));

  const ttr = forecast.time_to_risk_steps;

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-3 text-xs font-mono">
        {ttr ? (
          <span className="text-[#F59E0B]">
            Time to risk: <strong>t+{ttr}</strong> steps
          </span>
        ) : (
          <span className="text-[#4ADE80]">No risk within forecast window</span>
        )}
        {!forecast.models_loaded && (
          <span className="text-slate-500">(models not loaded — fallback forecast)</span>
        )}
      </div>
      <ResponsiveContainer width="100%" height={160}>
        <AreaChart data={data} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="wqiGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#22D3EE" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#22D3EE" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
          <XAxis dataKey="step" tick={{ fill: "#64748B", fontSize: 9 }} tickLine={false} axisLine={false} label={{ value: "steps ahead", position: "insideBottomRight", offset: -4, fill: "#64748B", fontSize: 9 }} />
          <YAxis domain={[0, 100]} tick={{ fill: "#64748B", fontSize: 9 }} tickLine={false} axisLine={false} width={24} />
          <Tooltip content={<CustomTooltip />} />
          <ReferenceLine y={80} stroke="rgba(74,222,128,0.4)" strokeDasharray="4 4" label={{ value: "Safe", fill: "#4ADE80", fontSize: 9 }} />
          <ReferenceLine y={50} stroke="rgba(245,158,11,0.4)" strokeDasharray="4 4" label={{ value: "Moderate", fill: "#F59E0B", fontSize: 9 }} />
          {ttr && <ReferenceLine x={ttr} stroke="rgba(244,63,94,0.6)" strokeDasharray="4 4" />}
          <Area type="monotone" dataKey="wqi" stroke="#22D3EE" strokeWidth={2} fill="url(#wqiGrad)" dot={false} isAnimationActive={false} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
