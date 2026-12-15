# SPEC-16 — Local OpenATS CV audit

## Goal

Improve the local master CV and prepare two application-ready starting points: AWS DevOps and Full-Stack Engineering. Make the evidence easier to find and verify PDF extraction independently of job-match scores.

## Dependencies

- SPEC-12 done.
- A local `data/cv/base.md` and user-confirmed work and education details.
- This is a manual CV-quality workflow; it does not depend on or change SPEC-13 generation.

## Workflow

1. Clone the public [OpenATS repository](https://github.com/3447nazmul/openats) under a gitignored workspace (for example `data/tmp/cv-review/openats`). Record the exact revision and inspect the runner before giving it the real CV. Use the local Python engine, with no CV upload or paid service.
2. Select at least one real job description per target role, preferably remote from Argentina or LATAM. Save local snapshots with source URLs and use the same text and OpenATS revision for every comparison.
3. Generate the original PDF with the project's renderer and record both baseline reports. Update the master candidate with verified details, then prepare one DevOps and one Full-Stack variant. Keep official employment titles and chronology; don't add unsupported skills, metrics, seniority, or outcomes.
4. Rerender and rerun. Review missing requirements by hand: explicitly supported, not confirmed, or irrelevant/alternative. Stop when no remaining high-value change is supported by evidence or improves parsing/readability. Don't optimize to a fixed score.
5. Keep original/candidate versions, generated PDFs, job snapshots, comparison notes, and reports private. Leave a repeatable, sanitized command sequence in the repo. Keep role variants separate from the canonical CV.

## Acceptance criteria

- [ ] Original, revised master candidate, and both role variants are assessed using a pinned OpenATS revision; each variant is compared to the same job snapshot as its baseline.
- [ ] Rendered deliverables have readable, extractable contact details, section headings, job titles/dates, and education in order; no role heading is stranded from its dates.
- [ ] Private notes document what improved, unresolved job requirements, and important scanner limitations. No unsupported achievement is introduced to raise a score.
- [ ] Checkout, CVs, reports, and job snapshots are gitignored. No CV is sent to a scanner service. Steps are documented for future reruns.
