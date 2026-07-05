"use client";
import { useQuery } from "@tanstack/react-query";
import { Loader2, Activity, AlertTriangle } from "lucide-react";
import { orgApi } from "@/lib/api";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

const SEVERITY_COLOR: Record<string, string> = {
  critical: "bg-red-100 text-red-700 border-red-200",
  high: "bg-orange-100 text-orange-700 border-orange-200",
  medium: "bg-yellow-100 text-yellow-700 border-yellow-200",
  low: "bg-green-100 text-green-700 border-green-200",
};

export default function WorkflowsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["workflows"],
    queryFn: () => orgApi.listWorkflows().then(r => r.data),
  });

  const workflows = data?.workflows || [];
  const chartData = [...workflows]
    .sort((a: { manual_step_pct: number }, b: { manual_step_pct: number }) => b.manual_step_pct - a.manual_step_pct)
    .slice(0, 10)
    .map((w: { name: string; manual_step_pct: number; avg_cycle_time_hours: number }) => ({
      name: w.name.length > 30 ? w.name.slice(0, 30) + "…" : w.name,
      manual: Math.round((w.manual_step_pct || 0) * 100),
      cycle_time: w.avg_cycle_time_hours,
    }));

  if (isLoading) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-8 h-8 animate-spin text-teal-600" />
    </div>
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Workflow Map</h1>
        <p className="text-sm text-gray-500 mt-0.5">
          {workflows.length} workflows modeled · Manual-step percentage and bottleneck analysis
        </p>
      </div>

      {/* Chart */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
        <h3 className="font-semibold text-gray-900 mb-4">Manual Step % by Workflow (Top 10)</h3>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={chartData} layout="vertical" margin={{ left: 16, right: 48 }}>
            <CartesianGrid strokeDasharray="3 3" horizontal={false} />
            <XAxis type="number" domain={[0, 100]} tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} />
            <YAxis type="category" dataKey="name" width={220} tick={{ fontSize: 10 }} />
            <Tooltip formatter={(v: number) => `${v}%`} />
            <Bar dataKey="manual" fill="#f59e0b" radius={[0, 3, 3, 0]} label={{ position: "right", fontSize: 10, formatter: (v: number) => `${v}%` }} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Workflow table */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
        <div className="px-5 py-3.5 border-b">
          <h3 className="font-semibold text-gray-900">All Workflows</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                <th className="px-5 py-3">Workflow</th>
                <th className="px-5 py-3">Type</th>
                <th className="px-5 py-3">Volume/Mo</th>
                <th className="px-5 py-3">Avg Cycle Time</th>
                <th className="px-5 py-3">Manual %</th>
                <th className="px-5 py-3">Tasks</th>
                <th className="px-5 py-3">Bottleneck</th>
                <th className="px-5 py-3">Criticality</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {workflows.map((w: {
                id: string; name: string; workflow_type: string;
                volume_per_month: number; avg_cycle_time_hours: number;
                manual_step_pct: number; task_count: number;
                bottleneck_severity: string; mission_criticality: string;
              }) => (
                <tr key={w.id} className="hover:bg-gray-50">
                  <td className="px-5 py-3.5 font-medium text-gray-900 text-sm">{w.name}</td>
                  <td className="px-5 py-3.5 text-sm text-gray-600 capitalize">{w.workflow_type}</td>
                  <td className="px-5 py-3.5 text-sm text-gray-700">{w.volume_per_month?.toLocaleString()}</td>
                  <td className="px-5 py-3.5 text-sm text-gray-700">{w.avg_cycle_time_hours}h</td>
                  <td className="px-5 py-3.5">
                    <span className={`text-sm font-bold ${(w.manual_step_pct || 0) > 0.6 ? "text-red-600" : "text-gray-700"}`}>
                      {((w.manual_step_pct || 0) * 100).toFixed(0)}%
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-sm text-gray-600">{w.task_count}</td>
                  <td className="px-5 py-3.5">
                    <span className={`text-xs font-bold px-2 py-0.5 rounded border uppercase ${SEVERITY_COLOR[w.bottleneck_severity] || ""}`}>
                      {w.bottleneck_severity}
                    </span>
                  </td>
                  <td className="px-5 py-3.5">
                    <span className={`text-xs font-bold px-2 py-0.5 rounded border uppercase ${SEVERITY_COLOR[w.mission_criticality] || ""}`}>
                      {w.mission_criticality}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
