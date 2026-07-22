import { ProgressEvent } from "./types";
import { eventsUrl } from "./api";

/**
 * Opens a Server-Sent Events connection to the backend's progress stream
 * for a given research run. Calls onEvent for every progress update and
 * onComplete when the run finishes (success or failure). Returns a cleanup
 * function to close the connection.
 */
export function subscribeToResearchEvents(
  runId: string,
  onEvent: (event: ProgressEvent) => void,
  onComplete: () => void,
  onError?: (err: Event) => void
): () => void {
  const source = new EventSource(eventsUrl(runId));

  source.addEventListener("progress", (e: MessageEvent) => {
    try {
      const data = JSON.parse(e.data) as ProgressEvent;
      onEvent(data);
    } catch {
      // ignore malformed event payloads
    }
  });

  source.addEventListener("complete", () => {
    onComplete();
    source.close();
  });

  source.onerror = (err) => {
    onError?.(err);
  };

  return () => source.close();
}
