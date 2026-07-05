import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCurrency(value: number | null | undefined): string {
  if (value == null) return "—";
  if (value >= 1_000_000_000) return `$${(value / 1_000_000_000).toFixed(1)}B`;
  if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1_000) return `$${(value / 1_000).toFixed(0)}K`;
  return `$${value.toFixed(0)}`;
}

export function formatPct(value: number | null | undefined): string {
  if (value == null) return "—";
  return `${(value * 100).toFixed(0)}%`;
}

export function formatScore(value: number | null | undefined): string {
  if (value == null) return "—";
  return value.toFixed(3);
}

export function riskTierColor(tier: string): string {
  switch (tier?.toLowerCase()) {
    case "critical": return "bg-red-100 text-red-800 border-red-200";
    case "high": return "bg-orange-100 text-orange-800 border-orange-200";
    case "medium": return "bg-yellow-100 text-yellow-800 border-yellow-200";
    case "low": return "bg-green-100 text-green-800 border-green-200";
    default: return "bg-gray-100 text-gray-600 border-gray-200";
  }
}

export function riskTierBg(tier: string): string {
  switch (tier?.toLowerCase()) {
    case "critical": return "#dc2626";
    case "high": return "#ea580c";
    case "medium": return "#d97706";
    case "low": return "#16a34a";
    default: return "#6b7280";
  }
}

export function scoreToColor(score: number): string {
  if (score >= 0.75) return "#dc2626";
  if (score >= 0.55) return "#ea580c";
  if (score >= 0.35) return "#d97706";
  return "#16a34a";
}

export function readinessToColor(score: number): string {
  if (score >= 0.80) return "#16a34a";
  if (score >= 0.60) return "#d97706";
  return "#dc2626";
}
