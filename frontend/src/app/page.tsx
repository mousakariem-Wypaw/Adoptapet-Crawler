"use client";
import { useEffect, useState } from "react";
import { sheetApi } from "@/lib/api";
import { SheetStats } from "@/types";
import { Building2, Mail, MapPin, Download, TrendingUp } from "lucide-react";
import Link from "next/link";

export default function DashboardPage() {
  const [stats, setStats] = useState<SheetStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    sheetApi.stats().then(setStats).finally(() => setLoading(false));
  }, []);

  const statCards = stats
    ? [
        { label: "Total Organizations", value: stats.total_organizations, icon: Building2, color: "blue" },
        { label: "With Email", value: stats.with_email, icon: Mail, color: "green" },
        { label: "Without Email", value: stats.without_email, icon: Mail, color: "red" },
        { label: "US Locations", value: stats.total_locations, icon: MapPin, color: "purple" },
      ]
    : [];

  const colorMap: Record<string, string> = {
    blue: "bg-blue-900/30 border-blue-700/30 text-blue-400",
    green: "bg-emerald-900/30 border-emerald-700/30 text-emerald-400",
    red: "bg-red-900/30 border-red-700/30 text-red-400",
    purple: "bg-purple-900/30 border-purple-700/30 text-purple-400",
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white">Dashboard</h1>
        <p className="text-slate-400 mt-1">Non-profit Organizations Crawler — adoptapet.com</p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {loading
          ? Array(4).fill(0).map((_, i) => (
              <div key={i} className="card p-5 animate-pulse h-28" />
            ))
          : statCards.map(({ label, value, icon: Icon, color }) => (
              <div key={label} className={`card p-5 border ${colorMap[color]}`}>
                <div className="flex items-center justify-between mb-3">
                  <p className="text-xs text-slate-400 font-medium uppercase tracking-wider">{label}</p>
                  <Icon size={16} className="opacity-60" />
                </div>
                <p className="text-3xl font-bold text-white">{value?.toLocaleString()}</p>
              </div>
            ))}
      </div>

      {/* Top States */}
      {stats?.by_state && Object.keys(stats.by_state).length > 0 && (
        <div className="card p-6">
          <div className="flex items-center gap-2 mb-5">
            <TrendingUp size={16} className="text-blue-400" />
            <h2 className="font-semibold text-white">Top States by Organizations</h2>
          </div>
          <div className="space-y-3">
            {Object.entries(stats.by_state).map(([state, count]) => {
              const pct = stats.total_organizations > 0 ? (count / stats.total_organizations) * 100 : 0;
              return (
                <div key={state} className="flex items-center gap-3">
                  <span className="text-sm text-slate-400 w-28 shrink-0">{state}</span>
                  <div className="flex-1 bg-slate-800 rounded-full h-2">
                    <div className="bg-blue-500 h-2 rounded-full transition-all" style={{ width: `${pct}%` }} />
                  </div>
                  <span className="text-sm text-slate-300 w-12 text-right">{count}</span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link href="/crawler" className="card p-5 hover:border-blue-700/50 transition-colors group cursor-pointer">
          <p className="font-semibold text-white group-hover:text-blue-400 transition-colors">🤖 Start Crawling</p>
          <p className="text-sm text-slate-500 mt-1">Collect new organizations from adoptapet.com</p>
        </Link>
        <Link href="/organizations" className="card p-5 hover:border-emerald-700/50 transition-colors group cursor-pointer">
          <p className="font-semibold text-white group-hover:text-emerald-400 transition-colors">📋 View Organizations</p>
          <p className="text-sm text-slate-500 mt-1">Browse, filter, and manage collected data</p>
        </Link>
        <div className="card p-5 hover:border-slate-600 transition-colors group cursor-pointer" onClick={() => sheetApi.downloadOrgs()}>
          <p className="font-semibold text-white group-hover:text-yellow-400 transition-colors">⬇️ Download Excel</p>
          <p className="text-sm text-slate-500 mt-1">Export organizations to .xlsx file</p>
        </div>
      </div>
    </div>
  );
}
