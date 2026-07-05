"use client";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { Search, Filter, ChevronRight, Loader2, Building, AlertCircle } from "lucide-react";
import { vendorApi } from "@/lib/api";
import { RiskBadge } from "@/components/shared/RiskBadge";
import { formatCurrency } from "@/lib/utils";

export default function VendorListPage() {
  const router = useRouter();
  const [search, setSearch] = useState("");
  const [riskFilter, setRiskFilter] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["vendors", search],
    queryFn: () => vendorApi.list({ search: search || undefined }).then(r => r.data),
    staleTime: 30000,
  });

  const vendors = (data?.vendors || []).filter((v: { risk_tier: string }) =>
    riskFilter ? v.risk_tier === riskFilter : true
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Vendor Intelligence</h1>
          <p className="text-sm text-gray-500 mt-0.5">50 vendors · Synthetic DLA-style data · FY2021-2024</p>
        </div>
        <button
          className="px-4 py-2 bg-[#0a3d62] text-white text-sm rounded-lg hover:bg-[#0e5282] flex items-center gap-2"
          onClick={() => vendorApi.scoreAll()}
        >
          Recalculate All Scores
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-4 flex gap-4 flex-wrap">
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search vendors..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-gray-400" />
          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            className="text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Risk Tiers</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>
        <div className="text-sm text-gray-500 self-center">
          Showing {vendors.length} of {data?.total || 0} vendors
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
        {isLoading ? (
          <div className="flex items-center justify-center h-48">
            <Loader2 className="w-6 h-6 animate-spin text-blue-600" />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-gray-50 border-b border-gray-200 text-left">
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Vendor</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">CAGE / State</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Type</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">DLA Rev %</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Annual Rev</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Dep. Score</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Risk Score</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Risk Tier</th>
                  <th className="px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">Flags</th>
                  <th className="px-5 py-3"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {vendors.map((v: {
                  id: string; name: string; cage_code: string; state: string;
                  business_type: string; is_small_business: boolean;
                  dla_revenue_pct: number; annual_revenue_usd: number;
                  dependency_score: number; supplier_risk_score: number;
                  risk_tier: string; financial_distress_flag: boolean;
                  has_parent: boolean; contract_count: number;
                }) => (
                  <tr
                    key={v.id}
                    className="hover:bg-blue-50 cursor-pointer transition-colors"
                    onClick={() => router.push(`/vendorgraph/vendors/${v.id}`)}
                  >
                    <td className="px-5 py-3.5">
                      <div className="font-medium text-gray-900 text-sm">{v.name}</div>
                      <div className="text-xs text-gray-500">{v.contract_count} contracts</div>
                    </td>
                    <td className="px-5 py-3.5">
                      <div className="text-sm font-mono text-gray-700">{v.cage_code}</div>
                      <div className="text-xs text-gray-500">{v.state}</div>
                    </td>
                    <td className="px-5 py-3.5">
                      <div className="text-sm text-gray-600">{v.business_type}</div>
                      {v.is_small_business && (
                        <span className="text-xs bg-blue-50 text-blue-600 px-1.5 py-0.5 rounded">SB</span>
                      )}
                    </td>
                    <td className="px-5 py-3.5">
                      <span className={`text-sm font-bold ${v.dla_revenue_pct > 60 ? "text-red-600" : v.dla_revenue_pct > 40 ? "text-orange-600" : "text-gray-700"}`}>
                        {v.dla_revenue_pct?.toFixed(1)}%
                      </span>
                    </td>
                    <td className="px-5 py-3.5 text-sm text-gray-700">{formatCurrency(v.annual_revenue_usd)}</td>
                    <td className="px-5 py-3.5 text-sm text-gray-700 font-mono">{v.dependency_score?.toFixed(3) || "—"}</td>
                    <td className="px-5 py-3.5 text-sm font-bold text-gray-900 font-mono">{v.supplier_risk_score?.toFixed(3) || "—"}</td>
                    <td className="px-5 py-3.5"><RiskBadge tier={v.risk_tier} /></td>
                    <td className="px-5 py-3.5">
                      <div className="flex gap-1">
                        {v.financial_distress_flag && (
                          <span title="Financial distress flag">
                            <AlertCircle className="w-4 h-4 text-red-500" />
                          </span>
                        )}
                        {v.has_parent && (
                          <span title="Has parent company">
                            <Building className="w-4 h-4 text-blue-500" />
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="px-5 py-3.5"><ChevronRight className="w-4 h-4 text-gray-400" /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
