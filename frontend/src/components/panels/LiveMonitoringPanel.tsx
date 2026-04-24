import { GlassPanel } from "../layout/GlassPanel";
import { NeonBadge, classToVariant } from "../ui/NeonBadge";
import { StatusLed } from "../ui/StatusLed";
import { WQIGauge } from "../charts/WQIGauge";
import { useStore } from "../../state/store";

interface Metric {
  label: string;
  key: "ph" | "turbidity" | "tds" | "temperature";
  unit: string;
  decimals: number;
  color: string;
}

const METRICS: Metric[] = [
  { label: "pH", key: "ph", unit: "pH", decimals: 3, color: "#22D3EE" },
  { label: "Turbidity", key: "turbidity", unit: "NTU", decimals: 3, color: "#F59E0B" },
  { label: "TDS", key: "tds", unit: "ppm", decimals: 1, color: "#A78BFA" },
  { label: "Temperature", key: "temperature", unit: "°C", decimals: 2, color: "#FB923C" },
];

export function LiveMonitoringPanel() {
  const { latestReading, latestWQI, connected } = useStore();

  const cls = latestReading?.classification ?? "Moderate";
  const wqi = latestReading?.wqi ?? 0;

  return (
    <GlassPanel title="Live Monitoring" className="h-full">
      <div className="flex items-center justify-between">
        <StatusLed active={connected} label={connected ? "LIVE" : "OFFLINE"} />
        {latestReading && (
          <NeonBadge
            label={cls}
            variant={classToVariant(cls as any)}
            size="md"
          />
        )}
      </div>

      <WQIGauge
        wqi={wqi}
        classification={(cls as any) ?? "Moderate"}
      />

      <div className="grid grid-cols-2 gap-3 mt-2">
        {METRICS.map((m) => {
          const val = latestReading?.[m.key] ?? 0;
          return (
            <div key={m.key} className="flex flex-col gap-0.5 p-2 rounded-lg bg-white/5">
              <span className="label-xs">{m.label}</span>
              <div className="flex items-baseline gap-1">
                <span
                  className="text-2xl font-mono font-bold"
                  style={{ color: m.color }}
                >
                  {val.toFixed(m.decimals)}
                </span>
                <span className="text-xs text-slate-500">{m.unit}</span>
              </div>
              {latestWQI && (
                <div className="flex items-center gap-1 mt-0.5">
                  {latestWQI.scores.find((s) => s.name === m.key) && (() => {
                    const score = latestWQI.scores.find((s) => s.name === m.key)!;
                    const bandColors: Record<string, string> = { ideal: "#4ADE80", safe: "#F59E0B", unsafe: "#F43F5E" };
                    return (
                      <span
                        className="text-[9px] font-mono uppercase"
                        style={{ color: bandColors[score.band] ?? "#64748B" }}
                      >
                        q={score.q.toFixed(0)} · {score.band}
                      </span>
                    );
                  })()}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {latestReading?.is_anomaly && (
        <div className="text-[10px] font-mono text-[#F43F5E] bg-[rgba(244,63,94,0.1)] rounded px-2 py-1 border border-[rgba(244,63,94,0.3)]">
          ⚠ ANOMALY DETECTED IN CURRENT READING
        </div>
      )}
    </GlassPanel>
  );
}
