"use client";
import { useEffect, useState, useCallback } from "react";
import { locApi, sheetApi } from "@/lib/api";
import { Location } from "@/types";
import { Search, Download, ChevronLeft, ChevronRight, X } from "lucide-react";

export default function LocationsPage() {
  const [data, setData] = useState<{ total: number; page: number; pages: number; data: Location[] } | null>(null);
  const [states, setStates] = useState<{ code: string; name: string }[]>([]);
  const [loading, setLoading] = useState(true);
  const [stateFilter, setStateFilter] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = { page, limit: 100 };
      if (stateFilter) params.state = stateFilter;
      const result = await locApi.getAll(params);
      setData(result);
    } finally {
      setLoading(false);
    }
  }, [page, stateFilter]);

  useEffect(() => {
    locApi.getStates().then(setStates);
  }, []);

  useEffect(() => { load(); }, [load]);
  useEffect(() => { setPage(1); }, [stateFilter]);

  const rows = data?.data || [];
  const filtered = search
    ? rows.filter(r =>
        r.City?.toLowerCase().includes(search.toLowerCase()) ||
        r["Postal Code"]?.includes(search) ||
        r["State Name"]?.toLowerCase().includes(search.toLowerCase())
      )
    : rows;

  return (
    <div className="max-w-full space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">US Locations</h1>
          <p className="text-slate-400 text-sm mt-0.5">States, Cities & Postal Codes</p>
        </div>
        <button className="btn-ghost" onClick={() => sheetApi.downloadLocs()}>
          <Download size={14} /> Export Excel
        </button>
      </div>

      {/* Filters */}
      <div className="card p-4 flex flex-wrap gap-3">
        <div className="flex items-center gap-2 bg-slate-800 rounded-lg px-3 py-2 flex-1 min-w-48">
          <Search size={14} className="text-slate-500" />
          <input
            className="bg-transparent text-sm text-slate-100 placeholder-slate-500 outline-none flex-1"
            placeholder="Search city, postal code..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          {search && <button onClick={() => setSearch("")}><X size={12} className="text-slate-500" /></button>}
        </div>
        <select
          className="input w-48"
          value={stateFilter}
          onChange={(e) => setStateFilter(e.target.value)}
        >
          <option value="">All States</option>
          {states.map(s => (
            <option key={s.code} value={s.code}>{s.name} ({s.code})</option>
          ))}
        </select>
      </div>

      {/* Stats bar */}
      {data && (
        <div className="flex gap-4 text-sm text-slate-400">
          <span>Total: <strong className="text-white">{data.total}</strong></span>
          {stateFilter && <span>State: <strong className="text-blue-400">{stateFilter}</strong></span>}
          {search && <span>Filtered: <strong className="text-white">{filtered.length}</strong></span>}
        </div>
      )}

      {/* Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-800/50">
                {["State Code", "State Name", "City", "Postal Code", "County", "Lat", "Lon", "Timezone"].map(h => (
                  <th key={h} className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider whitespace-nowrap">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array(10).fill(0).map((_, i) => (
                  <tr key={i} className="border-b border-slate-800/50">
                    {Array(8).fill(0).map((_, j) => (
                      <td key={j} className="px-4 py-3"><div className="h-4 bg-slate-800 rounded animate-pulse w-24" /></td>
                    ))}
                  </tr>
                ))
              ) : filtered.length === 0 ? (
                <tr><td colSpan={8} className="text-center py-16 text-slate-500">No locations found</td></tr>
              ) : (
                filtered.map((loc, i) => (
                  <tr key={i} className="border-b border-slate-800/40 hover:bg-slate-800/30 transition-colors">
                    <td className="px-4 py-2.5">
                      <span className="badge-blue">{loc["State Code"]}</span>
                    </td>
                    <td className="px-4 py-2.5 text-slate-300">{loc["State Name"]}</td>
                    <td className="px-4 py-2.5 font-medium text-white">{loc.City}</td>
                    <td className="px-4 py-2.5 font-mono text-xs text-emerald-400">{loc["Postal Code"]}</td>
                    <td className="px-4 py-2.5 text-slate-400 text-xs">{loc.County || "—"}</td>
                    <td className="px-4 py-2.5 text-slate-500 text-xs">{loc.Latitude ? Number(loc.Latitude).toFixed(4) : "—"}</td>
                    <td className="px-4 py-2.5 text-slate-500 text-xs">{loc.Longitude ? Number(loc.Longitude).toFixed(4) : "—"}</td>
                    <td className="px-4 py-2.5 text-slate-500 text-xs">{loc.Timezone || "—"}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        {/* Pagination */}
        {data && data.pages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-slate-800">
            <p className="text-xs text-slate-500">Page {data.page} of {data.pages}</p>
            <div className="flex gap-2">
              <button className="btn-ghost py-1.5" onClick={() => setPage(p => p - 1)} disabled={page <= 1}><ChevronLeft size={14} /></button>
              <button className="btn-ghost py-1.5" onClick={() => setPage(p => p + 1)} disabled={page >= data.pages}><ChevronRight size={14} /></button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
