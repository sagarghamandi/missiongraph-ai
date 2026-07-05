"use client";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import {
  Network, Building2, BarChart3, Shield,
  ChevronRight, FileText, Clock, CheckCircle
} from "lucide-react";
import { coreApi } from "@/lib/api";
import { MetricCard } from "@/components/shared/MetricCard";

export default function DashboardPage() {
  const router = useRouter();
  const { data: appsData } = useQuery({ queryKey: ["mission-apps"], queryFn: () => coreApi.missionApps().then(r => r.data) });
  const { data: datasets } = useQuery({ queryKey: ["datasets"], queryFn: () => coreApi.datasets().then(r => r.data) });
  const { data: audit } = useQuery({ queryKey: ["audit-recent"], queryFn: () => coreApi.auditLog(0, 5).then(r => r.data) });

  const apps = appsData?.apps || [];
  const appCards = [
    {
      slug: "vendorgraph",
      name: "VendorGraph AI",
      description: "AI-powered vendor economic dependency analysis. Identifies dependency risks, scores suppliers, and generates audit-ready reports.",
      sbir: "DLA26BZ03-NV012",
      href: "/vendorgraph",
      icon: Network,
      color: "from-blue-600 to-blue-800",
      stats: [
        { label: "Vendors", value: "50" },
        { label: "Contracts", value: "200+" },
        { label: "Risk Scores", value: "Active" },
      ],
    },
    {
      slug: "organizationtwin",
      name: "OrganizationTwin AI",
      description: "Digital twin of the organization for enhanced mission readiness. Models workforce, processes, and automation opportunities.",
      sbir: "DLA26BZ03-NV011",
      href: "/organizationtwin",
      icon: Building2,
      color: "from-teal-600 to-teal-800",
      stats: [
        { label: "Org Units", value: "8" },
        { label: "Workers", value: "75" },
        { label: "Workflows", value: "15" },
      ],
    },
  ];

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">MissionGraph AI</h1>
          <p className="text-gray-500 mt-1 text-sm">
            Secure, provenance-aware AI platform for federal mission intelligence
          </p>
        </div>
        <div className="text-right">
          <div className="text-xs font-bold text-gray-400 uppercase tracking-wider">DLA SBIR Solicitation</div>
          <div className="text-sm font-semibold text-[#0a3d62]">26.BZ — Phase I</div>
        </div>
      </div>

      {/* Platform metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard title="Mission Apps" value="2" subtitle="Active" icon={Shield} color="blue" />
        <MetricCard title="Datasets" value={datasets?.datasets?.length || 0} subtitle="Ingested" icon={BarChart3} color="green" />
        <MetricCard title="AI Mode" value="MOCK" subtitle="No API key needed" icon={CheckCircle} color="purple" />
        <MetricCard title="Human Reviews" value="Pending" subtitle="In queue" icon={Clock} color="orange" />
      </div>

      {/* Mission app cards */}
      <div>
        <h2 className="text-lg font-bold text-gray-900 mb-4">Mission Applications</h2>
        <div className="grid md:grid-cols-2 gap-6">
          {appCards.map((app) => (
            <div
              key={app.slug}
              className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden cursor-pointer hover:shadow-md transition-shadow"
              onClick={() => router.push(app.href)}
            >
              {/* Card header gradient */}
              <div className={`bg-gradient-to-r ${app.color} p-6 text-white`}>
                <div className="flex items-start justify-between">
                  <div>
                    <div className="flex items-center gap-3 mb-2">
                      <app.icon className="w-6 h-6" />
                      <h3 className="text-lg font-bold">{app.name}</h3>
                    </div>
                    <div className="text-xs opacity-75 font-mono bg-white/10 px-2 py-0.5 rounded inline-block">
                      SBIR Topic: {app.sbir}
                    </div>
                  </div>
                  <ChevronRight className="w-5 h-5 opacity-60" />
                </div>
              </div>

              {/* Card body */}
              <div className="p-6">
                <p className="text-sm text-gray-600 leading-relaxed mb-5">{app.description}</p>

                <div className="flex gap-4">
                  {app.stats.map((s) => (
                    <div key={s.label} className="text-center">
                      <div className="text-xl font-bold text-gray-900">{s.value}</div>
                      <div className="text-xs text-gray-500">{s.label}</div>
                    </div>
                  ))}
                </div>

                <button
                  className="mt-5 w-full py-2.5 bg-gray-900 hover:bg-gray-800 text-white text-sm font-semibold rounded-lg transition-colors flex items-center justify-center gap-2"
                  onClick={() => router.push(app.href)}
                >
                  Launch {app.name}
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Platform capabilities */}
      <div className="grid md:grid-cols-3 gap-4">
        {[
          { title: "Evidence-Grounded AI", desc: "Every finding includes source documents, confidence scores, and evidence span citations.", icon: Shield },
          { title: "Human Review Workflow", desc: "Analysts can approve, reject, or escalate AI findings before export.", icon: CheckCircle },
          { title: "Audit-Ready Reporting", desc: "Full audit trail of all ingestion, scoring, AI responses, and review decisions.", icon: FileText },
        ].map((cap) => (
          <div key={cap.title} className="bg-white rounded-lg border border-gray-200 p-5 shadow-sm">
            <cap.icon className="w-6 h-6 text-[#0a3d62] mb-3" />
            <h4 className="font-semibold text-gray-900 text-sm mb-1">{cap.title}</h4>
            <p className="text-xs text-gray-500 leading-relaxed">{cap.desc}</p>
          </div>
        ))}
      </div>

      {/* Recent audit events */}
      {audit?.events?.length > 0 && (
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
          <div className="px-5 py-3.5 border-b flex items-center justify-between">
            <h3 className="font-semibold text-gray-900">Recent Audit Events</h3>
            <button onClick={() => router.push("/audit")} className="text-xs text-blue-600 hover:underline">View all →</button>
          </div>
          <div className="divide-y">
            {audit.events.map((e: { id: string; event_type: string; description: string; created_at: string }) => (
              <div key={e.id} className="px-5 py-3 flex items-start gap-3">
                <span className="text-xs font-mono bg-blue-50 text-blue-700 px-2 py-0.5 rounded shrink-0 mt-0.5">
                  {e.event_type}
                </span>
                <span className="text-sm text-gray-700 flex-1">{e.description}</span>
                <span className="text-xs text-gray-400 shrink-0">{new Date(e.created_at).toLocaleTimeString()}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
