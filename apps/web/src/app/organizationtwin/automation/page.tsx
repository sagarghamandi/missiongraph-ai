"use client";
import { useQuery } from "@tanstack/react-query";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { Loader2, Zap, Clock, TrendingUp } from "lucide-react";
import { orgApi } from "@/lib/api";
import { MetricCard } from "@/components/shared/MetricCard";
import { ScoreBar } from "@/components/shared/ScoreBar";

export default function AutomationPage() {
  const { data: candidateData, isLoading } = useQuery({
    queryKey: ["automation-candidates"],
    queryFn: () => orgApi.automationCandidates().then(r => r.data),
  });
  const { data: manualData } = useQuery({
    queryKey: ["manual-work"],
    queryFn: () => orgApi.manualWork().then(r => r.data),
  });

  const candidates = candidateData?.candidates || [];
  const manualItems = manualData?.items || [];

  const totalHoursSaved = candidates.reduce((s: number, c: { estimated_hours_saved_weekly: number }) =>
    s + (c.estimated_hours_saved_weekly || 0), 0);
  const highPriority = candidates.filter((c: { priority: string }) => c.priority === "high");
  const totalManualHours = manualItems.reduce((s: number, i: { total_hours_per_week: number }) =>
    s + (i.total_hours_per_week || 0), 0);

  const chartData = candidates.slice(0, 10).map((c: { name: string; total_automation_score: number; estimated_hours_saved_weekly: number }) => ({
    name: c.name.length > 25 ? c.name.slice(0, 25) + "…" : c.name,
    score: Math.round((c.total_automation_score || 0) * 100),
    hours: c.estimated_hours_saved_weekly,
  }));

  if (isLoading) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-8 h-8 animate-spin text-teal-600" />
    </div>
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Automation Candidates</h1>
        <p className="text-sm text-gray-500 mt-0.5">
          Evidence-grounded automation prioritization based on repeatability, rule clarity, and data availability
        </p>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard title="Total Candidates" value={candidates.length} subtitle="Identified" icon={Zap} color="purple" />
        <MetricCard title="High Priority" value={highPriority.length} subtitle="Ready to automate" icon={TrendingUp} color="green" />
        <MetricCard
          title="Est. Hours Saved"
          value={`${totalHoursSaved.toFixed(0)}/wk`}
          subtitle="If all implemented"
          icon={Clock}
          color="blue"
        />
        <MetricCard
          title="Manual Work Burden"
          value={`${totalManualHours.toFixed(0)}/wk`}
          subtitle="Total hrs across org"
          icon={Clock}
          color="orange"
        />
      </div>

      {/* Chart */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
        <h3 className="font-semibold text-gray-900 mb-4">Top Automation Candidates by Score</h3>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={chartData} layout="vertical" margin={{ left: 8, right: 48 }}>
            <CartesianGrid strokeDasharray="3 3" horizontal={false} />
            <XAxis type="number" domain={[0, 100]} tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} />
            <YAxis type="category" dataKey="name" tick={{ fontSize: 10 }} width={200} />
            <Tooltip formatter={(v: number) => [`${v}%`, "Automation Score"]} />
            <Bar dataKey="score" fill="#7c3aed" radius={[0, 3, 3, 0]} label={{ position: "right", fontSize: 10, formatter: (v: number) => `${v}%` }} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Candidate cards */}
      <div>
        <h3 className="font-semibold text-gray-900 mb-4">Automation Candidate Detail</h3>
        <div className="space-y-4">
          {candidates.map((c: {
            id: string;
            name: string;
            automation_type: string;
            total_automation_score: number;
            estimated_hours_saved_weekly: number;
            priority: string;
            implementation_complexity: string;
            confidence: number;
            repeatability_score: number;
            rule_clarity_score: number;
            data_availability_score: number;
            volume_frequency_score: number;
            human_review_feasibility_score: number;
            risk_adjusted_feasibility_score: number;
          }) => (
            <div key={c.id} className="bg-white rounded-lg border border-gray-200 shadow-sm p-5">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <h4 className="font-semibold text-gray-900 text-sm">{c.name}</h4>
                    <span className={`text-xs font-bold px-2 py-0.5 rounded uppercase ${
                      c.priority === "high" ? "bg-green-100 text-green-700" :
                      c.priority === "medium" ? "bg-yellow-100 text-yellow-700" :
                      "bg-gray-100 text-gray-600"
                    }`}>{c.priority}</span>
                  </div>
                  <div className="flex gap-3 text-xs text-gray-500">
                    <span>Type: <strong className="text-gray-700 uppercase">{c.automation_type?.replace("_", " ")}</strong></span>
                    <span>Complexity: <strong className="text-gray-700 capitalize">{c.implementation_complexity}</strong></span>
                    <span>Est. savings: <strong className="text-teal-700">{c.estimated_hours_saved_weekly} hrs/wk</strong></span>
                    <span>Confidence: <strong>{(c.confidence * 100).toFixed(0)}%</strong></span>
                  </div>
                </div>
                <div className="text-right shrink-0 ml-4">
                  <div className="text-2xl font-bold" style={{ color: c.total_automation_score > 0.75 ? "#16a34a" : "#d97706" }}>
                    {(c.total_automation_score * 100).toFixed(0)}
                  </div>
                  <div className="text-xs text-gray-400">/ 100</div>
                </div>
              </div>

              <div className="grid md:grid-cols-2 gap-3">
                <ScoreBar label="Repeatability" score={c.repeatability_score} weight="25%" />
                <ScoreBar label="Rule Clarity" score={c.rule_clarity_score} weight="20%" />
                <ScoreBar label="Data Availability" score={c.data_availability_score} weight="20%" />
                <ScoreBar label="Volume / Frequency" score={c.volume_frequency_score} weight="15%" />
                <ScoreBar label="Human Review Feasibility" score={c.human_review_feasibility_score} weight="10%" />
                <ScoreBar label="Risk-Adjusted Feasibility" score={c.risk_adjusted_feasibility_score} weight="10%" />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
