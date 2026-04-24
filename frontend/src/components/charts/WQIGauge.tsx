import { PolarAngleAxis, RadialBar, RadialBarChart, ResponsiveContainer } from "recharts";
import type { WQIClass } from "../../types";

interface Props {
  wqi: number;
  classification: WQIClass;
}

const classColor: Record<WQIClass, string> = {
  Safe: "#4ADE80",
  Moderate: "#F59E0B",
  Unsafe: "#F43F5E",
};

export function WQIGauge({ wqi, classification }: Props) {
  const color = classColor[classification];
  const data = [{ value: wqi, fill: color }];

  return (
    <div className="relative flex flex-col items-center">
      <ResponsiveContainer width="100%" height={180}>
        <RadialBarChart
          cx="50%"
          cy="100%"
          innerRadius="60%"
          outerRadius="100%"
          barSize={16}
          data={data}
          startAngle={180}
          endAngle={0}
        >
          <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
          <RadialBar
            dataKey="value"
            cornerRadius={8}
            background={{ fill: "rgba(255,255,255,0.05)" }}
          />
        </RadialBarChart>
      </ResponsiveContainer>

      <div className="absolute bottom-8 flex flex-col items-center">
        <span
          className="text-5xl font-mono font-bold"
          style={{ color, textShadow: `0 0 20px ${color}80` }}
        >
          {wqi.toFixed(1)}
        </span>
        <span
          className="text-xs font-mono uppercase tracking-widest mt-1"
          style={{ color }}
        >
          {classification}
        </span>
      </div>
    </div>
  );
}
