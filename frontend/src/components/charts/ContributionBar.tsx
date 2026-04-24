import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { ContributionDetail } from "../../types";

interface Props {
  contributions: ContributionDetail[];
  mode?: "penalty" | "contribution";
}

const bandColor: Record<string, string> = {
  ideal: "#4ADE80",
  safe: "#F59E0B",
  unsafe: "#F43F5E",
};

const CustomTooltip = ({ active, payload }: any) => {
  if (!active || !payload?.length) return null;
  const d: ContributionDetail = payload[0].payload;
  return (
    <div className="glass-panel p-3 text-xs font-mono border border-[rgba(34,211,238,0.2)]">
      <p className="text-[#22D3EE] mb-1">{d.display_name}</p>
      <p className="text-slate-300">Value: {d.value.toFixed(3)} {d.unit}</p>
      <p className="text-slate-300">Normalized q: {d.q.toFixed(1)}</p>
      <p className="text-slate-300">Weight: {(d.weight * 100).toFixed(0)}%</p>
      <p className="text-slate-300">Band: {d.band}</p>
    </div>
  );
};

export function ContributionBar({ contributions, mode = "penalty" }: Props) {
  const data = contributions.map((c) => ({
    ...c,
    pct: mode === "penalty" ? c.penalty_pct : c.contribution_pct,
  }));

  if (data.length === 0) {
    return (
      <div className="h-[160px] flex items-center justify-center text-xs text-slate-500">
        No explainability data yet...
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={160}>
      <BarChart data={data} layout="vertical" margin={{ top: 0, right: 40, left: 0, bottom: 0 }}>
        <XAxis type="number" domain={[0, 100]} tick={{ fill: "#64748B", fontSize: 9 }} axisLine={false} tickLine={false} />
        <YAxis
          type="category"
          dataKey="display_name"
          tick={{ fill: "#94A3B8", fontSize: 10 }}
          tickLine={false}
          axisLine={false}
          width={80}
        />
        <Tooltip content={<CustomTooltip />} />
        <Bar dataKey="pct" radius={[0, 4, 4, 0]} isAnimationActive={false}>
          {data.map((entry, i) => (
            <Cell key={i} fill={bandColor[entry.band] ?? "#22D3EE"} fillOpacity={0.8} />
          ))}
          <LabelList
            dataKey="pct"
            position="right"
            style={{ fill: "#94A3B8", fontSize: 10, fontFamily: "monospace" }}
            formatter={(v: number) => `${v.toFixed(0)}%`}
          />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
