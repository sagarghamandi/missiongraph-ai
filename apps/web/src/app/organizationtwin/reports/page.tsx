"use client";
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { FileText, Download, Loader2, CheckCircle } from "lucide-react";
import { orgApi } from "@/lib/api";

export default function OrgReportsPage() {
  const [reportId, setReportId] = useState<string | null>(null);

  const generateMutation = useMutation({
    mutationFn: () => orgApi.generateReport(),
    onSuccess: (data) => setReportId(data.data.report_id),
  });

  return (
    <div className="p-8 max-w-4xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 bg-teal-600 rounded-lg flex items-center justify-center">
          <FileText className="w-4 h-4 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Mission Readiness Reports</h1>
          <p className="text-sm text-gray-500">Generate audit-ready organizational readiness reports</p>
        </div>
      </div>

      <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-6">
        <h2 className="font-semibold text-gray-900 text-lg mb-2">Organization Digital Twin Readiness Report</h2>
        <p className="text-sm text-gray-600 mb-4 leading-relaxed">
          Generates a comprehensive HTML report covering baseline readiness, scenario assumptions,
          simulation results, skill gaps, automation candidates, human-AI teaming recommendations,
          evidence table, and limitations.
        </p>

        <div className="bg-gray-50 rounded-lg p-4 mb-5 text-sm text-gray-600">
          <div className="font-semibold text-gray-700 mb-2">Report Contents:</div>
          <ul className="space-y-1 list-disc list-inside">
            <li>Executive summary with readiness distribution</li>
            <li>Baseline readiness by org unit</li>
            <li>Top automation candidates with scores</li>
            <li>Readiness score methodology and weights</li>
            <li>Limitations and data confidence caveats</li>
          </ul>
        </div>

        <div className="flex gap-3 items-center flex-wrap">
          <button
            onClick={() => generateMutation.mutate()}
            disabled={generateMutation.isPending}
            className="flex items-center gap-2 px-5 py-2.5 bg-teal-700 text-white font-semibold rounded-lg hover:bg-teal-800 disabled:opacity-60"
          >
            {generateMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <FileText className="w-4 h-4" />}
            Generate Report
          </button>

          {reportId && (
            <>
              <div className="flex items-center gap-2 text-green-600 text-sm font-medium">
                <CheckCircle className="w-4 h-4" />
                Report generated
              </div>
              <button
                onClick={() => window.open(`/api/v1/organizationtwin/report/${reportId}/html`, "_blank")}
                className="flex items-center gap-2 px-4 py-2.5 bg-green-600 text-white font-semibold rounded-lg hover:bg-green-700"
              >
                <Download className="w-4 h-4" />
                Open Report
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
