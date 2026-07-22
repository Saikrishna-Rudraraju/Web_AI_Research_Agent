import { RunStatus } from "@/lib/types";

const LABELS: Record<RunStatus, string> = {
  pending: "Queued",
  planning: "Planning",
  searching: "Searching",
  browsing: "Reading sources",
  summarizing: "Summarizing",
  generating_report: "Writing report",
  completed: "Completed",
  failed: "Failed",
};

const COLORS: Record<RunStatus, string> = {
  pending: "bg-gray-100 text-gray-600",
  planning: "bg-amber-50 text-amber-700",
  searching: "bg-amber-50 text-amber-700",
  browsing: "bg-amber-50 text-amber-700",
  summarizing: "bg-amber-50 text-amber-700",
  generating_report: "bg-amber-50 text-amber-700",
  completed: "bg-teal-50 text-[var(--teal-deep)]",
  failed: "bg-red-50 text-[var(--danger)]",
};

export default function StatusBadge({ status }: { status: RunStatus }) {
  const isActive = !["completed", "failed", "pending"].includes(status);
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium font-mono ${COLORS[status]}`}
    >
      {isActive && (
        <span className="relative flex h-1.5 w-1.5">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-current opacity-60" />
          <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-current" />
        </span>
      )}
      {LABELS[status]}
    </span>
  );
}
