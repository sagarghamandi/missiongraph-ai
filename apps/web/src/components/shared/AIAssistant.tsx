"use client";
import { useState } from "react";
import { Bot, Send, AlertTriangle, CheckCircle, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";

interface AIAssistantProps {
  onSubmit: (queryType: string, prompt: string) => Promise<{
    response_text: string;
    confidence: number;
    evidence_ids: string[];
    guardrail_triggered: boolean;
    disclaimer: string;
    ai_mode: string;
  }>;
  presetQueries: { label: string; queryType: string; prompt: string }[];
  className?: string;
}

export function AIAssistant({ onSubmit, presetQueries, className }: AIAssistantProps) {
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<ReturnType<AIAssistantProps["onSubmit"]> extends Promise<infer T> ? T : never | null>(null);
  const [userPrompt, setUserPrompt] = useState("");
  const [selectedQuery, setSelectedQuery] = useState(presetQueries[0]?.queryType || "");

  const handleSubmit = async (queryType?: string, prompt?: string) => {
    const qt = queryType || selectedQuery;
    const p = prompt || userPrompt;
    setLoading(true);
    setResponse(null);
    try {
      const result = await onSubmit(qt, p);
      setResponse(result as typeof response);
    } catch {
      setResponse({
        response_text: "AI service unavailable. Please try again.",
        confidence: 0,
        evidence_ids: [],
        guardrail_triggered: true,
        disclaimer: "",
        ai_mode: "error",
      } as typeof response);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={cn("bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden", className)}>
      {/* Header */}
      <div className="flex items-center gap-3 px-5 py-3.5 border-b bg-purple-50">
        <div className="w-8 h-8 bg-purple-600 rounded-lg flex items-center justify-center">
          <Bot className="w-4 h-4 text-white" />
        </div>
        <div>
          <div className="font-semibold text-gray-900 text-sm">AI Assistant</div>
          <div className="text-xs text-gray-500">Evidence-grounded analysis — Mock Mode</div>
        </div>
      </div>

      <div className="p-5 space-y-4">
        {/* Preset queries */}
        <div className="flex flex-wrap gap-2">
          {presetQueries.map((q) => (
            <button
              key={q.queryType}
              onClick={() => handleSubmit(q.queryType, q.prompt)}
              disabled={loading}
              className="text-xs px-3 py-1.5 bg-purple-50 hover:bg-purple-100 text-purple-700 border border-purple-200 rounded-full transition-colors disabled:opacity-50"
            >
              {q.label}
            </button>
          ))}
        </div>

        {/* Free-form input */}
        <div className="flex gap-2">
          <input
            type="text"
            value={userPrompt}
            onChange={(e) => setUserPrompt(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
            placeholder="Ask a question about the data..."
            className="flex-1 text-sm px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
          />
          <button
            onClick={() => handleSubmit()}
            disabled={loading || !userPrompt.trim()}
            className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 flex items-center gap-2 text-sm"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
            Ask
          </button>
        </div>

        {/* Response */}
        {loading && (
          <div className="flex items-center gap-3 py-6 text-gray-500">
            <Loader2 className="w-5 h-5 animate-spin text-purple-600" />
            <span className="text-sm">Analyzing evidence and generating response...</span>
          </div>
        )}

        {response && !loading && (
          <div className="ai-response-card rounded-lg p-4 space-y-3">
            {response.guardrail_triggered && (
              <div className="flex items-center gap-2 bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                <AlertTriangle className="w-4 h-4 text-yellow-600 shrink-0" />
                <span className="text-xs text-yellow-700 font-medium">Guardrail activated — insufficient evidence</span>
              </div>
            )}

            <div className="flex items-center gap-4 text-xs text-gray-500">
              <div className="flex items-center gap-1.5">
                <CheckCircle className="w-3.5 h-3.5 text-green-500" />
                <span>Confidence: <strong className="text-gray-700">{Math.round(response.confidence * 100)}%</strong></span>
              </div>
              {response.evidence_ids?.length > 0 && (
                <div className="flex items-center gap-1.5">
                  <span>Evidence: {response.evidence_ids.slice(0, 4).join(", ")}</span>
                </div>
              )}
              <span className="ml-auto bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full font-medium">
                {response.ai_mode?.toUpperCase() || "MOCK"} MODE
              </span>
            </div>

            <div className="text-sm text-gray-800 whitespace-pre-wrap leading-relaxed font-mono text-xs bg-white rounded border border-purple-100 p-3 max-h-96 overflow-y-auto">
              {response.response_text}
            </div>

            {response.disclaimer && (
              <p className="text-xs text-gray-400 italic">{response.disclaimer}</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
