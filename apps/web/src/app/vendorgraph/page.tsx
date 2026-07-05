"use client";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { Network, AlertCircle, TrendingUp, Shield, ChevronRight, Loader2 } from "lucide-react";
import { vendorApi } from "@/lib/api";
import { MetricCard } from "@/components/shared/MetricCard";
import { RiskBadge } from "@/components/shared/RiskBadge";
import { formatCurrency } from "@/lib/utils";

const RISK_COLORS = { critical: "#dc2626", high: "#ea580c", medium: "#d97706", low: "#16a34a", unscored: "#9ca3af" };

export default function VendorGraphDashboard() {
  const router = useRouter();
  const { data, isLoading } = useQuery({
    queryKey: ["vendors"],
    queryFn: () => vendorApi.list().then(r => r.data),
  });

  const vendors = data?.vendors || [];

  const tierCounts = vendors.reduce((acc: Record<string, number>, v: { risk_tier: string }) => {
    acc[v.risk_tier] = (acc[v.risk_tier] || 0) + 1;
    return acc;
  }, {});

  const pieData = Object.entries(tierCounts).map(([name, value]) => ({ name: name.toUpperCase(), value }));
  const topRisk = [...vendors].sort((a: { supplier_risk_score: number }, b: { supplier_risk_score: number }) => (b.supplier_risk_score || 0) - (a.supplier_risk_score || 0)).slice(0, 10);
  const totalObligated = vendors.reduce((s: number, v: { total_dla_obligated_usd: number }) => s + (v.total_dla_obligated_usd || 0), 0);

  if (isLoading) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
    </div>
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <Network className="w-4 h-4 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-gray-900">VendorGraph AI</h1>
          </div>
          <p className="text-gray-500 text-sm ml-11">AI-Powered Vendor Economic Dependency Analysis · DLA SBIR NV012</p>
        </div>
        <button
          onClick={() => router.push("/vendorgraph/vendors")}
          className="flex items-center gap-2 px-4 py-2 bg-[#0a3d62] text-white text-sm rounded-lg hover:bg-[#0e5282]"
        >
          View All Vendors <ChevronRight className="w-4 h-4" />
        </button>
      </div>

      {/* Metrics row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard title="Total Vendors" value={vendors.length} subtitle="Analyzed" icon={Network} color="blue" />
        <MetricCard
          title="Critical / High Risk"
          value={(tierCounts.critical || 0) + (tierCounts.high || 0)}
          subtitle="Require review"
          icon={AlertCircle}
          color="red"
        />
        <MetricCard
          title="DLA Obligated"
          value={formatCurrency(totalObligated)}
          subtitle="Total portfolio value"
          icon={TrendingUp}
          color="orange"
        />
        <MetricCard
          title="Sole-Source Contracts"
          value={vendors.filter((v: { contracts?: unknown[] }) => v.contracts).length + " vendors"}
          subtitle="With sole-source exposure"
          icon={Shield}
          color="purple"
        />
      </div>

      {/* Charts row */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Risk distribution pie */}
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
          <h3 className="font-semibold text-gray-900 mb-4">Supplier Risk Distribution</h3>
          <div className="flex items-center gap-6">
            <PieChart width={180} height={180}>
              <Pie data={pieData} cx={85} cy={85} innerRadius={50} outerRadius={80} dataKey="value">
                {pieData.map((entry, i) => (
                  <Cell key={i} fill={RISK_COLORS[entry.name.toLowerCase() as keyof typeof RISK_COLORS] || "#9ca3af"} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
            <div className="space-y-2">
              {pieData.map((entry) => (
                <div key={entry.name} className="flex items-center gap-2">
                  <div
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: RISK_COLORS[entry.name.toLowerCase() as keyof typeof RISK_COLORS] || "#9ca3af" }}
                  />
                  <span className="text-sm text-gray-600">{entry.name}</span>
                  <span className="text-sm font-bold text-gray-900">{entry.value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Top risk vendors bar */}
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
          <h3 className="font-semibold text-gray-900 mb-4">Top 10 Highest-Risk Vendors</h3>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={topRisk} layout="vertical" margin={{ left: 8, right: 16 }}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} />
              <XAxis type="number" domain={[0, 1]} tickFormatter={(v) => `${Math.round(v * 100)}%`} tick={{ fontSize: 11 }} />
              <YAxis type="category" dataKey="name" tick={{ fontSize: 10 }} width={140} />
              <Tooltip formatter={(v: number) => `${(v * 100).toFixed(1)}%`} />
              <Bar dataKey="supplier_risk_score" fill="#dc2626" radius={[0, 3, 3, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Top risk table */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
        <div className="px-5 py-3.5 border-b flex items-center justify-between">
          <h3 className="font-semibold text-gray-900">High-Priority Vendor Review Queue</h3>
          <button onClick={() => router.push("/vendorgraph/review")} className="text-xs text-blue-600 hover:underline">
            Open Review Queue →
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50 text-left">
                <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Vendor</th>
                <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">State</th>
                <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">DLA Rev %</th>
                <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Dep. Score</th>
                <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Risk Score</th>
                <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Risk Tier</th>
                <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {topRisk.map((v: {
                id: string; name: string; state: string; dla_revenue_pct: number;
                dependency_score: number; supplier_risk_score: number; risk_tier: string
              }) => (
                <tr key={v.id} className="hover:bg-gray-50 cursor-pointer" onClick={() => router.push(`/vendorgraph/vendors/${v.id}`)}>
                  <td className="px-5 py-3.5 font-medium text-gray-900 text-sm">{v.name}</td>
                  <td className="px-5 py-3.5 text-sm text-gray-600">{v.state}</td>
                  <td className="px-5 py-3.5 text-sm text-gray-900 font-semibold">{v.dla_revenue_pct?.toFixed(1)}%</td>
                  <td className="px-5 py-3.5 text-sm text-gray-700">{v.dependency_score?.toFixed(3) || "—"}</td>
                  <td className="px-5 py-3.5 text-sm font-bold text-gray-900">{v.supplier_risk_score?.toFixed(3) || "—"}</td>
                  <td className="px-5 py-3.5"><RiskBadge tier={v.risk_tier} /></td>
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
