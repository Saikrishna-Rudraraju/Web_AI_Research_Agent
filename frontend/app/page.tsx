import ResearchForm from "@/components/ResearchForm";

export default function HomePage() {
  return (
    <div className="max-w-2xl mx-auto px-6 py-16">
      <p className="font-mono text-xs uppercase tracking-widest text-[var(--teal-deep)] mb-3">
        Plan · Search · Read · Cite
      </p>
      <h1 className="font-display text-4xl font-700 tracking-tight text-[var(--ink)] mb-4">
        Ask a question.
        <br />
        Watch it research the web.
      </h1>
      <p className="text-[var(--ink-soft)] mb-10 leading-relaxed">
        This agent turns your question into a search plan, browses real webpages,
        extracts what matters, and writes a cited report — showing every step
        along the way.
      </p>
      <ResearchForm />
    </div>
  );
}
