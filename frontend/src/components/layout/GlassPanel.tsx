import { clsx } from "clsx";
import type { ReactNode } from "react";

interface Props {
  title?: string;
  children: ReactNode;
  className?: string;
  accent?: "cyan" | "green" | "amber" | "rose";
}

const accentBorder: Record<string, string> = {
  cyan: "border-[rgba(34,211,238,0.2)]",
  green: "border-[rgba(74,222,128,0.2)]",
  amber: "border-[rgba(245,158,11,0.2)]",
  rose: "border-[rgba(244,63,94,0.2)]",
};

const accentTitle: Record<string, string> = {
  cyan: "text-[#22D3EE]",
  green: "text-[#4ADE80]",
  amber: "text-[#F59E0B]",
  rose: "text-[#F43F5E]",
};

export function GlassPanel({ title, children, className, accent = "cyan" }: Props) {
  return (
    <div
      className={clsx(
        "glass-panel p-4 flex flex-col gap-3 overflow-hidden",
        accentBorder[accent],
        className
      )}
    >
      {title && (
        <div className={clsx("label-xs tracking-widest", accentTitle[accent])}>
          {title}
        </div>
      )}
      {children}
    </div>
  );
}
