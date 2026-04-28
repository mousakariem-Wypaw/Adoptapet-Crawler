"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, Building2, MapPin, Bot, Download } from "lucide-react";
import clsx from "clsx";

const links = [
  { href: "/", label: "Dashboard", icon: Home },
  { href: "/organizations", label: "Organizations", icon: Building2 },
  { href: "/locations", label: "US Locations", icon: MapPin },
  { href: "/crawler", label: "Crawler", icon: Bot },
];

export function Sidebar() {
  const path = usePathname();
  return (
    <aside className="w-60 bg-slate-900 border-r border-slate-800 flex flex-col">
      {/* Logo */}
      <div className="px-5 py-5 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white font-bold text-sm">AP</div>
          <div>
            <p className="text-sm font-bold text-white leading-tight">AdoptAPet</p>
            <p className="text-[10px] text-slate-500 uppercase tracking-wider">Crawler</p>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 p-3 space-y-1">
        {links.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            className={clsx(
              "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all",
              path === href
                ? "bg-blue-600/20 text-blue-400 border border-blue-600/30"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-800"
            )}
          >
            <Icon size={16} />
            {label}
          </Link>
        ))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-slate-800">
        <p className="text-[10px] text-slate-600 text-center">
          Data from adoptapet.com
        </p>
      </div>
    </aside>
  );
}
