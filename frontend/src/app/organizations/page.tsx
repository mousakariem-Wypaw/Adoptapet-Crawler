"use client";
import { useEffect, useState, useCallback } from "react";
import { orgApi, sheetApi } from "@/lib/api";
import { Organization, PaginatedResponse } from "@/types";
import { Plus, Search, Trash2, Edit2, Mail, Globe, Phone, Download, RefreshCw, ChevronLeft, ChevronRight, X } from "lucide-react";
import { OrgModal } from "@/components/ui/OrgModal";
import toast from "react-hot-toast";
import clsx from "clsx";

export default function OrganizationsPage() {
  const [data, setData] = useState<PaginatedResponse<Organization> | null>(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [stateFilter, setStateFilter] = useState("");
  const [emailFilter, setEmailFilter] = useState<"" | "true" | "false">("");
  const [page, setPage] = useState(1);
  const [modal, setModal] = useState<{ open: boolean; org?: Organization | null }>({ open: false });

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = { page, limit: 50 };
      if (search) params.search = search;
      if (stateFilter) params.state = stateFilter;
      if (emailFilter) params.has_email = emailFilter === "true";
      const result = await orgApi.getAll(params);
      setData(result);
    } catch {
      toast.error("Failed to load organizations");
    } finally {
      setLoading(false);
    }
  }, [page, search, stateFilter, emailFilter]);

  useEffect(() => { load(); }, [load]);

  // Debounce search
  useEffect(() => {
    const t = setTimeout(() => setPage(1), 400);
    return () => clearTimeout(t);
  }, [search, stateFilter, emailFilter]);

  const handleDelete = async (id: number, name: string) => {
    if (!confirm(`Delete "${name}"?`)) return;
    try {
      await orgApi.delete(id);
      toast.success("Deleted");
      load();
    } catch {
      toast.error("Delete failed");
    }
  };

  const orgs = data?.data || [];

  return (
    <div className="max-w-full space-y-5">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Organizations</h1>
          <p className="text-slate-400 text-sm mt-0.5">
            {data ? `${data.total.toLocaleString()} total` : "Loading..."}
          </p>
        </div>
        <div className="flex gap-2">
          <button className="btn-ghost" onClick={() => sheetApi.downloadOrgs()}>
            <Download size={14} /> Export Excel
          </button>
          <button className="btn-primary" onClick={() => setModal({ open: true, org: null })}>
            <Plus size={14} /> Add
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="card p-4 flex flex-wrap gap-3">
        <div className="flex items-center gap-2 bg-slate-800 rounded-lg px-3 py-2 flex-1 min-w-48">
          <Search size={14} className="text-slate-500" />
          <input
            className="bg-transparent text-sm text-slate-100 placeholder-slate-500 outline-none flex-1"
            placeholder="Search name, city, email..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          {search && <button onClick={() => setSearch("")}><X size={12} className="text-slate-500" /></button>}
        </div>
        <input
          className="input w-36"
          placeholder="State (e.g. CA)"
          value={stateFilter}
          onChange={(e) => setStateFilter(e.target.value.toUpperCase())}
          maxLength={2}
        />
        <select
          className="input w-40"
          value={emailFilter}
          onChange={(e) => setEmailFilter(e.target.value as "" | "true" | "false")}
        >
          <option value="">All Email</option>
          <option value="true">Has Email</option>
          <option value="false">No Email</option>
        </select>
        <button className="btn-ghost" onClick={load}>
          <RefreshCw size={14} />
        </button>
      </div>

      {/* Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-800/50">
                <th className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider">Name</th>
                <th className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider">Email</th>
                <th className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider">Phone</th>
                <th className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider">Location</th>
                <th className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider">Type</th>
                <th className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider">Pets</th>
                <th className="text-left px-4 py-3 text-slate-400 font-semibold text-xs uppercase tracking-wider">Links</th>
                <th className="px-4 py-3" />
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array(8).fill(0).map((_, i) => (
                  <tr key={i} className="border-b border-slate-800/50">
                    {Array(8).fill(0).map((_, j) => (
                      <td key={j} className="px-4 py-3">
                        <div className="h-4 bg-slate-800 rounded animate-pulse" style={{ width: `${60 + Math.random() * 40}%` }} />
                      </td>
                    ))}
                  </tr>
                ))
              ) : orgs.length === 0 ? (
                <tr>
                  <td colSpan={8} className="text-center py-16 text-slate-500">
                    No organizations found
                  </td>
                </tr>
              ) : (
                orgs.map((org, i) => (
                  <tr
                    key={org.ID || i}
                    className="border-b border-slate-800/40 hover:bg-slate-800/30 transition-colors group"
                  >
                    <td className="px-4 py-3">
                      <p className="font-medium text-white max-w-[200px] truncate">{org.Name}</p>
                      {org.Status && (
                        <span className={clsx("badge mt-0.5 text-[10px]",
                          org.Status === "Active" ? "badge-green" : "badge-gray"
                        )}>{org.Status}</span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      {org.Email ? (
                        <a href={`mailto:${org.Email}`} className="text-blue-400 hover:underline flex items-center gap-1 max-w-[180px] truncate">
                          <Mail size={11} /> {org.Email}
                        </a>
                      ) : (
                        <span className="text-slate-600 text-xs">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-slate-300 text-xs whitespace-nowrap">
                      {org.Phone || <span className="text-slate-600">—</span>}
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-300">
                      {[org.City, org.State].filter(Boolean).join(", ") || <span className="text-slate-600">—</span>}
                    </td>
                    <td className="px-4 py-3">
                      {org["Organization Type"] ? (
                        <span className="badge-blue text-[10px]">{org["Organization Type"]}</span>
                      ) : <span className="text-slate-600 text-xs">—</span>}
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-400 max-w-[120px] truncate">
                      {org["Pet Types"] || <span className="text-slate-600">—</span>}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-2">
                        {org.Website && (
                          <a href={org.Website} target="_blank" rel="noreferrer" className="text-slate-500 hover:text-blue-400 transition-colors">
                            <Globe size={13} />
                          </a>
                        )}
                        {org["Source URL"] && (
                          <a href={org["Source URL"]} target="_blank" rel="noreferrer" className="text-slate-500 hover:text-orange-400 transition-colors text-[10px] font-medium">
                            AP
                          </a>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        <button
                          className="p-1.5 rounded hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
                          onClick={() => setModal({ open: true, org })}
                        >
                          <Edit2 size={13} />
                        </button>
                        <button
                          className="p-1.5 rounded hover:bg-red-900/40 text-slate-400 hover:text-red-400 transition-colors"
                          onClick={() => handleDelete(org.ID!, org.Name)}
                        >
                          <Trash2 size={13} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {data && data.pages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-slate-800">
            <p className="text-xs text-slate-500">
              Page {data.page} of {data.pages} ({data.total} records)
            </p>
            <div className="flex gap-2">
              <button className="btn-ghost py-1.5" onClick={() => setPage(p => p - 1)} disabled={page <= 1}>
                <ChevronLeft size={14} />
              </button>
              <button className="btn-ghost py-1.5" onClick={() => setPage(p => p + 1)} disabled={page >= data.pages}>
                <ChevronRight size={14} />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Modal */}
      {modal.open && (
        <OrgModal
          org={modal.org}
          onClose={() => setModal({ open: false })}
          onSaved={load}
        />
      )}
    </div>
  );
}
