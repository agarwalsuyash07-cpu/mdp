import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Reading } from "../../types";

interface Props {
  readings: Reading[];
  params?: Array<keyof Reading>;
}

const PARAM_CONFIG: Record<string, { color: string; label: string; yAxisId: string }> = {
  ph: { color: "#22D3EE", label: "pH", yAxisId: "left" },
  turbidity: { color: "#F59E0B", label: "Turbidity (NTU)", yAxisId: "right" },
  tds: { color: "#A78BFA", label: "TDS (ppm)", yAxisId: "right" },
  temperature: { color: "#FB923C", label: "Temp (°C)", yAxisId: "left" },
  wqi: { color: "#4ADE80", label: "WQI", yAxisId: "left" },
};

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass-panel p-3 text-xs font-mono min-w-[160px] border border-[rgba(34,211,238,0.2)]">
      <p className="text-slate-400 mb-2">{label}</p>
      {payload.map((p: any) => (
        <div key={p.dataKey} className="flex justify-between gap-4">
          <span style={{ color: p.color }}>{p.name}</span>
          <span className="text-slate-200">{Number(p.value).toFixed(3)}</span>
        </div>
      ))}
    </div>
  );
};

export function TimeSeriesChart({ readings, params = ["ph", "turbidity", "wqi"] }: Props) {
  const data = readings.slice(-120).map((r) => ({
    t: new Date(r.ts).toLocaleTimeString("en", { hour: "2-digit", minute: "2-digit", second: "2-digit" }),
    ...r,
  }));

  if (data.length === 0) {
    return (
      <div className="h-[220px] flex items-center justify-center text-xs text-slate-500">
        Waiting for readings...
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={data} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
        <XAxis
          dataKey="t"
          tick={{ fill: "#64748B", fontSize: 10 }}
          tickLine={false}
          axisLine={{ stroke: "rgba(255,255,255,0.1)" }}
          interval="preserveStartEnd"
        />
        <YAxis
          yAxisId="left"
          tick={{ fill: "#64748B", fontSize: 10 }}
          tickLine={false}
          axisLine={false}
          width={30}
        />
        <YAxis
          yAxisId="right"
          orientation="right"
          tick={{ fill: "#64748B", fontSize: 10 }}
          tickLine={false}
          axisLine={false}
          width={40}
        />
        <Tooltip content={<CustomTooltip />} />
        <Legend
          wrapperStyle={{ fontSize: 10, color: "#94A3B8" }}
          iconType="circle"
          iconSize={6}
        />
        {params.filter((p) => p in PARAM_CONFIG).map((param) => {
          const cfg = PARAM_CONFIG[param as string];
          return (
            <Line
              key={param}
              yAxisId={cfg.yAxisId}
              type="monotone"
              dataKey={param}
              name={cfg.label}
              stroke={cfg.color}
              dot={false}
              strokeWidth={1.5}
              isAnimationActive={false}
            />
          );
        })}
        <ReferenceLine yAxisId="left" y={80} stroke="rgba(74,222,128,0.3)" strokeDasharray="4 4" />
        <ReferenceLine yAxisId="left" y={50} stroke="rgba(245,158,11,0.3)" strokeDasharray="4 4" />
      </LineChart>
    </ResponsiveContainer>
  );
}
