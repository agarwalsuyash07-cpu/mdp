import { useStore } from "../../state/store";
import { GlassPanel } from "../layout/GlassPanel";
import { NeonBadge } from "../ui/NeonBadge";

const priorityLabel: Record<number, string> = { 1: "Critical", 2: "Medium", 3: "Low" };
const priorityVariant: Record<number, "unsafe" | "warning" | "info"> = {
  1: "unsafe", 2: "warning", 3: "info",
};

export function DecisionPanel() {
  const { latestWQI } = useStore();
  const actions = latestWQI?.actions ?? [];

  return (
    <GlassPanel title="Automated Decision Engine" className="h-full">
      {actions.length === 0 ? (
        <div className="flex flex-col items-center justify-center flex-1 gap-2">
          <div className="text-3xl">✓</div>
          <p className="text-[#4ADE80] text-sm font-mono">All Parameters Nominal</p>
          <p className="text-slate-500 text-xs">No purification actions required.</p>
        </div>
      ) : (
        <div className="flex flex-col gap-2 overflow-y-auto max-h-72">
          {actions.map((action, i) => (
            <div
              key={i}
              className="p-3 rounded-xl border border-[rgba(255,255,255,0.07)] bg-white/5 flex flex-col gap-2 animate-fade-in"
            >
              <div className="flex items-start justify-between gap-2">
                <span className="text-sm text-slate-100 font-semibold">{action.name}</span>
                <NeonBadge
                  label={priorityLabel[action.priority]}
                  variant={priorityVariant[action.priority]}
                />
              </div>
              <p className="text-xs text-slate-400 leading-relaxed">{action.description}</p>
              <div className="flex gap-3 text-[10px] font-mono text-slate-500">
                <span>Cost: ${action.est_cost_usd.toFixed(2)}/1kL</span>
                <span>Efficiency: {(action.est_efficiency * 100).toFixed(0)}%</span>
                <span className="text-[#22D3EE]">Score: {action.score.toFixed(1)}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </GlassPanel>
  );
}
