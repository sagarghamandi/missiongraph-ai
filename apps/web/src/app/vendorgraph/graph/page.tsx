"use client";
import { useCallback, useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import ReactFlow, {
  addEdge, Background, Controls, MiniMap, useNodesState, useEdgesState, Node, Edge,
} from "reactflow";
import "reactflow/dist/style.css";
import { vendorApi } from "@/lib/api";
import { riskTierBg } from "@/lib/utils";
import { Loader2, Info } from "lucide-react";

function VendorNode({ data }: { data: { label: string; risk_tier: string; type: string; dla_revenue_pct: number } }) {
  const isParent = data.type === "parent_company";
  return (
    <div
      className="px-3 py-2 rounded-lg border-2 text-white text-xs font-semibold shadow-md max-w-[160px]"
      style={{
        backgroundColor: isParent ? "#1e3a5c" : riskTierBg(data.risk_tier),
        borderColor: isParent ? "#4a90d9" : "transparent",
      }}
    >
      <div className="truncate">{data.label}</div>
      {!isParent && (
        <div className="text-white/80 text-[10px] mt-0.5">
          {data.risk_tier?.toUpperCase()} · DLA {data.dla_revenue_pct?.toFixed(0)}%
        </div>
      )}
      {isParent && <div className="text-blue-300 text-[10px]">Parent Company</div>}
    </div>
  );
}

const nodeTypes = { vendor: VendorNode };

export default function VendorGraphPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["vendor-graph"],
    queryFn: () => vendorApi.graph().then(r => r.data),
  });

  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);

  useEffect(() => {
    if (!data) return;

    const xSpacing = 220;
    const ySpacing = 90;

    const parentNodes: Node[] = (data.nodes || [])
      .filter((n: { type: string }) => n.type === "parent_company")
      .map((n: { id: string; label: string; type: string }, i: number) => ({
        id: n.id,
        type: "vendor",
        position: { x: 50 + i * xSpacing, y: 50 },
        data: { label: n.label, type: "parent_company", risk_tier: "", dla_revenue_pct: 0 },
      }));

    const vendorNodes: Node[] = (data.nodes || [])
      .filter((n: { type: string }) => n.type === "vendor")
      .map((n: { id: string; label: string; type: string; risk_tier: string; dla_revenue_pct: number }, i: number) => ({
        id: n.id,
        type: "vendor",
        position: { x: 50 + (i % 5) * xSpacing, y: 180 + Math.floor(i / 5) * ySpacing },
        data: { label: n.label, type: "vendor", risk_tier: n.risk_tier, dla_revenue_pct: n.dla_revenue_pct },
      }));

    const flowEdges: Edge[] = (data.edges || []).map((e: { source: string; target: string; type: string }, i: number) => ({
      id: `e-${i}`,
      source: e.source,
      target: e.target,
      label: "subsidiary of",
      style: { stroke: "#94a3b8", strokeDasharray: "4 2" },
      labelStyle: { fontSize: 10, fill: "#94a3b8" },
    }));

    setNodes([...parentNodes, ...vendorNodes]);
    setEdges(flowEdges);
  }, [data]);

  const onConnect = useCallback((params: Parameters<typeof addEdge>[0]) => setEdges((e) => addEdge(params, e)), [setEdges]);

  if (isLoading) return (
    <div className="flex items-center justify-center h-96">
      <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
    </div>
  );

  return (
    <div className="flex flex-col h-full" style={{ height: "calc(100vh - 32px)" }}>
      <div className="p-6 pb-0">
        <h1 className="text-2xl font-bold text-gray-900">Vendor Relationship Graph</h1>
        <p className="text-sm text-gray-500 mt-0.5">
          Knowledge graph of vendor-parent company ownership relationships · Node color indicates risk tier
        </p>
        <div className="flex gap-3 mt-3 flex-wrap">
          {[
            { color: "#dc2626", label: "Critical" },
            { color: "#ea580c", label: "High" },
            { color: "#d97706", label: "Medium" },
            { color: "#16a34a", label: "Low" },
            { color: "#1e3a5c", label: "Parent Company" },
          ].map((item) => (
            <div key={item.label} className="flex items-center gap-1.5 text-xs text-gray-600">
              <div className="w-3 h-3 rounded-sm" style={{ backgroundColor: item.color }} />
              {item.label}
            </div>
          ))}
        </div>
      </div>

      <div className="flex flex-1 gap-0 m-4 mt-4 bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
        <div className="flex-1">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={(_, node) => setSelectedNode(node)}
            nodeTypes={nodeTypes}
            fitView
            attributionPosition="bottom-left"
          >
            <Background gap={20} color="#f1f5f9" />
            <Controls />
            <MiniMap nodeColor={(n) => riskTierBg(n.data?.risk_tier) || "#94a3b8"} />
          </ReactFlow>
        </div>

        {selectedNode && (
          <div className="w-64 border-l border-gray-200 p-4 bg-gray-50 overflow-y-auto shrink-0">
            <div className="flex items-center gap-2 mb-3">
              <Info className="w-4 h-4 text-blue-600" />
              <h3 className="font-semibold text-gray-900 text-sm">Node Details</h3>
            </div>
            <dl className="space-y-2 text-sm">
              <div>
                <dt className="text-xs text-gray-500 uppercase tracking-wider">Name</dt>
                <dd className="font-medium text-gray-900 mt-0.5">{selectedNode.data?.label}</dd>
              </div>
              <div>
                <dt className="text-xs text-gray-500 uppercase tracking-wider">Type</dt>
                <dd className="capitalize mt-0.5">{selectedNode.data?.type?.replace("_", " ")}</dd>
              </div>
              {selectedNode.data?.risk_tier && (
                <div>
                  <dt className="text-xs text-gray-500 uppercase tracking-wider">Risk Tier</dt>
                  <dd className="uppercase font-bold mt-0.5" style={{ color: riskTierBg(selectedNode.data.risk_tier) }}>
                    {selectedNode.data.risk_tier}
                  </dd>
                </div>
              )}
              {selectedNode.data?.dla_revenue_pct > 0 && (
                <div>
                  <dt className="text-xs text-gray-500 uppercase tracking-wider">DLA Revenue %</dt>
                  <dd className="font-bold text-gray-900 mt-0.5">{selectedNode.data.dla_revenue_pct?.toFixed(1)}%</dd>
                </div>
              )}
            </dl>
            <button
              onClick={() => setSelectedNode(null)}
              className="mt-4 text-xs text-gray-400 hover:text-gray-600"
            >
              Dismiss
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
