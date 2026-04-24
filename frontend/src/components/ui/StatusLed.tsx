import { clsx } from "clsx";

interface Props {
  active: boolean;
  color?: "cyan" | "green" | "amber" | "rose";
  label?: string;
}

const colorClass: Record<string, string> = {
  cyan: "text-[#22D3EE]",
  green: "text-[#4ADE80]",
  amber: "text-[#F59E0B]",
  rose: "text-[#F43F5E]",
};

export function StatusLed({ active, color = "cyan", label }: Props) {
  return (
    <div className="flex items-center gap-2">
      <span
        className={clsx(
          "w-2 h-2 rounded-full",
          colorClass[color],
          active ? "animate-pulse_led" : "opacity-30",
          {
            "bg-[#22D3EE] shadow-[0_0_6px_2px_rgba(34,211,238,0.5)]": color === "cyan" && active,
            "bg-[#4ADE80] shadow-[0_0_6px_2px_rgba(74,222,128,0.5)]": color === "green" && active,
            "bg-[#F59E0B] shadow-[0_0_6px_2px_rgba(245,158,11,0.5)]": color === "amber" && active,
            "bg-[#F43F5E] shadow-[0_0_6px_2px_rgba(244,63,94,0.5)]": color === "rose" && active,
          }
        )}
      />
      {label && (
        <span className="text-xs text-slate-400 font-mono">{label}</span>
      )}
    </div>
  );
}
