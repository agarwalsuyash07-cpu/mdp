import { clsx } from "clsx";

interface Props {
  checked: boolean;
  onChange: (v: boolean) => void;
  label?: string;
}

export function Toggle({ checked, onChange, label }: Props) {
  return (
    <label className="flex items-center gap-2 cursor-pointer select-none">
      <div
        onClick={() => onChange(!checked)}
        className={clsx(
          "relative w-10 h-5 rounded-full transition-colors duration-200",
          checked ? "bg-[rgba(34,211,238,0.3)]" : "bg-slate-700"
        )}
      >
        <span
          className={clsx(
            "absolute top-0.5 w-4 h-4 rounded-full transition-transform duration-200",
            checked
              ? "bg-[#22D3EE] translate-x-5"
              : "bg-slate-500 translate-x-0.5"
          )}
        />
      </div>
      {label && <span className="text-xs text-slate-300">{label}</span>}
    </label>
  );
}
