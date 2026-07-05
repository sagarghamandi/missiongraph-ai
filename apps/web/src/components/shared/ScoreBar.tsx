import { cn, scoreToColor } from "@/lib/utils";

interface ScoreBarProps {
  label: string;
  score: number;
  weight?: string;
  className?: string;
}

export function ScoreBar({ label, score, weight, className }: ScoreBarProps) {
  const pct = Math.round(score * 100);
  const color = scoreToColor(score);
  return (
    <div className={cn("space-y-1", className)}>
      <div className="flex justify-between items-center text-xs">
        <span className="text-gray-600 font-medium">{label}</span>
        <div className="flex items-center gap-2">
          {weight && <span className="text-gray-400">{weight}</span>}
          <span className="font-bold" style={{ color }}>{pct}%</span>
        </div>
      </div>
      <div className="risk-bar">
        <div
          className="risk-bar-fill"
          style={{ width: `${pct}%`, backgroundColor: color }}
        />
      </div>
    </div>
  );
}
