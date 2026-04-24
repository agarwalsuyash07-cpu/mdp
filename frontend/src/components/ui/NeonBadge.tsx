import { clsx } from "clsx";
import type { WQIClass } from "../../types";

interface Props {
  label: string;
  variant?: "safe" | "moderate" | "unsafe" | "info" | "warning" | "critical" | "cyan";
  size?: "sm" | "md";
}

const variantClass: Record<string, string> = {
  safe: "bg-[rgba(74,222,128,0.12)] text-[#4ADE80] border-[rgba(74,222,128,0.3)]",
  moderate: "bg-[rgba(245,158,11,0.12)] text-[#F59E0B] border-[rgba(245,158,11,0.3)]",
  unsafe: "bg-[rgba(244,63,94,0.12)] text-[#F43F5E] border-[rgba(244,63,94,0.3)]",
  info: "bg-[rgba(34,211,238,0.12)] text-[#22D3EE] border-[rgba(34,211,238,0.3)]",
  warning: "bg-[rgba(245,158,11,0.12)] text-[#F59E0B] border-[rgba(245,158,11,0.3)]",
  critical: "bg-[rgba(244,63,94,0.12)] text-[#F43F5E] border-[rgba(244,63,94,0.3)]",
  cyan: "bg-[rgba(34,211,238,0.12)] text-[#22D3EE] border-[rgba(34,211,238,0.3)]",
};

export function NeonBadge({ label, variant = "cyan", size = "sm" }: Props) {
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full border font-mono font-medium uppercase tracking-wider",
        size === "sm" ? "px-2 py-0.5 text-[10px]" : "px-3 py-1 text-xs",
        variantClass[variant]
      )}
    >
      {label}
    </span>
  );
}

export function classToVariant(cls: WQIClass): "safe" | "moderate" | "unsafe" {
  return cls.toLowerCase() as "safe" | "moderate" | "unsafe";
}
