import { cn } from "@/lib/utils";
import type { LucideIcon } from "lucide-react";

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: LucideIcon;
  trend?: { value: string; positive: boolean };
  color?: "blue" | "red" | "orange" | "green" | "purple" | "gray";
  className?: string;
}

const colorMap = {
  blue: { bg: "bg-blue-50", icon: "bg-blue-100 text-blue-700", value: "text-blue-900" },
  red: { bg: "bg-red-50", icon: "bg-red-100 text-red-700", value: "text-red-900" },
  orange: { bg: "bg-orange-50", icon: "bg-orange-100 text-orange-700", value: "text-orange-900" },
  green: { bg: "bg-green-50", icon: "bg-green-100 text-green-700", value: "text-green-900" },
  purple: { bg: "bg-purple-50", icon: "bg-purple-100 text-purple-700", value: "text-purple-900" },
  gray: { bg: "bg-gray-50", icon: "bg-gray-100 text-gray-700", value: "text-gray-900" },
};

export function MetricCard({ title, value, subtitle, icon: Icon, trend, color = "blue", className }: MetricCardProps) {
  const colors = colorMap[color];
  return (
    <div className={cn("bg-white rounded-lg border border-gray-200 p-5 shadow-sm", className)}>
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider truncate">{title}</p>
          <p className={cn("text-2xl font-bold mt-1 truncate", colors.value)}>{value}</p>
          {subtitle && <p className="text-xs text-gray-500 mt-1 truncate">{subtitle}</p>}
          {trend && (
            <div className={cn("flex items-center gap-1 mt-2 text-xs font-medium", trend.positive ? "text-green-600" : "text-red-600")}>
              <span>{trend.positive ? "▲" : "▼"}</span>
              <span>{trend.value}</span>
            </div>
          )}
        </div>
        {Icon && (
          <div className={cn("w-10 h-10 rounded-lg flex items-center justify-center shrink-0 ml-3", colors.icon)}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
    </div>
  );
}
