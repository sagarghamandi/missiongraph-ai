"use client";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, LineChart, Line, CartesianGrid } from "recharts";
import { ArrowLeft, Loader2, RefreshCw, Building, FileText } from "lucide-react";
import { vendorApi } from "@/lib/api";
import { RiskBadge } from "@/components/shared/RiskBadge";
import { ScoreBar } from "@/components/shared/ScoreBar";
import { AIAssistant } from "@/components/shared/AIAssistant";
import { formatCurrency, formatScore } from "@/lib/utils";

export default function VendorDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();

  const { data, isLoading, refetch } = useQuery({
    queryKey: ["vendor", id],
    queryFn: () => vendorApi.get(id).then(r => r.data),
  });

  const scoreMutation = useMutation({
    mutationFn: () => vendorApi.score(id),
    onSuccess: () => refetch(),
  });

  if (isLoading) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
    </div>
  );

  const vendor = data?.vendor;
  const dep = data?.dependency_score;
  const risk = data?.supplier_risk_score;
  const parent = data?.parent_company;
  const contracts = data?.contracts || [];
  const revenue = data?.revenue_history || [];

  if (!vendor) return <div className="p-8 text-gray-500">Vendor not found</div>;

  const contractTypeDist = contracts.reduce((acc: Record<string, number>, c: { contract_type: string; total_value_usd: number }) => {
    acc[c.contract_type] = (acc[c.contract_type] || 0) + (c.total_value_usd || 0);
    return acc;
  }, {});
  const contractTypeData = Object.entries(contractTypeDist).map(([name, value]) => ({ name: name.replace("_", " "), value }));

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Back + header */}
      <div className="flex items-start gap-4">
        <button onClick={() => router.back()} className="text-gray-400 hover:text-gray-600 mt-1">
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div className="flex-1">
          <div className="flex items-center gap-3 flex-wrap">
            <h1 className="text-2xl font-bold text-gray-900">{vendor.name}</h1>
            {risk && <RiskBadge tier={risk.risk_tier} />}
          </div>
          <div className="flex gap-4 mt-1 text-sm text-gray-500 flex-wrap">
            <span>CAGE: <strong className="font-mono text-gray-700">{vendor.cage_code}</strong></span>
            <span>DUNS: <strong className="font-mono text-gray-700">{vendor.duns}</strong></span>
            <span>State: <strong>{vendor.state}</strong></span>
            <span>Type: <strong>{vendor.business_type}</strong></span>
            {vendor.is_small_business && <span className="bg-blue-100 text-blue-700 px-2 py-0.5 rounded-full text-xs font-semibold">Small Business</span>}
          </div>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => scoreMutation.mutate()}
            disabled={scoreMutation.isPending}
            className="flex items-center gap-2 px-3 py-2 bg-white border border-gray-200 text-gray-700 text-sm rounded-lg hover:bg-gray-50"
          >
            <RefreshCw className={`w-4 h-4 ${scoreMutation.isPending ? "animate-spin" : ""}`} />
            Recalculate
          </button>
        </div>
      </div>

      <div className="grid md:grid-cols-3 gap-6">
        {/* Left: scores */}
        <div className="space-y-4">
          {/* Risk score card */}
          <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
            <h3 className="font-semibold text-gray-900 mb-4">Supplier Risk Score</h3>
            {risk ? (
              <div className="text-center mb-4">
                <div className="text-4xl font-bold" style={{ color: risk.total_score > 0.6 ? "#dc2626" : "#d97706" }}>
                  {(risk.total_score * 100).toFixed(0)}
                </div>
                <div className="text-sm text-gray-500">out of 100</div>
                <RiskBadge tier={risk.risk_tier} className="mt-2" />
              </div>
            ) : <div className="text-gray-400 text-sm">Not yet scored</div>}
          </div>

          {/* Dependency score breakdown */}
          {dep && (
            <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
              <h3 className="font-semibold text-gray-900 mb-4">Dependency Score Breakdown</h3>
              <div className="mb-3 flex justify-between items-center">
                <span className="text-sm text-gray-600">Total Score</span>
                <span className="text-lg font-bold text-gray-900">{formatScore(dep.total_score)}</span>
              </div>
              <div className="space-y-3">
                <ScoreBar label="Revenue Concentration" score={dep.revenue_concentration} weight="40%" />
                <ScoreBar label="Single-Agency Concentration" score={dep.single_agency_concentration} weight="20%" />
                <ScoreBar label="Contract-Type Risk" score={dep.contract_type_risk} weight="15%" />
                <ScoreBar label="Ownership Opacity" score={dep.ownership_opacity} weight="10%" />
                <ScoreBar label="Financial Distress" score={dep.financial_distress} weight="10%" />
                <ScoreBar label="Data Confidence Penalty" score={dep.data_confidence_penalty} weight="5%" />
              </div>
              <div className="mt-3 pt-3 border-t">
                <span className="text-xs text-gray-500">
                  Confidence: <strong>{(dep.overall_confidence * 100).toFixed(0)}%</strong>
                </span>
              </div>
            </div>
          )}

          {/* Vendor info */}
          <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
            <h3 className="font-semibold text-gray-900 mb-3">Vendor Profile</h3>
            <dl className="space-y-2 text-sm">
              {[
                ["Annual Revenue", formatCurrency(vendor.annual_revenue_usd)],
                ["DLA Revenue %", `${vendor.dla_revenue_pct?.toFixed(1)}%`],
                ["Employees", vendor.employee_count?.toLocaleString()],
                ["Years in Business", vendor.years_in_business],
                ["NAICS Code", vendor.naics_code],
                ["Financial Distress", vendor.financial_distress_flag ? "⚠️ Flagged" : "None detected"],
              ].map(([k, v]) => (
                <div key={k as string} className="flex justify-between">
                  <dt className="text-gray-500">{k}</dt>
                  <dd className="font-medium text-gray-900">{v}</dd>
                </div>
              ))}
            </dl>
          </div>

          {/* Parent company */}
          {parent && (
            <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
              <div className="flex items-center gap-2 mb-3">
                <Building className="w-4 h-4 text-blue-600" />
                <h3 className="font-semibold text-gray-900">Parent Company</h3>
              </div>
              <dl className="space-y-1.5 text-sm">
                <div className="flex justify-between"><dt className="text-gray-500">Name</dt><dd className="font-medium">{parent.name}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">Country</dt><dd className="font-medium">{parent.country}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">Publicly Traded</dt><dd className="font-medium">{parent.is_publicly_traded ? `Yes (${parent.ticker})` : "No"}</dd></div>
              </dl>
            </div>
          )}
        </div>

        {/* Right: charts + contracts */}
        <div className="md:col-span-2 space-y-4">
          {/* Revenue trend */}
          {revenue.length > 0 && (
            <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
              <h3 className="font-semibold text-gray-900 mb-4">Revenue Trend (FY2021-2024)</h3>
              <ResponsiveContainer width="100%" height={180}>
                <LineChart data={revenue} margin={{ left: 8, right: 16 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="fiscal_year" tick={{ fontSize: 12 }} />
                  <YAxis tickFormatter={(v) => `$${(v / 1_000_000).toFixed(0)}M`} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v: number) => formatCurrency(v)} />
                  <Line type="monotone" dataKey="total_revenue_usd" stroke="#2563eb" strokeWidth={2} name="Total Revenue" dot={false} />
                  <Line type="monotone" dataKey="dla_revenue_usd" stroke="#dc2626" strokeWidth={2} name="DLA Revenue" dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Contract type distribution */}
          {contractTypeData.length > 0 && (
            <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
              <h3 className="font-semibold text-gray-900 mb-4">Contract Portfolio by Type (Obligated Value)</h3>
              <ResponsiveContainer width="100%" height={160}>
                <BarChart data={contractTypeData} margin={{ left: 8, right: 16 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis tickFormatter={(v) => `$${(v / 1_000_000).toFixed(0)}M`} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v: number) => formatCurrency(v)} />
                  <Bar dataKey="value" fill="#0a3d62" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Contract list */}
          <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
            <div className="px-5 py-3.5 border-b flex items-center gap-2">
              <FileText className="w-4 h-4 text-gray-500" />
              <h3 className="font-semibold text-gray-900">Contracts ({contracts.length})</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    <th className="px-4 py-2.5">Contract #</th>
                    <th className="px-4 py-2.5">Type</th>
                    <th className="px-4 py-2.5">Agency</th>
                    <th className="px-4 py-2.5">Total Value</th>
                    <th className="px-4 py-2.5">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {contracts.slice(0, 8).map((c: {
                    id: string; contract_number: string; contract_type: string;
                    agency: string; total_value_usd: number; status: string; is_sole_source: boolean
                  }) => (
                    <tr key={c.id} className="text-sm">
                      <td className="px-4 py-3 font-mono text-gray-700 text-xs">{c.contract_number}</td>
                      <td className="px-4 py-3">
                        <span className={`text-xs px-2 py-0.5 rounded font-medium ${c.is_sole_source ? "bg-red-100 text-red-700" : "bg-gray-100 text-gray-600"}`}>
                          {c.contract_type?.replace("_", " ")}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-gray-600">{c.agency}</td>
                      <td className="px-4 py-3 font-medium text-gray-900">{formatCurrency(c.total_value_usd)}</td>
                      <td className="px-4 py-3">
                        <span className={`text-xs px-2 py-0.5 rounded font-medium ${c.status === "active" ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"}`}>
                          {c.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      {/* AI Assistant */}
      <AIAssistant
        onSubmit={async (queryType, prompt) => {
          const { data } = await vendorApi.aiQuery({ query_type: queryType, vendor_id: id, user_prompt: prompt });
          return data;
        }}
        presetQueries={[
          { label: "Explain dependency score", queryType: "vendor_dependency", prompt: "" },
          { label: "Contract-type risk", queryType: "vendor_contract_risk", prompt: "" },
          { label: "Should this vendor be reviewed?", queryType: "vendor_dependency", prompt: "Should this vendor be prioritized for analyst review?" },
          { label: "Generate audit summary", queryType: "vendor_dependency", prompt: "Generate an audit-ready summary for this vendor." },
        ]}
      />
    </div>
  );
}
