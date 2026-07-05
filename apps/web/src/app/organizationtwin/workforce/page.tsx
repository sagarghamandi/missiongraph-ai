"use client";
import { useQuery } from "@tanstack/react-query";
import { Loader2, Users, AlertTriangle } from "lucide-react";
import { orgApi } from "@/lib/api";
import { ScoreBar } from "@/components/shared/ScoreBar";
import { RiskBadge } from "@/components/shared/RiskBadge";

export default function WorkforceViewPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["org-units"],
    queryFn: () => orgApi.listOrgUnits().then(r => r.data),
  });

  const orgUnits = data?.org_units || [];

  if (isLoading) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-8 h-8 animate-spin text-teal-600" />
    </div>
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Workforce Capacity View</h1>
        <p className="text-sm text-gray-500 mt-0.5">
          Synthetic workforce model — staffing levels, readiness scores, and skill coverage
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {orgUnits.map((ou: {
          id: string; name: string; unit_type: string; headcount: number;
          authorized_headcount: number; readiness_score: number; risk_tier: string;
          worker_count: number; role_count: number;
        }) => {
          const fillRate = ou.authorized_headcount > 0 ? ou.headcount / ou.authorized_headcount : 1;
          const readiness = ou.readiness_score || 0.65;

          return (
            <div key={ou.id} className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <div className="flex items-center gap-2">
                    <Users className="w-4 h-4 text-teal-600" />
                    <h3 className="font-semibold text-gray-900 text-sm">{ou.name}</h3>
                  </div>
                  <div className="flex gap-3 mt-1 text-xs text-gray-500">
                    <span>{ou.worker_count} workers</span>
                    <span>{ou.role_count} roles</span>
                    <span className="capitalize">{ou.unit_type}</span>
                  </div>
                </div>
                <RiskBadge tier={ou.risk_tier || "medium"} />
              </div>

              <div className="space-y-3">
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-gray-500">Staffing Fill Rate</span>
                    <span className={`font-bold ${fillRate < 0.8 ? "text-red-600" : "text-gray-700"}`}>
                      {ou.headcount} / {ou.authorized_headcount} ({(fillRate * 100).toFixed(0)}%)
                    </span>
                  </div>
                  <div className="h-2 bg-gray-200 rounded-full">
                    <div
                      className="h-full rounded-full"
                      style={{
                        width: `${fillRate * 100}%`,
                        backgroundColor: fillRate < 0.8 ? "#dc2626" : fillRate < 0.9 ? "#d97706" : "#16a34a"
                      }}
                    />
                  </div>
                </div>
                <ScoreBar label="Mission Readiness Score" score={readiness} />
              </div>

              {fillRate < 0.85 && (
                <div className="mt-3 flex items-start gap-2 bg-yellow-50 border border-yellow-200 rounded p-2.5 text-xs text-yellow-800">
                  <AlertTriangle className="w-3.5 h-3.5 mt-0.5 shrink-0" />
                  <span>Below 85% authorized headcount — surge capacity may be limited</span>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
