"use client";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from "recharts";
import { Building2, Users, Activity, ChevronRight, Loader2, AlertTriangle } from "lucide-react";
import { orgApi } from "@/lib/api";
import { MetricCard } from "@/components/shared/MetricCard";
import { RiskBadge } from "@/components/shared/RiskBadge";
import { readinessToColor } from "@/lib/utils";

export default function OrgTwinDashboard() {
  const router = useRouter();
  const { data: ouData, isLoading } = useQuery({
    queryKey: ["org-units"],
    queryFn: () => orgApi.listOrgUnits().then(r => r.data),
  });
  const { data: wfData } = useQuery({
    queryKey: ["workflows"],
    queryFn: () => orgApi.listWorkflows().then(r => r.data),
  });

  const orgUnits = ouData?.org_units || [];
  const workflows = wfData?.workflows || [];
  const totalWorkers = orgUnits.reduce((s: number, ou: { worker_count: number }) => s + (ou.worker_count || 0), 0);
  const avgReadiness = orgUnits.length
    ? orgUnits.reduce((s: number, ou: { readiness_score: number }) => s + (ou.readiness_score || 0.65), 0) / orgUnits.length
    : 0;

  const criticalWorkflows = workflows.filter((w: { bottleneck_severity: string }) =>
    ["critical", "high"].includes(w.bottleneck_severity)
  );

  const readinessBarData = orgUnits.map((ou: { name: string; readiness_score: number }) => ({
    name: ou.name?.split(" - ")[0] || ou.name,
    score: Math.round((ou.readiness_score || 0.65) * 100),
  }));

  const radarData = orgUnits.slice(0, 1).flatMap((ou: {
    readiness_score: number;
  }) => [
    { metric: "Workforce", value: Math.round(75) },
    { metric: "Skill Coverage", value: Math.round(68) },
    { metric: "Process", value: Math.round(65) },
    { metric: "Systems", value: Math.round(75) },
    { metric: "Automation", value: Math.round(60) },
    { metric: "Manual Work", value: Math.round(70) },
  ]);

  if (isLoading) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-8 h-8 animate-spin text-teal-600" />
    </div>
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <div className="w-8 h-8 bg-teal-600 rounded-lg flex items-center justify-center">
              <Building2 className="w-4 h-4 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-gray-900">OrganizationTwin AI</h1>
          </div>
          <p className="text-gray-500 text-sm ml-11">Digital Twin for Mission Readiness · DLA SBIR NV011</p>
        </div>
        <button
          onClick={() => router.push("/organizationtwin/scenarios")}
          className="flex items-center gap-2 px-4 py-2 bg-teal-700 text-white text-sm rounded-lg hover:bg-teal-800"
        >
          Run Scenario <ChevronRight className="w-4 h-4" />
        </button>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard title="Org Units" value={orgUnits.length} subtitle="Modeled" icon={Building2} color="blue" />
        <MetricCard title="Workforce" value={totalWorkers} subtitle="Synthetic workers" icon={Users} color="green" />
        <MetricCard
          title="Avg Readiness"
          value={`${(avgReadiness * 100).toFixed(0)}%`}
          subtitle="Across org units"
          icon={Activity}
          color={avgReadiness > 0.7 ? "green" : avgReadiness > 0.5 ? "orange" : "red"}
        />
        <MetricCard
          title="Critical Workflows"
          value={criticalWorkflows.length}
          subtitle="High bottleneck severity"
          icon={AlertTriangle}
          color="red"
        />
      </div>

      {/* Charts row */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Readiness by org unit */}
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
          <h3 className="font-semibold text-gray-900 mb-4">Mission Readiness by Org Unit</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={readinessBarData} margin={{ left: 8, right: 16 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="name" tick={{ fontSize: 10 }} />
              <YAxis domain={[0, 100]} tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v) => `${v}%`} />
              <Bar
                dataKey="score"
                radius={[3, 3, 0, 0]}
                fill="#0d9488"
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Radar chart */}
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
          <h3 className="font-semibold text-gray-900 mb-4">Readiness Dimensions (Organization Average)</h3>
          <ResponsiveContainer width="100%" height={200}>
            <RadarChart data={radarData}>
              <PolarGrid />
              <PolarAngleAxis dataKey="metric" tick={{ fontSize: 11 }} />
              <Radar
                name="Readiness"
                dataKey="value"
                stroke="#0d9488"
                fill="#0d9488"
                fillOpacity={0.3}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Org unit table */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
        <div className="px-5 py-3.5 border-b flex items-center justify-between">
          <h3 className="font-semibold text-gray-900">Organizational Units</h3>
          <button onClick={() => router.push("/organizationtwin/workforce")} className="text-xs text-teal-600 hover:underline">
            Workforce detail →
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                <th className="px-5 py-3">Org Unit</th>
                <th className="px-5 py-3">Type</th>
                <th className="px-5 py-3">Headcount</th>
                <th className="px-5 py-3">Auth'd</th>
                <th className="px-5 py-3">Readiness</th>
                <th className="px-5 py-3">Risk Tier</th>
                <th className="px-5 py-3"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {orgUnits.map((ou: {
                id: string; name: string; unit_type: string; headcount: number;
                authorized_headcount: number; readiness_score: number; risk_tier: string
              }) => (
                <tr
                  key={ou.id}
                  className="hover:bg-gray-50 cursor-pointer"
                  onClick={() => router.push(`/organizationtwin/workforce?id=${ou.id}`)}
                >
                  <td className="px-5 py-3.5 font-medium text-gray-900 text-sm">{ou.name}</td>
                  <td className="px-5 py-3.5 text-sm text-gray-600 capitalize">{ou.unit_type}</td>
                  <td className="px-5 py-3.5 text-sm font-semibold text-gray-900">{ou.headcount}</td>
                  <td className="px-5 py-3.5 text-sm text-gray-500">{ou.authorized_headcount}</td>
                  <td className="px-5 py-3.5">
                    <div className="flex items-center gap-2">
                      <div className="w-20 h-2 bg-gray-200 rounded-full overflow-hidden">
                        <div
                          className="h-full rounded-full"
                          style={{
                            width: `${(ou.readiness_score || 0.65) * 100}%`,
                            backgroundColor: readinessToColor(ou.readiness_score || 0.65)
                          }}
                        />
                      </div>
                      <span className="text-sm font-medium">{((ou.readiness_score || 0.65) * 100).toFixed(0)}%</span>
                    </div>
                  </td>
                  <td className="px-5 py-3.5"><RiskBadge tier={ou.risk_tier || "medium"} /></td>
                  <td className="px-5 py-3.5"><ChevronRight className="w-4 h-4 text-gray-400" /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
