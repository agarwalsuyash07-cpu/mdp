import { useCallback, useEffect } from "react";
import { api } from "../api/client";
import { useStore } from "../state/store";
import type { SimState } from "../types";

export function useSimulationControls() {
  const { simState, setSimState } = useStore();

  const refresh = useCallback(async () => {
    try {
      const state = await api.get<SimState>("/sim/state");
      setSimState(state);
    } catch {}
  }, [setSimState]);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 3000);
    return () => clearInterval(id);
  }, [refresh]);

  const start = () => api.post("/sim/start", {}).then(refresh);
  const pause = () => api.post("/sim/pause", {}).then(refresh);
  const setScenario = (scenario: string) =>
    api.post("/sim/scenario", { scenario }).then(refresh);
  const setSpeed = (multiplier: number) =>
    api.post("/sim/speed", { multiplier }).then(refresh);
  const setOverride = (parameter: string, value: number | null) =>
    api.post("/sim/override", { parameter, value }).then(refresh);

  return { simState, start, pause, setScenario, setSpeed, setOverride };
}
