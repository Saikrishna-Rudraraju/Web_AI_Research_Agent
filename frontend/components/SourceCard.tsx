import { SourceOut } from "@/lib/types";

export default function SourceCard({ source, index }: { source: SourceOut; index: number }) {
  const failed = source.status === "failed";

  return (
    <div
      className={`rounded-lg border p-4 ${
        failed ? "border-red-200 bg-red-50/40" : "border-[var(--rule)] bg-[var(--card)]"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-mono text-gray-400 mb-1">Source {index + 1}</p>
          <h3 className="font-medium text-[var(--ink)] truncate">
            {source.title || source.url}
          </h3>
          <a
            href={source.url}
            target="_blank"
            rel="noopener noreferrer"
            className="text-xs font-mono text-[var(--teal-deep)] hover:underline break-all"
          >
            {source.url}
          </a>
        </div>
        {source.relevance_score !== null && !failed && (
          <span className="flex-none text-xs font-mono rounded-full bg-teal-50 text-[var(--teal-deep)] px-2 py-1">
            {Math.round(source.relevance_score * 100)}% relevant
          </span>
        )}
      </div>

      {failed ? (
        <p className="mt-3 text-sm text-[var(--danger)]">
          Could not read this page{source.error_message ? `: ${source.error_message}` : "."}
        </p>
      ) : (
        source.summary && (
          <ul className="mt-3 space-y-1.5">
            {source.summary.key_points.map((point, i) => (
              <li key={i} className="text-sm text-[var(--ink-soft)] flex gap-2">
                <span className="text-[var(--teal)] flex-none">—</span>
                <span>{point}</span>
              </li>
            ))}
          </ul>
        )
      )}
    </div>
  );
}
