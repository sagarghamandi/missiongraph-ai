import { cn, riskTierColor } from "@/lib/utils";

interface RiskBadgeProps {
  tier: string;
  className?: string;
}

export function RiskBadge({ tier, className }: RiskBadgeProps) {
  return (
    <span className={cn(
      "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold border uppercase tracking-wider",
      riskTierColor(tier),
      className
    )}>
      {tier || "—"}
    </span>
  );
}
