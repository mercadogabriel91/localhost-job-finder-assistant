import { useState } from "react";
import type { Job } from "../api/types";

const DESCRIPTION_PREVIEW_CHARS = 280;

function formatScore(score: string | null): string | null {
  if (score == null || score === "") return null;
  const n = Number(score);
  if (Number.isNaN(n)) return score;
  return `${Math.round(n * 100)}% match`;
}

function locationLabel(job: Job): string {
  const parts: string[] = [];
  if (job.is_remote) parts.push("Remote");
  if (job.location?.trim()) parts.push(job.location.trim());
  if (parts.length === 0) return "Location unknown";
  return parts.join(" · ");
}

type JobCardProps = {
  job: Job;
};

export function JobCard({ job }: JobCardProps) {
  const [expanded, setExpanded] = useState(false);
  const description = job.description_text?.trim() ?? "";
  const needsTruncation = description.length > DESCRIPTION_PREVIEW_CHARS;
  const shown =
    expanded || !needsTruncation
      ? description
      : `${description.slice(0, DESCRIPTION_PREVIEW_CHARS).trimEnd()}…`;
  const scoreLabel = formatScore(job.match_score);

  return (
    <article className="job-card" aria-labelledby={`job-title-${job.id}`}>
      <header className="job-card-header">
        <div className="job-card-titles">
          <h2 id={`job-title-${job.id}`}>{job.title}</h2>
          <p className="job-company">{job.company?.trim() || "Unknown company"}</p>
        </div>
        {scoreLabel ? (
          <span className="job-score" title={job.match_rationale ?? undefined}>
            {scoreLabel}
          </span>
        ) : (
          <span className="job-score job-score-muted">Unscored</span>
        )}
      </header>

      <p className="job-meta">{locationLabel(job)}</p>

      {job.match_rationale && scoreLabel ? (
        <p className="job-rationale">{job.match_rationale}</p>
      ) : null}

      {description ? (
        <div className="job-description">
          <p>{shown}</p>
          {needsTruncation ? (
            <button
              type="button"
              className="text-btn"
              onClick={() => setExpanded((v) => !v)}
              aria-expanded={expanded}
            >
              {expanded ? "Show less" : "Read full description"}
            </button>
          ) : null}
        </div>
      ) : (
        <p className="job-description-empty">No description available.</p>
      )}

      {job.apply_url ? (
        <a
          className="job-apply-link"
          href={job.apply_url}
          target="_blank"
          rel="noopener noreferrer"
        >
          Open apply page
        </a>
      ) : (
        <span className="job-apply-missing">No apply URL on file</span>
      )}
    </article>
  );
}
