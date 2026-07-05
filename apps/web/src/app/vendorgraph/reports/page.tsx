"use client";
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { FileText, Download, Loader2, CheckCircle } from "lucide-react";
import { vendorApi } from "@/lib/api";

export default function VendorReportsPage() {
  const [reportId, setReportId] = useState<string | null>(null);

  const generateMutation = useMutation({
    mutationFn: () => vendorApi.generateReport(),
    onSuccess: (data) => setReportId(data.data.report_id),
  });

  const openReport = () => {
    if (reportId) {
      window.open(`/api/v1/vendorgraph/report/${reportId}/html`, "_blank");
    }
  };

  return (
    <div className="p-8 max-w-4xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
          <FileText className="w-4 h-4 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Vendor Risk Reports</h1>
          <p className="text-sm text-gray-500">Generate audit-ready HTML reports for export</p>
        </div>
      </div>

      {/* Report card */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-6">
        <h2 className="font-semibold text-gray-900 text-lg mb-2">Vendor Economic Dependency Risk Report</h2>
        <p className="text-sm text-gray-600 mb-4 leading-relaxed">
          Generates a comprehensive HTML report including executive summary, vendor risk ranking,
          high-risk vendor profiles, dependency score methodology, contract-type risk analysis,
          ownership graph summary, evidence table, human review status, and limitations.
        </p>

        <div className="bg-gray-50 rounded-lg p-4 mb-5 text-sm text-gray-600">
          <div className="font-semibold text-gray-700 mb-2">Report Contents:</div>
          <ul className="space-y-1 list-disc list-inside">
            <li>Executive summary with risk distribution</li>
            <li>Vendor risk ranking table (all 50 vendors)</li>
            <li>Dependency Score methodology and weights</li>
            <li>Contract-type risk analysis</li>
            <li>Human review status summary</li>
            <li>Limitations and data confidence caveats</li>
          </ul>
        </div>

        <div className="flex gap-3 items-center flex-wrap">
          <button
            onClick={() => generateMutation.mutate()}
            disabled={generateMutation.isPending}
            className="flex items-center gap-2 px-5 py-2.5 bg-[#0a3d62] text-white font-semibold rounded-lg hover:bg-[#0e5282] disabled:opacity-60"
          >
            {generateMutation.isPending ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <FileText className="w-4 h-4" />
            )}
            Generate Report
          </button>

          {reportId && (
            <>
              <div className="flex items-center gap-2 text-green-600 text-sm font-medium">
                <CheckCircle className="w-4 h-4" />
                Report generated successfully
              </div>
              <button
                onClick={openReport}
                className="flex items-center gap-2 px-4 py-2.5 bg-green-600 text-white font-semibold rounded-lg hover:bg-green-700"
              >
                <Download className="w-4 h-4" />
                Open Report
              </button>
            </>
          )}
        </div>
      </div>

      {/* Classification note */}
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 text-sm text-yellow-800">
        <strong>Classification Notice:</strong> All generated reports are marked UNCLASSIFIED // FOR OFFICIAL USE ONLY
        and contain synthetic demo data only. Reports are audit-logged upon export.
      </div>
    </div>
  );
}
