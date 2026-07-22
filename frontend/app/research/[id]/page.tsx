"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams } from "next/navigation";
import { getResearch } from "@/lib/api";
import { subscribeToResearchEvents } from "@/lib/events";
import { ResearchRun, ProgressEvent } from "@/lib/types";
import StatusBadge from "@/components/StatusBadge";
import ResearchTimeline from "@/components/ResearchTimeline";
import ResearchPlanView from "@/components/ResearchPlan";
import SourceList from "@/components/SourceList";
import ReportViewer from "@/components/ReportViewer";

export default function ResearchDetailPage() {
  const params = useParams<{ id: string }>();
  const runId = params.id;

  const [run, setRun] = useState<ResearchRun | null>(null);
  const [events, setEvents] = useState<ProgressEvent[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const data = await getResearch(runId);
      setRun(data);
    } catch (err) {
      setLoadError(err instanceof Error ? err.message : "Failed to load research run.");
    }
  }, [runId]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  useEffect(() => {
    const unsubscribe = subscribeToResearchEvents(
      runId,
      (event) => {
        setEvents((prev) => [...prev, event]);
      },
      () => {
        refresh();
      }
    );
    return unsubscribe;
  }, [runId, refresh]);

  if (loadError) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-16">
        <p className="text-[var(--danger)]">{loadError}</p>
      </div>
    );
  }

  if (!run) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-16">
        <p className="text-[var(--ink-soft)] font-mono text-sm">Loading…</p>
      </div>
    );
  }

  const isDone = run.status === "completed" || run.status === "failed";

  return (
    <div className="max-w-3xl mx-auto px-6 py-12 space-y-10">
      <div>
        <div className="flex items-center gap-3 mb-3">
          <StatusBadge status={run.status} />
        </div>
        <h1 className="font-display text-2xl font-700 text-[var(--ink)] leading-snug">
          {run.question}
        </h1>
      </div>

      {run.plan && <ResearchPlanView plan={run.plan} />}

      {!isDone && (
        <section>
          <h2 className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-4">
            Progress
          </h2>
          <ResearchTimeline events={events} />
        </section>
      )}

      {run.status === "failed" && (
        <div className="rounded-lg border border-red-200 bg-red-50/40 p-4">
          <p className="text-sm text-[var(--danger)]">
            Research failed{run.error_message ? `: ${run.error_message}` : "."}
          </p>
        </div>
      )}

      {run.sources.length > 0 && (
        <section>
          <h2 className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-4">
            Sources ({run.sources.length})
          </h2>
          <SourceList sources={run.sources} />
        </section>
      )}

      {run.final_report && (
        <section className="pt-6 border-t border-[var(--rule)]">
          <ReportViewer report={run.final_report} runId={run.id} />
        </section>
      )}
    </div>
  );
}
