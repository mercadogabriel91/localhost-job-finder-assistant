/** Types mirroring FastAPI response schemas (SPEC-04 / 05 / 06). */

export type JobStatus =
  | "ingested"
  | "queued"
  | "rejected"
  | "shortlisted"
  | "archived";

export type ApplicationStatus =
  | "pending_generation"
  | "ready"
  | "applied"
  | "failed";

export type SwipeDecision = "yes" | "no";

export type ArtifactKind = "cv_pdf" | "cv_md" | "cover_pdf" | "cover_md";

export interface Job {
  id: string;
  source: string;
  external_id: string;
  title: string;
  company: string | null;
  location: string | null;
  is_remote: boolean | null;
  apply_url: string | null;
  description_text: string | null;
  description_html: string | null;
  raw_json: Record<string, unknown> | null;
  match_score: string | null;
  match_rationale: string | null;
  status: JobStatus | string;
  created_at: string;
  updated_at: string;
}

export interface JobQueueResponse {
  items: Job[];
  limit: number;
}

export interface JobSummary {
  id: string;
  title: string;
  company: string | null;
  apply_url: string | null;
  match_score: string | null;
}

export interface Application {
  id: string;
  job_id: string;
  status: ApplicationStatus | string;
  cv_md_path: string | null;
  cv_pdf_path: string | null;
  cover_md_path: string | null;
  cover_pdf_path: string | null;
  needs_cover_letter: boolean;
  notes: string | null;
  created_at: string;
  updated_at: string;
  job: JobSummary;
}

export interface ApplicationDetail extends Omit<Application, "job"> {
  job: Job;
}

export interface ApplicationListResponse {
  items: Application[];
}

export interface ApplicationPatch {
  status?: ApplicationStatus;
  cv_md_path?: string | null;
  cv_pdf_path?: string | null;
  cover_md_path?: string | null;
  cover_pdf_path?: string | null;
  needs_cover_letter?: boolean;
  notes?: string | null;
}

export interface SwipeRequest {
  job_id: string;
  decision: SwipeDecision;
  needs_cover_letter?: boolean;
}

export interface SwipeOut {
  id: string;
  job_id: string;
  decision: string;
  decided_at: string;
  job_status: string;
  application_id: string | null;
}

export interface HealthResponse {
  status: string;
}
