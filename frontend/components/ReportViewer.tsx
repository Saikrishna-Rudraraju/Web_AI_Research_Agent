import { FinalReport } from "@/lib/types";
import { exportUrl } from "@/lib/api";

export default function ReportViewer({ report, runId }: { report: FinalReport; runId: string }) {
  return (
    <div className="space-y-8">
      <div className="flex items-start justify-between gap-4">
        <h2 className="font-display text-2xl font-700 text-[var(--ink)]">{report.title}</h2>
        <div className="flex-none flex gap-2">
          <a
            href={exportUrl(runId, "markdown")}
            className="text-sm font-medium rounded-lg border border-[var(--rule)] px-4 py-2
                       hover:border-[var(--teal)] hover:text-[var(--teal-deep)] transition-colors"
          >
            ⬇ Markdown
          </a>
          <a
            href={exportUrl(runId, "pdf")}
            className="text-sm font-medium rounded-lg border border-[var(--rule)] px-4 py-2
                       hover:border-[var(--teal)] hover:text-[var(--teal-deep)] transition-colors"
          >
            ⬇ PDF
          </a>
        </div>
      </div>

      <section>
        <h3 className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-2">
          Executive summary
        </h3>
        <p className="text-[var(--ink)] leading-relaxed">{report.executive_summary}</p>
      </section>

      {report.key_findings.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-2">
            Key findings
          </h3>
          <ul className="space-y-2">
            {report.key_findings.map((point, i) => (
              <li key={i} className="flex gap-2 text-[var(--ink)]">
                <span className="text-[var(--teal)] flex-none">—</span>
                <span>{point}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {report.comparison_table.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-2">
            Comparison
          </h3>
          <div className="overflow-x-auto rounded-lg border border-[var(--rule)]">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-[var(--paper)]">
                  {Object.keys(report.comparison_table[0]).map((h) => (
                    <th key={h} className="text-left font-medium px-4 py-2 border-b border-[var(--rule)]">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {report.comparison_table.map((row, i) => (
                  <tr key={i} className="border-b last:border-0 border-[var(--rule)]">
                    {Object.values(row).map((v, j) => (
                      <td key={j} className="px-4 py-2 text-[var(--ink-soft)]">
                        {String(v)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <div className="grid sm:grid-cols-2 gap-6">
        {report.advantages.length > 0 && (
          <section>
            <h3 className="text-xs font-mono uppercase tracking-widest text-[var(--teal-deep)] mb-2">
              Advantages
            </h3>
            <ul className="space-y-1.5">
              {report.advantages.map((a, i) => (
                <li key={i} className="text-sm text-[var(--ink-soft)]">+ {a}</li>
              ))}
            </ul>
          </section>
        )}
        {report.disadvantages.length > 0 && (
          <section>
            <h3 className="text-xs font-mono uppercase tracking-widest text-[var(--danger)] mb-2">
              Disadvantages
            </h3>
            <ul className="space-y-1.5">
              {report.disadvantages.map((d, i) => (
                <li key={i} className="text-sm text-[var(--ink-soft)]">− {d}</li>
              ))}
            </ul>
          </section>
        )}
      </div>

      <section className="rounded-lg bg-[var(--paper)] border border-[var(--rule)] p-5">
        <h3 className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-2">
          Recommendation
        </h3>
        <p className="text-[var(--ink)] leading-relaxed">{report.recommendation}</p>
      </section>

      {report.source_references.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest text-[var(--ink-soft)] mb-2">
            Sources
          </h3>
          <ol className="space-y-1">
            {report.source_references.map((ref) => (
              <li key={ref.number} className="text-sm font-mono">
                <span className="text-gray-400">[{ref.number}]</span>{" "}
                <a href={ref.url} target="_blank" rel="noopener noreferrer" className="text-[var(--teal-deep)] hover:underline">
                  {ref.title}
                </a>
              </li>
            ))}
          </ol>
        </section>
      )}
    </div>
  );
}
