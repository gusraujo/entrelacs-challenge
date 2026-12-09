import type { ReactNode } from "react";

import { useAuth } from "../services/auth";

export function Layout({ children }: { children: ReactNode }) {
  const { me, signOut } = useAuth();
  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <p className="font-semibold text-teal-800">Wellbeing Portal</p>
          {me && (
            <div className="flex items-center gap-3 text-sm">
              <span className="text-slate-600">
                {me.full_name} · {me.organization_name}
                {me.team_name ? ` · ${me.team_name}` : " · HR"}
              </span>
              <button type="button" onClick={signOut} className="btn-secondary">
                Sign out
              </button>
            </div>
          )}
        </div>
      </header>
      <main className="mx-auto max-w-4xl px-4 py-6 sm:py-10">{children}</main>
    </div>
  );
}

export function Loading({ label = "Loading…" }: { label?: string }) {
  return (
    <p role="status" className="flex items-center gap-2 py-8 text-slate-600">
      <span aria-hidden className="size-4 animate-spin rounded-full border-2 border-slate-300 border-t-teal-700" />
      {label}
    </p>
  );
}

export function Alert({
  tone = "error",
  children,
  action,
}: {
  tone?: "error" | "info" | "success";
  children: ReactNode;
  action?: ReactNode;
}) {
  const styles = {
    error: "border-red-300 bg-red-50 text-red-900",
    info: "border-slate-300 bg-slate-100 text-slate-800",
    success: "border-teal-300 bg-teal-50 text-teal-900",
  }[tone];
  return (
    <div role={tone === "error" ? "alert" : "status"} className={`flex flex-wrap items-center justify-between gap-3 rounded-lg border px-4 py-3 text-sm ${styles}`}>
      <div>{children}</div>
      {action}
    </div>
  );
}

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-xl border border-slate-200 bg-white p-5 shadow-sm ${className}`}>{children}</section>;
}

export function formatDate(iso: string) {
  return new Date(iso).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" });
}
