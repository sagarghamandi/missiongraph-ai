"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { CheckCircle, XCircle, AlertCircle, ChevronDown, Loader2, ClipboardList } from "lucide-react";
import { vendorApi } from "@/lib/api";

const STATUS_OPTIONS = [
  { value: "approved", label: "Approve", icon: CheckCircle, color: "bg-green-600 hover:bg-green-700 text-white" },
  { value: "rejected", label: "Reject", icon: XCircle, color: "bg-red-600 hover:bg-red-700 text-white" },
  { value: "needs_more_evidence", label: "Request More Evidence", icon: AlertCircle, color: "bg-yellow-600 hover:bg-yellow-700 text-white" },
  { value: "escalated", label: "Escalate", icon: ChevronDown, color: "bg-purple-600 hover:bg-purple-700 text-white" },
];

export default function ReviewQueuePage() {
  const queryClient = useQueryClient();
  const [notes, setNotes] = useState<Record<string, string>>({});
  const [reviewedIds, setReviewedIds] = useState<Set<string>>(new Set());

  const { data, isLoading } = useQuery({
    queryKey: ["review-queue"],
    queryFn: () => vendorApi.reviewQueue().then(r => r.data),
  });

  const reviewMutation = useMutation({
    mutationFn: (body: { recommendation_id: string; status: string; notes?: string }) =>
      vendorApi.submitReview(body),
    onSuccess: (_, vars) => {
      setReviewedIds((prev) => new Set([...prev, vars.recommendation_id]));
      queryClient.invalidateQueries({ queryKey: ["review-queue"] });
    },
  });

  const queue = (data?.queue || []).filter((r: { id: string }) => !reviewedIds.has(r.id));

  return (
    <div className="p-8 max-w-4xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 bg-orange-600 rounded-lg flex items-center justify-center">
          <ClipboardList className="w-4 h-4 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Human Review Queue</h1>
          <p className="text-sm text-gray-500">Analyst review and approval workflow for AI-generated findings</p>
        </div>
        <div className="ml-auto bg-orange-100 text-orange-700 px-3 py-1.5 rounded-full text-sm font-semibold">
          {queue.length} Pending
        </div>
      </div>

      {/* Legend */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm text-blue-800">
        <strong>Workflow:</strong> AI findings begin as &quot;Draft&quot; → Analyst reviews → Approve, Reject, Request Evidence, or Escalate.
        All decisions are logged to the audit trail.
      </div>

      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <Loader2 className="w-6 h-6 animate-spin text-blue-600" />
        </div>
      )}

      {!isLoading && queue.length === 0 && (
        <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
          <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-3" />
          <h3 className="font-semibold text-gray-900 text-lg">Queue Empty</h3>
          <p className="text-gray-500 text-sm mt-1">All findings have been reviewed.</p>
        </div>
      )}

      <div className="space-y-4">
        {queue.map((item: {
          id: string; title: string; priority: string; confidence: number; status: string; created_at: string
        }) => (
          <div key={item.id} className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
            {/* Header */}
            <div className="px-5 py-4 border-b bg-gray-50 flex items-start justify-between gap-4">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className={`text-xs font-bold px-2 py-0.5 rounded uppercase ${
                    item.priority === "high" ? "bg-red-100 text-red-700" : "bg-yellow-100 text-yellow-700"
                  }`}>
                    {item.priority} priority
                  </span>
                  <span className="text-xs text-gray-400 font-mono">{item.id.slice(0, 12)}...</span>
                </div>
                <h3 className="font-semibold text-gray-900 mt-1.5 text-sm">{item.title}</h3>
                <div className="flex items-center gap-4 mt-1 text-xs text-gray-500">
                  <span>Confidence: <strong>{(item.confidence * 100).toFixed(0)}%</strong></span>
                  <span>Status: <strong className="capitalize">{item.status?.replace("_", " ")}</strong></span>
                  <span>Created: {new Date(item.created_at).toLocaleDateString()}</span>
                </div>
              </div>
            </div>

            {/* Review actions */}
            <div className="px-5 py-4 space-y-3">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1.5">Analyst Notes (optional)</label>
                <textarea
                  rows={2}
                  value={notes[item.id] || ""}
                  onChange={(e) => setNotes((prev) => ({ ...prev, [item.id]: e.target.value }))}
                  placeholder="Add context, rationale, or instructions..."
                  className="w-full text-sm px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                />
              </div>
              <div className="flex gap-2 flex-wrap">
                {STATUS_OPTIONS.map((opt) => (
                  <button
                    key={opt.value}
                    disabled={reviewMutation.isPending}
                    onClick={() => reviewMutation.mutate({
                      recommendation_id: item.id,
                      status: opt.value,
                      notes: notes[item.id],
                    })}
                    className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-semibold transition-colors ${opt.color} disabled:opacity-50`}
                  >
                    <opt.icon className="w-3.5 h-3.5" />
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>

      {reviewedIds.size > 0 && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4 text-sm text-green-700">
          <CheckCircle className="w-4 h-4 inline mr-2" />
          {reviewedIds.size} findings reviewed this session. Decisions logged to audit trail.
        </div>
      )}
    </div>
  );
}
