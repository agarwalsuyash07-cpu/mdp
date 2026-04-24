export type WQIClass = "Safe" | "Moderate" | "Unsafe";

export interface Reading {
  id?: number;
  ts: string;
  ph: number;
  turbidity: number;
  tds: number;
  temperature: number;
  wqi: number;
  classification: WQIClass;
  scenario: string;
  is_anomaly: boolean;
  tick?: number;
}

export interface ContributionDetail {
  parameter: string;
  display_name: string;
  unit: string;
  value: number;
  q: number;
  weight: number;
  contribution_pct: number;
  penalty_pct: number;
  band: "ideal" | "safe" | "unsafe";
}

export interface WQIExplanation {
  narrative: string;
  dominant_issue: string | null;
  contributions: ContributionDetail[];
}

export interface Action {
  name: string;
  description: string;
  priority: number;
  est_cost_usd: number;
  est_efficiency: number;
  score: number;
}

export interface WQIResult {
  wqi: number;
  classification: WQIClass;
  top_factors: string[];
  scores: Array<{
    name: string;
    value: number;
    q: number;
    weight: number;
    weighted_q: number;
    penalty: number;
    band: string;
  }>;
  explanation: WQIExplanation;
  actions: Action[];
}

export interface AlertEvent {
  id?: number;
  ts: string;
  severity: "info" | "warning" | "critical";
  rule_name: string;
  message: string;
  parameter: string | null;
  value: number | null;
  threshold: number | null;
  acknowledged: boolean;
}

export interface SimState {
  running: boolean;
  scenario: string;
  scenario_display: string;
  scenario_description: string;
  speed: number;
  tick_count: number;
  overrides: Record<string, number | null>;
  last_reading: Reading | null;
}

export interface Scenario {
  name: string;
  display_name: string;
  description: string;
}

export interface ForecastResult {
  points: number[];
  confidence_band: [number, number][];
  horizon: number;
  time_to_risk_steps: number | null;
  history_length: number;
  models_loaded: boolean;
}

export interface WhatIfSuggestion {
  parameter: string;
  from: number;
  to: number;
  delta: number;
}

export interface WhatIfResult {
  wqi: number;
  classification: WQIClass;
  narrative: string;
  contributions: ContributionDetail[];
  actions: Array<{ name: string; priority: number }>;
}
