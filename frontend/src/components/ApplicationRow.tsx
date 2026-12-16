import type { Application } from "../api/types";
import { applicationFileUrl } from "../api/applications";

const STATUS_LABELS: Record<string, string> = {
  pending_generation: "Pending generation",
  ready: "Ready",
  applied: "Applied",
  failed: "Failed",
};

function statusLabel(status: string): string {
  return STATUS_LABELS[status] ?? status;
}

function statusClass(status: string): string {
  switch (status) {
    case "pending_generation":
      return "status-badge status-pending";
    case "ready":
      return "status-badge status-ready";
    case "applied":
      return "status-badge status-applied";
    case "failed":
      return "status-badge status-failed";
    default:
      return "status-badge";
  }
}

function formatScore(score: string | null): string {
  if (score == null || score === "") return "Unscored";
  const n = Number(score);
  if (Number.isNaN(n)) return score;
  return `${Math.round(n * 100)}% match`;
}

function formatDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

type ApplicationRowProps = {
  application: Application;
  marking: boolean;
  retrying: boolean;
  onMarkApplied: (id: string) => void;
  onRetryGenerate: (id: string) => void;
};

export function ApplicationRow({
  application,
  marking,
  retrying,
  onMarkApplied,
  onRetryGenerate,
}: ApplicationRowProps) {
  const { job } = application;
  const title = job.title?.trim() || "Untitled role";
  const company = job.company?.trim() || "Unknown company";
  const applyUrl = job.apply_url?.trim() || null;

  const hasCvPdf = Boolean(application.cv_pdf_path);
  const hasCoverPdf = Boolean(application.cover_pdf_path);
  const hasCoverMd = Boolean(application.cover_md_path);
  const canMarkApplied =
    application.status === "ready" || application.status === "failed";
  const canRetry =
    application.status === "failed" ||
    application.status === "pending_generation";

  return (
    <article
      className="app-row"
      aria-labelledby={`app-title-${application.id}`}
    >
      <header className="app-row-header">
        <div className="app-row-titles">
          <h2 id={`app-title-${application.id}`}>{title}</h2>
          <p className="app-row-company">{company}</p>
        </div>
        <span className={statusClass(application.status)}>
          {statusLabel(application.status)}
        </span>
      </header>

      <dl className="app-row-meta">
        <div>
          <dt>Match</dt>
          <dd>{formatScore(job.match_score)}</dd>
        </div>
        <div>
          <dt>Created</dt>
          <dd>{formatDate(application.created_at)}</dd>
        </div>
        <div>
          <dt>Updated</dt>
          <dd>{formatDate(application.updated_at)}</dd>
        </div>
      </dl>

      {application.status === "pending_generation" ? (
        <p className="app-row-hint">
          Generating CV{application.needs_cover_letter ? " and cover letter" : ""}
          … this page updates when the PDF is ready.
        </p>
      ) : null}

      {application.status === "failed" ? (
        <p className="app-row-hint app-row-hint-error">
          {application.notes?.trim()
            ? application.notes
            : "Generation failed. Retry, or apply with your base CV from the employer page."}
        </p>
      ) : null}

      <div className="app-row-actions">
        {hasCvPdf ? (
          <a
            className="btn btn-secondary btn-sm"
            href={applicationFileUrl(application.id, "cv_pdf")}
            target="_blank"
            rel="noopener noreferrer"
          >
            CV PDF
          </a>
        ) : null}

        {hasCoverPdf ? (
          <a
            className="btn btn-secondary btn-sm"
            href={applicationFileUrl(application.id, "cover_pdf")}
            target="_blank"
            rel="noopener noreferrer"
          >
            Cover letter
          </a>
        ) : hasCoverMd ? (
          <a
            className="btn btn-secondary btn-sm"
            href={applicationFileUrl(application.id, "cover_md")}
            target="_blank"
            rel="noopener noreferrer"
          >
            Cover (MD)
          </a>
        ) : null}

        {applyUrl ? (
          <a
            className="btn btn-secondary btn-sm"
            href={applyUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            Apply page
          </a>
        ) : (
          <span className="app-row-missing">No apply URL</span>
        )}

        {canRetry ? (
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            disabled={retrying}
            onClick={() => onRetryGenerate(application.id)}
          >
            {retrying ? "Retrying…" : "Retry generate"}
          </button>
        ) : null}

        {canMarkApplied ? (
          <button
            type="button"
            className="btn btn-yes btn-sm"
            disabled={marking}
            onClick={() => onMarkApplied(application.id)}
          >
            {marking ? "Saving…" : "Mark applied"}
          </button>
        ) : null}
      </div>
    </article>
  );
}
