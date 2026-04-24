import { create } from "zustand";
import type { AlertEvent, Reading, SimState, WQIResult } from "../types";

const MAX_READINGS = 300;
const MAX_ALERTS = 100;

interface AppState {
  readings: Reading[];
  latestReading: Reading | null;
  latestWQI: WQIResult | null;
  alerts: AlertEvent[];
  simState: SimState | null;
  connected: boolean;

  pushReading: (r: Reading) => void;
  setReadings: (readings: Reading[]) => void;
  pushAlert: (a: AlertEvent) => void;
  setSimState: (s: SimState) => void;
  setConnected: (v: boolean) => void;
  setLatestWQI: (r: WQIResult) => void;
}

export const useStore = create<AppState>((set) => ({
  readings: [],
  latestReading: null,
  latestWQI: null,
  alerts: [],
  simState: null,
  connected: false,

  pushReading: (r) =>
    set((state) => ({
      latestReading: r,
      readings: [...state.readings.slice(-(MAX_READINGS - 1)), r],
    })),

  setReadings: (readings) => {
    const trimmed = readings.slice(-MAX_READINGS);
    set({
      readings: trimmed,
      latestReading: trimmed.length ? trimmed[trimmed.length - 1] : null,
    });
  },

  pushAlert: (a) =>
    set((state) => ({
      alerts: [a, ...state.alerts.slice(0, MAX_ALERTS - 1)],
    })),

  setSimState: (s) => set({ simState: s }),
  setConnected: (v) => set({ connected: v }),
  setLatestWQI: (r) => set({ latestWQI: r }),
}));
