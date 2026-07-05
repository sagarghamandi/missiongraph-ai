"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { Shield, Lock, Mail, AlertCircle } from "lucide-react";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/lib/store";

export default function LoginPage() {
  const [email, setEmail] = useState("analyst@missiongraph.gov");
  const [password, setPassword] = useState("analyst1234");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { setAuth } = useAuthStore();
  const router = useRouter();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { data } = await authApi.login(email, password);
      localStorage.setItem("mg_token", data.access_token);
      setAuth(data.access_token, {
        id: data.user_id,
        email: data.email,
        full_name: data.full_name,
        role: data.role,
      });
      router.push("/dashboard");
    } catch {
      setError("Invalid credentials. Try analyst@missiongraph.gov / analyst1234");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-[#060f30] via-[#0a1a4a] to-[#0a3d62]">
      {/* Classification banner */}
      <div className="classification-banner">
        UNCLASSIFIED // FOR OFFICIAL USE ONLY — SYNTHETIC DEMO DATA
      </div>

      <div className="flex-1 flex items-center justify-center px-4 py-12">
        <div className="w-full max-w-md">
          {/* Logo */}
          <div className="flex flex-col items-center mb-8">
            <div className="w-16 h-16 bg-blue-500 rounded-2xl flex items-center justify-center mb-4 shadow-lg shadow-blue-500/30">
              <Shield className="w-9 h-9 text-white" />
            </div>
            <h1 className="text-3xl font-bold text-white tracking-tight">MissionGraph AI</h1>
            <p className="text-blue-300 text-sm mt-1">Federal Mission Intelligence Platform</p>
            <div className="mt-3 text-xs text-blue-400 text-center max-w-xs">
              AI-powered vendor dependency analysis and organizational digital twin for federal mission readiness
            </div>
          </div>

          {/* Login card */}
          <div className="bg-white rounded-2xl shadow-2xl p-8">
            <h2 className="text-xl font-bold text-gray-900 mb-1">Sign In</h2>
            <p className="text-sm text-gray-500 mb-6">Access the MissionGraph AI platform</p>

            {error && (
              <div className="flex items-start gap-3 bg-red-50 border border-red-200 text-red-700 rounded-lg px-4 py-3 mb-5 text-sm">
                <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <form onSubmit={handleLogin} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">Email Address</label>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full pl-10 pr-4 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">Password</label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full pl-10 pr-4 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
                    required
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-2.5 bg-[#0a3d62] hover:bg-[#0e5282] text-white font-semibold rounded-lg transition-colors disabled:opacity-60 text-sm"
              >
                {loading ? "Authenticating..." : "Sign In to Platform"}
              </button>
            </form>

            {/* Demo credentials */}
            <div className="mt-6 bg-gray-50 rounded-lg p-4 text-xs text-gray-600">
              <div className="font-semibold text-gray-700 mb-2">Demo Credentials:</div>
              <div className="space-y-1">
                <div><strong>Analyst:</strong> analyst@missiongraph.gov / analyst1234</div>
                <div><strong>Reviewer:</strong> reviewer@missiongraph.gov / reviewer1234</div>
                <div><strong>Admin:</strong> admin@missiongraph.gov / admin1234</div>
              </div>
            </div>
          </div>

          {/* Footer */}
          <div className="text-center mt-6 text-blue-400 text-xs">
            <div>DLA SBIR Topics NV011 & NV012 | Solicitation 26.BZ</div>
            <div className="mt-1 text-blue-500/60">MVP Phase I Technical Feasibility Demonstration</div>
          </div>
        </div>
      </div>
    </div>
  );
}
