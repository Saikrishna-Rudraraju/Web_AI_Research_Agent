"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { listResearch } from "@/lib/api";
import { ResearchRunListItem } from "@/lib/types";
import StatusBadge from "@/components/StatusBadge";

export default function HistoryPage() {
  const [runs, setRuns] = useState<ResearchRunListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listResearch()
      .then(setRuns)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load history."));
  }, []);

  return (
    <div className="max-w-3xl mx-auto px-6 py-12">
      <h1 className="font-display text-2xl font-700 text-[var(--ink)] mb-8">Research history</h1>

      {error && <p className="text-[var(--danger)] text-sm">{error}</p>}

      {runs && runs.length === 0 && (
        <div className="rounded-lg border border-dashed border-[var(--rule)] p-10 text-center">
          <p className="text-[var(--ink-soft)]">No research runs yet.</p>
          <Link href="/" className="text-[var(--teal-deep)] font-medium hover:underline mt-2 inline-block">
            Start your first one →
          </Link>
        </div>
      )}

      {runs && runs.length > 0 && (
        <ul className="divide-y divide-[var(--rule)] rounded-lg border border-[var(--rule)] overflow-hidden bg-[var(--card)]">
          {runs.map((run) => (
            <li key={run.id}>
              <Link
                href={`/research/${run.id}`}
                className="flex items-center justify-between gap-4 px-5 py-4 hover:bg-[var(--paper)] transition-colors"
              >
                <div className="min-w-0">
                  <p className="text-[var(--ink)] font-medium truncate">{run.question}</p>
                  <p className="text-xs font-mono text-[var(--ink-soft)] mt-1">
                    {new Date(run.created_at).toLocaleString()} · {run.source_count} sources
                  </p>
                </div>
                <StatusBadge status={run.status} />
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
