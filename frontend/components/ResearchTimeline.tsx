import { ProgressEvent } from "@/lib/types";

function iconFor(eventType: string): string {
  if (eventType.includes("run_created")) return "○";
  if (eventType.includes("plan")) return "◇";
  if (eventType.includes("search")) return "◎";
  if (eventType.includes("source_completed")) return "✓";
  if (eventType.includes("source_failed")) return "✕";
  if (eventType.includes("source")) return "◈";
  if (eventType.includes("report")) return "▤";
  if (eventType.includes("run_completed")) return "●";
  if (eventType.includes("run_failed")) return "✕";
  return "·";
}

export default function ResearchTimeline({ events }: { events: ProgressEvent[] }) {
  if (events.length === 0) {
    return <p className="text-sm text-[var(--ink-soft)] font-mono">Waiting for the agent to start…</p>;
  }

  return (
    <ol className="space-y-0">
      {events.map((event, i) => {
        const failed = event.event_type.includes("failed");
        return (
          <li key={i} className="ledger-line flex gap-4 pb-4 last:pb-0">
            <span
              className={`flex-none w-6 h-6 rounded-full border flex items-center justify-center text-xs font-mono
                ${
                  failed
                    ? "border-[var(--danger)] text-[var(--danger)]"
                    : "border-[var(--teal)] text-[var(--teal-deep)]"
                }`}
            >
              {iconFor(event.event_type)}
            </span>
            <div className="pt-0.5">
              <p className="text-sm text-[var(--ink)]">{event.message}</p>
              <p className="text-xs font-mono text-gray-400">{event.event_type}</p>
            </div>
          </li>
        );
      })}
    </ol>
  );
}
