import { StatusLed } from "../ui/StatusLed";
import { useStore } from "../../state/store";

interface Props {
  children: React.ReactNode;
}

export function AppShell({ children }: Props) {
  const { connected, latestReading } = useStore();
  const wqi = latestReading?.wqi ?? 0;
  const cls = latestReading?.classification ?? "—";

  return (
    <div className="min-h-screen bg-[#0B0F14] text-slate-200">
      {/* Header */}
      <header className="border-b border-[rgba(34,211,238,0.1)] bg-[rgba(11,15,20,0.95)] backdrop-blur-glass sticky top-0 z-50">
        <div className="max-w-screen-2xl mx-auto px-4 py-3 flex items-center gap-4">
          {/* Logo */}
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-[rgba(34,211,238,0.15)] border border-[rgba(34,211,238,0.3)] flex items-center justify-center">
              <span className="text-[#22D3EE] text-sm font-bold font-mono">A</span>
            </div>
            <span className="text-[#22D3EE] font-bold text-lg tracking-tight" style={{ textShadow: "0 0 12px rgba(34,211,238,0.4)" }}>
              AquaLens
            </span>
          </div>

          <span className="text-slate-600 text-xs hidden sm:block font-mono">
            IoT Water Quality Monitoring System
          </span>

          <div className="ml-auto flex items-center gap-4">
            {latestReading && (
              <div className="hidden md:flex items-center gap-3 text-xs font-mono">
                <span className="text-slate-500">WQI</span>
                <span
                  className="font-bold"
                  style={{
                    color: cls === "Safe" ? "#4ADE80" : cls === "Moderate" ? "#F59E0B" : "#F43F5E",
                  }}
                >
                  {wqi.toFixed(1)}
                </span>
                <span className="text-slate-600">·</span>
                <span className="text-slate-400">{cls}</span>
              </div>
            )}
            <StatusLed active={connected} label={connected ? "Live" : "Offline"} />
          </div>
        </div>
      </header>

      {/* Main grid */}
      <main className="max-w-screen-2xl mx-auto p-4">{children}</main>
    </div>
  );
}
