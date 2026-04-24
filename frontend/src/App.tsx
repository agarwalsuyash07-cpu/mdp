import { AppShell } from "./components/layout/AppShell";
import { LiveMonitoringPanel } from "./components/panels/LiveMonitoringPanel";
import { ControlPanel } from "./components/panels/ControlPanel";
import { AnalyticsPanel } from "./components/panels/AnalyticsPanel";
import { ExplainabilityPanel } from "./components/panels/ExplainabilityPanel";
import { PredictionPanel } from "./components/panels/PredictionPanel";
import { DecisionPanel } from "./components/panels/DecisionPanel";
import { WhatIfPanel } from "./components/panels/WhatIfPanel";
import { AlertPanel } from "./components/panels/AlertPanel";
import { useLiveStream } from "./hooks/useLiveStream";

export default function App() {
  useLiveStream();

  return (
    <AppShell>
      <div className="grid gap-3" style={{
        display: "grid",
        gridTemplateColumns: "repeat(12, 1fr)",
        gridTemplateRows: "auto",
        gap: "12px",
      }}>
        {/* Row 1: Live Monitor (3 cols) + Control (3 cols) + Analytics (6 cols) */}
        <div style={{ gridColumn: "span 3" }} className="min-h-[480px]">
          <LiveMonitoringPanel />
        </div>
        <div style={{ gridColumn: "span 3" }} className="min-h-[480px]">
          <ControlPanel />
        </div>
        <div style={{ gridColumn: "span 6" }} className="min-h-[480px]">
          <AnalyticsPanel />
        </div>

        {/* Row 2: Explainability (3) + Prediction (5) + Decision (4) */}
        <div style={{ gridColumn: "span 3" }} className="min-h-[420px]">
          <ExplainabilityPanel />
        </div>
        <div style={{ gridColumn: "span 5" }} className="min-h-[420px]">
          <PredictionPanel />
        </div>
        <div style={{ gridColumn: "span 4" }} className="min-h-[420px]">
          <DecisionPanel />
        </div>

        {/* Row 3: What-If (5) + Alerts (7) */}
        <div style={{ gridColumn: "span 5" }} className="min-h-[380px]">
          <WhatIfPanel />
        </div>
        <div style={{ gridColumn: "span 7" }} className="min-h-[380px]">
          <AlertPanel />
        </div>
      </div>
    </AppShell>
  );
}
