"use client";
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Play, AlertTriangle, TrendingUp, TrendingDown, Bot, Loader2 } from "lucide-react";
import { orgApi } from "@/lib/api";
import { AIAssistant } from "@/components/shared/AIAssistant";

const SCENARIOS = [
  {
    type: "surge",
    name: "Surge Scenario",
    description: "Workload increases by 35% due to operational surge. Evaluate capacity shortfall, backlog accumulation, and recommended mitigations.",
    icon: TrendingUp,
    color: "bg-red-600",
    params: { surge_pct: 0.35 },
  },
  {
    type: "personnel_loss",
    name: "20% Personnel Loss",
    description: "Simulate 20% of experienced personnel becoming unavailable. Identify skill gaps, role SPOFs, and continuity risks.",
    icon: AlertTriangle,
    color: "bg-orange-600",
    params: { loss_pct: 0.20 },
  },
  {
    type: "ai_teaming",
    name: "AI-Human Teaming",
    description: "Introduce AI agents for document triage, workflow routing, and reporting. Estimate readiness improvement and hours saved.",
    icon: Bot,
    color: "bg-purple-600",
    params: { automation_factor: 0.25 },
  },
];

function MetricDelta({ label, baseline, simulated }: { label: string; baseline: number; simulated: number }) {
  const delta = simulated - baseline;
  const pct = baseline !== 0 ? ((delta / Math.abs(baseline)) * 100).toFixed(1) : "N/A";
  const isPositive = delta > 0;
  const isGoodPositive = label.includes("readiness") || label.includes("throughput");
  const good = isGoodPositive ? isPositive : !isPositive;

  const formatVal = (v: number) => {
    if (label.includes("%") || label.includes("utilization") || label.includes("score")) return `${(v * 100).toFixed(0)}%`;
    if (label.includes("days")) return `${v.toFixed(1)} days`;
    return v.toFixed(0);
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">{label}</div>
      <div className="flex items-end gap-3">
        <div>
          <div className="text-xs text-gray-400">Baseline</div>
          <div className="text-sm font-semibold text-gray-700">{formatVal(baseline)}</div>
        </div>
        <div className="text-gray-300">→</div>
        <div>
          <div className="text-xs text-gray-400">Simulated</div>
          <div className={`text-sm font-bold ${good ? "text-green-600" : "text-red-600"}`}>{formatVal(simulated)}</div>
        </div>
        <div className={`ml-auto text-xs font-bold px-2 py-0.5 rounded-full ${good ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"}`}>
          {isPositive ? "+" : ""}{pct}%
        </div>
      </div>
    </div>
  );
}

export default function ScenarioBuilderPage() {
  const [selectedScenario, setSelectedScenario] = useState(SCENARIOS[0]);
  const [result, setResult] = useState<{
    scenario_type: string;
    baseline_metrics: Record<string, number>;
    simulated_metrics: Record<string, number>;
    findings: Array<{ finding: string; severity: string; recommendation: string }>;
    confidence: number;
  } | null>(null);

  const simulateMutation = useMutation({
    mutationFn: (scenario: typeof SCENARIOS[0]) =>
      orgApi.simulate({ scenario_type: scenario.type, parameters: scenario.params }),
    onSuccess: (data) => setResult(data.data),
  });

  return (
    <div className="p-8 max-w-6xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Scenario Builder & Simulation</h1>
        <p className="text-sm text-gray-500 mt-0.5">
          Run deterministic simulations against the organizational digital twin
        </p>
      </div>

      {/* Scenario selection */}
      <div className="grid md:grid-cols-3 gap-4">
        {SCENARIOS.map((s) => (
          <div
            key={s.type}
            onClick={() => { setSelectedScenario(s); setResult(null); }}
            className={`cursor-pointer bg-white rounded-lg border-2 p-5 transition-all ${
              selectedScenario.type === s.type
                ? "border-teal-500 shadow-md"
                : "border-gray-200 hover:border-gray-300"
            }`}
          >
            <div className={`w-8 h-8 ${s.color} rounded-lg flex items-center justify-center mb-3`}>
              <s.icon className="w-4 h-4 text-white" />
            </div>
            <h3 className="font-semibold text-gray-900 text-sm mb-1">{s.name}</h3>
            <p className="text-xs text-gray-500 leading-relaxed">{s.description}</p>
            <div className="mt-3 text-xs font-mono text-gray-400">
              {Object.entries(s.params).map(([k, v]) => `${k}=${typeof v === "number" ? (v * 100).toFixed(0) + "%" : v}`).join(", ")}
            </div>
          </div>
        ))}
      </div>

      {/* Run button */}
      <div className="flex items-center gap-4">
        <button
          onClick={() => simulateMutation.mutate(selectedScenario)}
          disabled={simulateMutation.isPending}
          className="flex items-center gap-2 px-6 py-3 bg-teal-700 text-white font-semibold rounded-lg hover:bg-teal-800 disabled:opacity-60"
        >
          {simulateMutation.isPending ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Play className="w-4 h-4" />
          )}
          Run Simulation: {selectedScenario.name}
        </button>
        {result && (
          <div className="text-sm text-gray-500">
            Confidence: <strong>{(result.confidence * 100).toFixed(0)}%</strong>
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-5">
          <div className="bg-teal-50 border border-teal-200 rounded-lg p-4">
            <h2 className="font-bold text-teal-900 mb-1">Simulation Results: {selectedScenario.name}</h2>
            <p className="text-xs text-teal-700">
              Deterministic simulation based on synthetic organizational data.
              Confidence: {(result.confidence * 100).toFixed(0)}% · Human review required before operational use.
            </p>
          </div>

          {/* Metric deltas */}
          <div>
            <h3 className="font-semibold text-gray-900 mb-3">Impact Metrics</h3>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {Object.entries(result.baseline_metrics).map(([key, baseline]) => (
                <MetricDelta
                  key={key}
                  label={key.replace(/_/g, " ")}
                  baseline={baseline}
                  simulated={result.simulated_metrics[key] || baseline}
                />
              ))}
            </div>
          </div>

          {/* Findings */}
          <div>
            <h3 className="font-semibold text-gray-900 mb-3">Key Findings</h3>
            <div className="space-y-3">
              {result.findings.map((f, i) => (
                <div
                  key={i}
                  className={`rounded-lg border p-4 ${
                    f.severity === "critical" ? "bg-red-50 border-red-200" :
                    f.severity === "positive" ? "bg-green-50 border-green-200" :
                    "bg-yellow-50 border-yellow-200"
                  }`}
                >
                  <div className={`text-xs font-bold uppercase mb-1 ${
                    f.severity === "critical" ? "text-red-600" :
                    f.severity === "positive" ? "text-green-600" : "text-yellow-600"
                  }`}>
                    {f.severity === "positive" ? "Positive Impact" : `${f.severity} Finding`}
                  </div>
                  <p className={`text-sm font-medium ${
                    f.severity === "critical" ? "text-red-800" :
                    f.severity === "positive" ? "text-green-800" : "text-yellow-800"
                  }`}>{f.finding}</p>
                  <p className="text-xs text-gray-600 mt-2">
                    <strong>Recommendation:</strong> {f.recommendation}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* AI assistant */}
      <AIAssistant
        onSubmit={async (queryType, prompt) => {
          const { data } = await orgApi.aiQuery({ query_type: queryType, user_prompt: prompt });
          return data;
        }}
        presetQueries={[
          { label: "What happens if 20% staff unavailable?", queryType: "surge_scenario", prompt: "What happens if 20% of experienced personnel become unavailable?" },
          { label: "Surge readiness impact", queryType: "surge_scenario", prompt: "What is the readiness impact of a 35% workload surge?" },
          { label: "AI teaming recommendation", queryType: "automation_candidates", prompt: "How should AI-human teaming change this organizational structure?" },
          { label: "Leadership readiness summary", queryType: "org_readiness", prompt: "Generate a scenario-readiness report for leadership." },
        ]}
      />
    </div>
  );
}
