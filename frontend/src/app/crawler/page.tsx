"use client";
import { useEffect, useState, useRef, useCallback } from "react";
import { locApi, crawlerApi } from "@/lib/api";
import { CrawlStatus } from "@/types";
import { Play, Square, RefreshCw, ChevronDown, CheckCircle2, AlertCircle } from "lucide-react";
import toast from "react-hot-toast";
import clsx from "clsx";

interface LogEntry { level: string; message: string; }
interface FoundOrg { Name: string; Email?: string; City?: string; State?: string; "Organization Type"?: string; }

export default function CrawlerPage() {
  const [states, setStates] = useState<{ code: string; name: string }[]>([]);
  const [postalCodes, setPostalCodes] = useState<string[]>([]);
  const [selectedState, setSelectedState] = useState("");
  const [selectedPostals, setSelectedPostals] = useState<string[]>([]);
  const [customPostals, setCustomPostals] = useState("");
  const [radius, setRadius] = useState(25);
  const [requireEmail, setRequireEmail] = useState(true);
  const [delay, setDelay] = useState(1.5);
  const [maxPostals, setMaxPostals] = useState(10);

  const [running, setRunning] = useState(false);
  const [status, setStatus] = useState<CrawlStatus | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [found, setFound] = useState<FoundOrg[]>([]);
  const [savedCount, setSavedCount] = useState(0);
  const [progress, setProgress] = useState({ current: 0, total: 0, postal: "" });

  const logsEndRef = useRef<HTMLDivElement>(null);
  const eventSourceRef = useRef<EventSource | null>(null);

  useEffect(() => {
    locApi.getStates().then(setStates);
    // Poll status every 3s
    const iv = setInterval(async () => {
      if (!running) {
        const s = await crawlerApi.status().catch(() => null);
        if (s) setStatus(s);
      }
    }, 3000);
    return () => clearInterval(iv);
  }, [running]);

  useEffect(() => {
    if (selectedState) {
      locApi.getPostalCodes(selectedState).then(setPostalCodes);
      setSelectedPostals([]);
    } else {
      setPostalCodes([]);
    }
  }, [selectedState]);

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs]);

  const getPostalList = (): string[] => {
    const custom = customPostals
      .split(/[\n,\s]+/)
      .map(s => s.trim())
      .filter(s => /^\d{5}$/.test(s));

    const fromState = selectedPostals.length > 0
      ? selectedPostals
      : postalCodes.slice(0, maxPostals);

    const all = [...new Set([...custom, ...fromState])];
    return all.slice(0, 100);
  };

  const handleStart = () => {
    const postals = getPostalList();
    if (postals.length === 0) {
      toast.error("Select a state or enter postal codes");
      return;
    }

    setRunning(true);
    setLogs([]);
    setFound([]);
    setSavedCount(0);
    setProgress({ current: 0, total: postals.length, postal: "" });

    addLog(`🚀 Starting crawl: ${postals.length} postal codes, radius ${radius}mi`, "info");

    // Build SSE URL  
    const params = new URLSearchParams();
    postals.forEach(p => params.append("postal_codes", p));

    // Use fetch with SSE manually because EventSource doesn't support POST
    const ctrl = new AbortController();
    eventSourceRef.current = null;

    const body = {
      postal_codes: postals,
      radius,
      require_email: requireEmail,
      delay,
    };

    fetch("/api/crawler/start-stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: ctrl.signal,
    })
      .then(async (res) => {
        const reader = res.body!.getReader();
        const decoder = new TextDecoder();
        let buf = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buf += decoder.decode(value, { stream: true });
          const parts = buf.split("\n\n");
          buf = parts.pop() || "";

          for (const part of parts) {
            const line = part.replace(/^data: /, "").trim();
            if (!line) continue;
            try {
              const evt = JSON.parse(line);
              handleEvent(evt);
            } catch {}
          }
        }
      })
      .catch((e) => {
        if (e.name !== "AbortError") {
          addLog(`Connection error: ${e.message}`, "error");
        }
      })
      .finally(() => {
        setRunning(false);
        addLog("✅ Stream ended", "info");
      });

    (eventSourceRef as any).current = { abort: () => ctrl.abort() };
  };

  const handleEvent = (evt: Record<string, unknown>) => {
    if (evt.type === "progress") {
      setProgress({
        current: evt.progress as number,
        total: evt.total as number,
        postal: evt.postal_code as string,
      });
      addLog(`📍 [${evt.progress}/${evt.total}] Postal: ${evt.postal_code} — found so far: ${evt.found}`, "info");
    } else if (evt.type === "organization") {
      const org = evt.organization as FoundOrg;
      setFound(prev => [org, ...prev].slice(0, 200));
      addLog(`  ✅ ${org.Name} | ${org.Email || "no email"} | ${org.City || ""}, ${org.State || ""}`, "success");
    } else if (evt.type === "complete") {
      addLog(`🎉 Complete! Found ${evt.found} orgs, ${evt.errors} errors`, "info");
      toast.success(`Crawl complete! Found ${evt.found} organizations`);
    } else if (evt.type === "saved") {
      setSavedCount(evt.count as number);
      addLog(`💾 Saved ${evt.count} new organizations to Excel`, "info");
    }
  };

  const addLog = (message: string, level: string) => {
    setLogs(prev => [...prev, { level, message }].slice(-500));
  };

  const handleStop = async () => {
    (eventSourceRef as any).current?.abort?.();
    await crawlerApi.stop();
    setRunning(false);
    toast("Crawl stopped");
  };

  const pct = progress.total > 0 ? Math.round((progress.current / progress.total) * 100) : 0;

  return (
    <div className="max-w-6xl space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-white">Crawler</h1>
        <p className="text-slate-400 text-sm mt-0.5">
          Collect Non-profit Organizations from adoptapet.com
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Config panel */}
        <div className="lg:col-span-1 space-y-4">
          <div className="card p-5 space-y-4">
            <h2 className="font-semibold text-white text-sm uppercase tracking-wider">Configuration</h2>

            {/* State selector */}
            <div>
              <label className="label">Select State</label>
              <select className="input" value={selectedState} onChange={e => setSelectedState(e.target.value)} disabled={running}>
                <option value="">— Choose State —</option>
                {states.map(s => <option key={s.code} value={s.code}>{s.name} ({s.code})</option>)}
              </select>
            </div>

            {/* Max postal codes */}
            {selectedState && (
              <div>
                <label className="label">Max Postal Codes from State</label>
                <input
                  type="number" min={1} max={100}
                  className="input" value={maxPostals}
                  onChange={e => setMaxPostals(Number(e.target.value))}
                  disabled={running}
                />
                <p className="text-xs text-slate-500 mt-1">{postalCodes.length} available in {selectedState}</p>
              </div>
            )}

            {/* Custom postal codes */}
            <div>
              <label className="label">Custom Postal Codes (optional)</label>
              <textarea
                rows={3}
                className="input resize-none font-mono text-xs"
                placeholder={"97124\n90210\n10001"}
                value={customPostals}
                onChange={e => setCustomPostals(e.target.value)}
                disabled={running}
              />
            </div>

            {/* Radius */}
            <div>
              <label className="label">Search Radius (miles)</label>
              <select className="input" value={radius} onChange={e => setRadius(Number(e.target.value))} disabled={running}>
                {[10, 25, 50, 75, 100].map(r => <option key={r} value={r}>{r} miles</option>)}
              </select>
            </div>

            {/* Delay */}
            <div>
              <label className="label">Delay between requests (sec)</label>
              <input type="number" step="0.5" min={0.5} max={5} className="input" value={delay}
                onChange={e => setDelay(Number(e.target.value))} disabled={running} />
            </div>

            {/* Require email */}
            <label className="flex items-center gap-3 cursor-pointer">
              <input type="checkbox" checked={requireEmail}
                onChange={e => setRequireEmail(e.target.checked)} disabled={running}
                className="w-4 h-4 accent-blue-500" />
              <span className="text-sm text-slate-300">Only save orgs with email</span>
            </label>

            {/* Preview */}
            <div className="bg-slate-800/50 rounded-lg p-3 text-xs text-slate-400">
              Will crawl <strong className="text-white">{getPostalList().length}</strong> postal codes
              {getPostalList().length > 0 && (
                <div className="mt-1 font-mono text-[10px] text-slate-500 truncate">
                  {getPostalList().slice(0, 5).join(", ")}{getPostalList().length > 5 ? "..." : ""}
                </div>
              )}
            </div>

            {/* Control buttons */}
            <div className="flex gap-2 pt-1">
              {!running ? (
                <button className="btn-primary flex-1" onClick={handleStart}>
                  <Play size={14} /> Start Crawl
                </button>
              ) : (
                <button className="btn-danger flex-1" onClick={handleStop}>
                  <Square size={14} /> Stop
                </button>
              )}
            </div>
          </div>

          {/* Stats */}
          <div className="card p-4 space-y-3">
            <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Session Stats</h2>
            <div className="grid grid-cols-2 gap-3 text-center">
              <div className="bg-slate-800/50 rounded-lg p-3">
                <p className="text-2xl font-bold text-emerald-400">{found.length}</p>
                <p className="text-[10px] text-slate-500 mt-0.5">Found</p>
              </div>
              <div className="bg-slate-800/50 rounded-lg p-3">
                <p className="text-2xl font-bold text-blue-400">{savedCount}</p>
                <p className="text-[10px] text-slate-500 mt-0.5">Saved New</p>
              </div>
            </div>
            {running && (
              <div>
                <div className="flex justify-between text-xs text-slate-400 mb-1">
                  <span>Progress</span>
                  <span>{pct}%</span>
                </div>
                <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-blue-500 rounded-full transition-all duration-500"
                    style={{ width: `${pct}%` }}
                  />
                </div>
                {progress.postal && (
                  <p className="text-[10px] text-slate-500 mt-1">📍 {progress.postal}</p>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Right panel */}
        <div className="lg:col-span-2 space-y-4">
          {/* Log console */}
          <div className="card overflow-hidden">
            <div className="flex items-center justify-between px-4 py-3 border-b border-slate-800 bg-slate-800/30">
              <div className="flex items-center gap-2">
                <div className={clsx("w-2 h-2 rounded-full", running ? "bg-emerald-400 animate-pulse" : "bg-slate-600")} />
                <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider">Crawl Log</span>
              </div>
              <button className="text-slate-500 hover:text-slate-300 text-xs" onClick={() => setLogs([])}>Clear</button>
            </div>
            <div className="h-64 overflow-y-auto p-3 font-mono text-[11px] space-y-0.5 bg-slate-950/50">
              {logs.length === 0 ? (
                <p className="text-slate-600 italic">Waiting for crawl to start...</p>
              ) : (
                logs.map((l, i) => (
                  <div key={i} className={clsx(
                    "leading-relaxed",
                    l.level === "error" ? "text-red-400" :
                    l.level === "success" ? "text-emerald-400" :
                    l.message.includes("⛔") ? "text-yellow-400" :
                    "text-slate-400"
                  )}>
                    {l.message}
                  </div>
                ))
              )}
              <div ref={logsEndRef} />
            </div>
          </div>

          {/* Found organizations */}
          <div className="card overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-800 bg-slate-800/30">
              <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Found Organizations ({found.length})
              </span>
            </div>
            <div className="h-80 overflow-y-auto">
              {found.length === 0 ? (
                <div className="flex items-center justify-center h-full text-slate-600 text-sm">
                  Organizations found during crawl will appear here
                </div>
              ) : (
                <table className="w-full text-xs">
                  <thead className="sticky top-0 bg-slate-900">
                    <tr className="border-b border-slate-800">
                      <th className="text-left px-4 py-2 text-slate-500 font-medium">Name</th>
                      <th className="text-left px-4 py-2 text-slate-500 font-medium">Email</th>
                      <th className="text-left px-4 py-2 text-slate-500 font-medium">Location</th>
                      <th className="text-left px-4 py-2 text-slate-500 font-medium">Type</th>
                    </tr>
                  </thead>
                  <tbody>
                    {found.map((org, i) => (
                      <tr key={i} className="border-b border-slate-800/30 hover:bg-slate-800/20">
                        <td className="px-4 py-2 font-medium text-white max-w-[160px] truncate">{org.Name}</td>
                        <td className="px-4 py-2 text-blue-400 max-w-[160px] truncate">{org.Email || <span className="text-slate-600">—</span>}</td>
                        <td className="px-4 py-2 text-slate-400">{[org.City, org.State].filter(Boolean).join(", ") || "—"}</td>
                        <td className="px-4 py-2">
                          {org["Organization Type"] && (
                            <span className="badge-blue">{org["Organization Type"]}</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
