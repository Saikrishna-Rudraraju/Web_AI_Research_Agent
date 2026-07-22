export type RunStatus =
  | "pending"
  | "planning"
  | "searching"
  | "browsing"
  | "summarizing"
  | "generating_report"
  | "completed"
  | "failed";

export interface ResearchPlan {
  topic: string;
  search_queries: string[];
  comparison_categories: string[];
  report_sections: string[];
}

export interface SourceSummary {
  source_title: string;
  source_url: string;
  relevance_score: number;
  key_points: string[];
  limitations: string[];
}

export interface SourceOut {
  id: string;
  title: string | null;
  url: string;
  domain: string | null;
  status: "pending" | "completed" | "failed";
  summary: SourceSummary | null;
  relevance_score: number | null;
  screenshot_path: string | null;
  error_message: string | null;
}

export interface FinalReport {
  title: string;
  executive_summary: string;
  key_findings: string[];
  comparison_table: Record<string, string>[];
  advantages: string[];
  disadvantages: string[];
  recommendation: string;
  source_references: { number: number; title: string; url: string }[];
}

export interface ResearchRun {
  id: string;
  question: string;
  status: RunStatus;
  source_limit: number;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  error_message: string | null;
  plan: ResearchPlan | null;
  sources: SourceOut[];
  final_report: FinalReport | null;
}

export interface ResearchRunListItem {
  id: string;
  question: string;
  status: RunStatus;
  created_at: string;
  completed_at: string | null;
  source_count: number;
}

export interface ProgressEvent {
  event_type: string;
  message: string;
  metadata?: Record<string, unknown>;
}
