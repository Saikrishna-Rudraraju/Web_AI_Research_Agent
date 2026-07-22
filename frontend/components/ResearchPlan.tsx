import { ResearchPlan } from "@/lib/types";

export default function ResearchPlanView({ plan }: { plan: ResearchPlan }) {
  return (
    <div className="rounded-lg border border-[var(--rule)] bg-[var(--card)] p-4 space-y-3">
      <div>
        <p className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-1.5">
          Search queries
        </p>
        <div className="flex flex-wrap gap-1.5">
          {plan.search_queries.map((q, i) => (
            <span key={i} className="text-xs font-mono bg-[var(--paper)] border border-[var(--rule)] rounded-full px-2.5 py-1">
              {q}
            </span>
          ))}
        </div>
      </div>
      {plan.comparison_categories.length > 0 && (
        <div>
          <p className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-1.5">
            Comparing on
          </p>
          <div className="flex flex-wrap gap-1.5">
            {plan.comparison_categories.map((c, i) => (
              <span key={i} className="text-xs bg-teal-50 text-[var(--teal-deep)] rounded-full px-2.5 py-1">
                {c}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
