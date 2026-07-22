import { SourceOut } from "@/lib/types";
import SourceCard from "./SourceCard";

export default function SourceList({ sources }: { sources: SourceOut[] }) {
  if (sources.length === 0) return null;
  return (
    <div className="space-y-3">
      {sources.map((source, i) => (
        <SourceCard key={source.id} source={source} index={i} />
      ))}
    </div>
  );
}
