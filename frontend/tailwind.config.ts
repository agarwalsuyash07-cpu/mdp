import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        base: "#0B0F14",
        panel: "rgba(255,255,255,0.04)",
        cyan: {
          DEFAULT: "#22D3EE",
          dim: "#164E63",
        },
        green: {
          neon: "#4ADE80",
        },
        amber: {
          neon: "#F59E0B",
        },
        rose: {
          neon: "#F43F5E",
        },
        slate: {
          850: "#0F172A",
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "Fira Mono", "monospace"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      backdropBlur: {
        glass: "14px",
      },
      boxShadow: {
        glass: "inset 0 0 0 1px rgba(34,211,238,0.15)",
        "glass-hover": "inset 0 0 0 1px rgba(34,211,238,0.4)",
        neon: "0 0 12px rgba(34,211,238,0.35)",
      },
      animation: {
        pulse_led: "pulse_led 2s ease-in-out infinite",
        "fade-in": "fadeIn 0.3s ease-out",
      },
      keyframes: {
        pulse_led: {
          "0%,100%": { opacity: "1", boxShadow: "0 0 6px 2px currentColor" },
          "50%": { opacity: "0.4", boxShadow: "0 0 2px 1px currentColor" },
        },
        fadeIn: {
          from: { opacity: "0", transform: "translateY(4px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
      },
    },
  },
  plugins: [],
} satisfies Config;
