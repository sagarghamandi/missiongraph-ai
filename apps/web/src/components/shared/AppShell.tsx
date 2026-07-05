"use client";
import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard, Network, Building2, FileText,
  Shield, ChevronLeft, ChevronRight, LogOut,
  Activity, Users, GitBranch, ClipboardList,
  BarChart3, Settings, AlertCircle
} from "lucide-react";
import { useAuthStore } from "@/lib/store";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { label: "Platform Dashboard", href: "/dashboard", icon: LayoutDashboard, section: "core" },
  { label: "Audit Log", href: "/audit", icon: ClipboardList, section: "core" },
  // VendorGraph
  { label: "VendorGraph Dashboard", href: "/vendorgraph", icon: BarChart3, section: "vendor" },
  { label: "Vendor List", href: "/vendorgraph/vendors", icon: Network, section: "vendor" },
  { label: "Relationship Graph", href: "/vendorgraph/graph", icon: GitBranch, section: "vendor" },
  { label: "Review Queue", href: "/vendorgraph/review", icon: ClipboardList, section: "vendor" },
  { label: "Reports", href: "/vendorgraph/reports", icon: FileText, section: "vendor" },
  // OrganizationTwin
  { label: "Org Dashboard", href: "/organizationtwin", icon: Building2, section: "org" },
  { label: "Workforce View", href: "/organizationtwin/workforce", icon: Users, section: "org" },
  { label: "Workflows", href: "/organizationtwin/workflows", icon: Activity, section: "org" },
  { label: "Scenario Builder", href: "/organizationtwin/scenarios", icon: AlertCircle, section: "org" },
  { label: "Automation", href: "/organizationtwin/automation", icon: Settings, section: "org" },
  { label: "Reports", href: "/organizationtwin/reports", icon: FileText, section: "org" },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const [collapsed, setCollapsed] = useState(false);
  const pathname = usePathname();
  const { user, logout } = useAuthStore();

  const sectionLabel = (section: string) => {
    if (section === "vendor") return "VendorGraph AI";
    if (section === "org") return "OrganizationTwin AI";
    return "Platform";
  };

  return (
    <div className="flex h-screen overflow-hidden bg-[#f0f2f5]">
      {/* Sidebar */}
      <aside
        className={cn(
          "flex flex-col bg-[#0a1a4a] text-white transition-all duration-300 shrink-0",
          collapsed ? "w-16" : "w-60"
        )}
      >
        {/* Logo */}
        <div className="flex items-center gap-3 px-4 py-4 border-b border-white/10">
          <div className="w-8 h-8 bg-blue-400 rounded-lg flex items-center justify-center shrink-0">
            <Shield className="w-5 h-5 text-white" />
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <div className="text-sm font-bold leading-tight">MissionGraph AI</div>
              <div className="text-xs text-blue-300 truncate">Federal Intelligence Platform</div>
            </div>
          )}
        </div>

        {/* Nav */}
        <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-0.5">
          {["core", "vendor", "org"].map((section) => {
            const items = NAV_ITEMS.filter((i) => i.section === section);
            return (
              <div key={section}>
                {!collapsed && (
                  <div className="text-[10px] uppercase tracking-widest text-blue-400 font-semibold px-3 pt-4 pb-1">
                    {sectionLabel(section)}
                  </div>
                )}
                {items.map((item) => {
                  const active = pathname === item.href || pathname.startsWith(item.href + "/");
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={cn(
                        "flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors",
                        active
                          ? "bg-blue-600 text-white"
                          : "text-blue-100 hover:bg-white/10 hover:text-white"
                      )}
                      title={collapsed ? item.label : undefined}
                    >
                      <item.icon className="w-4 h-4 shrink-0" />
                      {!collapsed && <span className="truncate">{item.label}</span>}
                    </Link>
                  );
                })}
              </div>
            );
          })}
        </nav>

        {/* User + collapse */}
        <div className="border-t border-white/10 p-3">
          {!collapsed && user && (
            <div className="px-2 py-1 mb-2">
              <div className="text-xs font-medium text-white truncate">{user.full_name}</div>
              <div className="text-xs text-blue-300 capitalize">{user.role}</div>
            </div>
          )}
          <div className="flex gap-2">
            <button
              onClick={() => setCollapsed(!collapsed)}
              className="flex items-center justify-center w-8 h-8 rounded-lg hover:bg-white/10 text-blue-300"
            >
              {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
            </button>
            {!collapsed && (
              <button
                onClick={logout}
                className="flex items-center gap-2 px-2 py-1 rounded-lg hover:bg-white/10 text-blue-300 text-xs"
              >
                <LogOut className="w-3.5 h-3.5" />
                Sign out
              </button>
            )}
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex flex-col flex-1 min-w-0 overflow-hidden">
        {/* Classification banner */}
        <div className="classification-banner shrink-0">
          UNCLASSIFIED // FOR OFFICIAL USE ONLY — SYNTHETIC DEMO DATA
        </div>

        <main className="flex-1 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
