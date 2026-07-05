"use client";
import { useQuery } from "@tanstack/react-query";
import { ClipboardList, Loader2 } from "lucide-react";
import { coreApi } from "@/lib/api";

const EVENT_COLORS: Record<string, string> = {
  USER_LOGIN: "bg-blue-100 text-blue-700",
  USER_REGISTER: "bg-blue-100 text-blue-700",
  SCORE_CALCULATED: "bg-green-100 text-green-700",
  AI_RESPONSE_GENERATED: "bg-purple-100 text-purple-700",
  HUMAN_REVIEW_DECISION: "bg-orange-100 text-orange-700",
  REPORT_EXPORTED: "bg-teal-100 text-teal-700",
  SIMULATION_RUN: "bg-indigo-100 text-indigo-700",
  INGESTION_RUN: "bg-yellow-100 text-yellow-700",
  DATASET_UPLOAD: "bg-yellow-100 text-yellow-700",
};

export default function AuditPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["audit-full"],
    queryFn: () => coreApi.auditLog(0, 200).then(r => r.data),
    refetchInterval: 30000,
  });

  const events = data?.events || [];

  return (
    <div className="p-8 max-w-6xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 bg-gray-700 rounded-lg flex items-center justify-center">
          <ClipboardList className="w-4 h-4 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Platform Audit Log</h1>
          <p className="text-sm text-gray-500">Immutable audit trail of all platform events · Refreshes every 30s</p>
        </div>
        <div className="ml-auto text-sm text-gray-500">
          {events.length} events
        </div>
      </div>

      <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
        {isLoading ? (
          <div className="flex items-center justify-center h-48">
            <Loader2 className="w-6 h-6 animate-spin text-blue-600" />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-gray-50 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider border-b">
                  <th className="px-5 py-3">Timestamp</th>
                  <th className="px-5 py-3">Event Type</th>
                  <th className="px-5 py-3">Resource</th>
                  <th className="px-5 py-3">Description</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {events.map((e: {
                  id: string; created_at: string; event_type: string;
                  resource_type: string; resource_id: string; description: string;
                }) => (
                  <tr key={e.id} className="hover:bg-gray-50 text-sm">
                    <td className="px-5 py-3 text-gray-500 font-mono text-xs whitespace-nowrap">
                      {new Date(e.created_at).toLocaleString()}
                    </td>
                    <td className="px-5 py-3">
                      <span className={`text-xs font-bold px-2 py-0.5 rounded ${EVENT_COLORS[e.event_type] || "bg-gray-100 text-gray-600"}`}>
                        {e.event_type}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-gray-500 text-xs">
                      {e.resource_type && (
                        <span className="font-medium text-gray-700">{e.resource_type}</span>
                      )}
                      {e.resource_id && (
                        <span className="text-gray-400 ml-1 font-mono">#{e.resource_id?.slice(0, 8)}</span>
                      )}
                    </td>
                    <td className="px-5 py-3 text-gray-700 max-w-md">
                      <span className="truncate block">{e.description || "—"}</span>
                    </td>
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
