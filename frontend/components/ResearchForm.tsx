"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { createResearch } from "@/lib/api";

const EXAMPLES = [
  "Compare React and Vue for an early-stage startup",
  "Research the most common use cases for vector databases",
  "Find the main differences between FastAPI and Django",
];

export default function ResearchForm() {
  const router = useRouter();
  const [question, setQuestion] = useState("");
  const [sourceLimit, setSourceLimit] = useState(5);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) {
      setError("Enter a research question to continue.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      const run = await createResearch(question.trim(), sourceLimit);
      router.push(`/research/${run.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Try again.");
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div>
        <label htmlFor="question" className="block text-sm font-medium text-[var(--ink-soft)] mb-2">
          What do you want researched?
        </label>
        <textarea
          id="question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          maxLength={500}
          rows={3}
          placeholder="e.g. Compare three open-source authentication libraries"
          className="w-full rounded-lg border border-[var(--rule)] bg-[var(--card)] px-4 py-3 text-base
                     placeholder:text-gray-400 focus:border-[var(--teal)] outline-none resize-none"
        />
        <div className="mt-2 flex flex-wrap gap-2">
          {EXAMPLES.map((ex) => (
            <button
              type="button"
              key={ex}
              onClick={() => setQuestion(ex)}
              className="text-xs font-mono text-[var(--ink-soft)] border border-[var(--rule)] rounded-full
                         px-3 py-1 hover:border-[var(--teal)] hover:text-[var(--teal-deep)] transition-colors"
            >
              {ex}
            </button>
          ))}
        </div>
      </div>

      <div className="flex items-center gap-3">
        <label htmlFor="sourceLimit" className="text-sm font-medium text-[var(--ink-soft)]">
          Max sources
        </label>
        <select
          id="sourceLimit"
          value={sourceLimit}
          onChange={(e) => setSourceLimit(Number(e.target.value))}
          className="rounded-md border border-[var(--rule)] bg-[var(--card)] px-3 py-1.5 text-sm font-mono"
        >
          {[3, 5, 7, 10].map((n) => (
            <option key={n} value={n}>
              {n}
            </option>
          ))}
        </select>
      </div>

      {error && <p className="text-sm text-[var(--danger)]">{error}</p>}

      <button
        type="submit"
        disabled={submitting}
        className="inline-flex items-center gap-2 rounded-lg bg-[var(--teal)] px-5 py-3 text-white font-medium
                   hover:bg-[var(--teal-deep)] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {submitting ? "Starting research…" : "Start research"}
      </button>
    </form>
  );
}
