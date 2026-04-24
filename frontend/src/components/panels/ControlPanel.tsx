import { useEffect, useState } from "react";
import { api } from "../../api/client";
import { GlassPanel } from "../layout/GlassPanel";
import { NeonBadge } from "../ui/NeonBadge";
import { Slider } from "../ui/Slider";
import { Toggle } from "../ui/Toggle";
import { useSimulationControls } from "../../hooks/useSimulationControls";
import type { Scenario } from "../../types";

export function ControlPanel() {
  const { simState, start, pause, setScenario, setSpeed, setOverride } = useSimulationControls();
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [overrides, setLocalOverrides] = useState<Record<string, number | null>>({
    ph: null, turbidity: null, tds: null, temperature: null,
  });

  useEffect(() => {
    api.get<Scenario[]>("/sim/scenarios").then(setScenarios).catch(() => {});
  }, []);

  const handleOverrideToggle = (param: string, enabled: boolean) => {
    const defaults: Record<string, number> = { ph: 7.0, turbidity: 1.0, tds: 200, temperature: 20 };
    const val = enabled ? defaults[param] : null;
    setLocalOverrides((prev) => ({ ...prev, [param]: val }));
    setOverride(param, val);
  };

  const handleOverrideValue = (param: string, val: number) => {
    setLocalOverrides((prev) => ({ ...prev, [param]: val }));
    setOverride(param, val);
  };

  const paramConfig = [
    { key: "ph", label: "pH", unit: "pH", min: 4, max: 11, step: 0.1, color: "#22D3EE" },
    { key: "turbidity", label: "Turbidity", unit: "NTU", min: 0, max: 30, step: 0.1, color: "#F59E0B" },
    { key: "tds", label: "TDS", unit: "ppm", min: 0, max: 1000, step: 1, color: "#A78BFA" },
    { key: "temperature", label: "Temperature", unit: "°C", min: 0, max: 45, step: 0.5, color: "#FB923C" },
  ];

  return (
    <GlassPanel title="Simulation Control" className="h-full overflow-y-auto">
      <div className="flex items-center gap-2">
        <button
          onClick={simState?.running ? pause : start}
          className={`px-4 py-1.5 rounded-full text-xs font-mono font-bold border transition-all ${
            simState?.running
              ? "border-[#F43F5E] text-[#F43F5E] hover:bg-[rgba(244,63,94,0.1)]"
              : "border-[#4ADE80] text-[#4ADE80] hover:bg-[rgba(74,222,128,0.1)]"
          }`}
        >
          {simState?.running ? "⏸ Pause" : "▶ Start"}
        </button>
        <NeonBadge
          label={simState?.running ? "Running" : "Paused"}
          variant={simState?.running ? "safe" : "warning"}
        />
      </div>

      <div className="flex flex-col gap-1">
        <span className="label-xs">Scenario</span>
        <div className="flex flex-wrap gap-1.5">
          {scenarios.map((sc) => (
            <button
              key={sc.name}
              onClick={() => setScenario(sc.name)}
              className={`px-3 py-1 rounded-full text-[10px] font-mono border transition-all ${
                simState?.scenario === sc.name
                  ? "border-[#22D3EE] text-[#22D3EE] bg-[rgba(34,211,238,0.1)]"
                  : "border-slate-700 text-slate-400 hover:border-slate-500"
              }`}
            >
              {sc.display_name}
            </button>
          ))}
        </div>
        {simState?.scenario_description && (
          <p className="text-[10px] text-slate-500 mt-1">{simState.scenario_description}</p>
        )}
      </div>

      <div className="flex flex-col gap-1">
        <span className="label-xs">Speed: {simState?.speed?.toFixed(1)}×</span>
        <Slider
          label="Simulation Speed"
          unit="×"
          min={0.25}
          max={8}
          step={0.25}
          value={simState?.speed ?? 1}
          onChange={setSpeed}
          color="#22D3EE"
        />
      </div>

      <div className="flex flex-col gap-3 mt-1">
        <span className="label-xs">Manual Overrides</span>
        {paramConfig.map((p) => {
          const isActive = overrides[p.key] !== null;
          return (
            <div key={p.key} className="flex flex-col gap-1.5 p-2 rounded-lg bg-white/5">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-300">{p.label}</span>
                <Toggle
                  checked={isActive}
                  onChange={(v) => handleOverrideToggle(p.key, v)}
                  label={isActive ? "pinned" : "free"}
                />
              </div>
              {isActive && (
                <Slider
                  label=""
                  unit={p.unit}
                  min={p.min}
                  max={p.max}
                  step={p.step}
                  value={overrides[p.key] ?? 0}
                  onChange={(v) => handleOverrideValue(p.key, v)}
                  color={p.color}
                />
              )}
            </div>
          );
        })}
      </div>
    </GlassPanel>
  );
}
