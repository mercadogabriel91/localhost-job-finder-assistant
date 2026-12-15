# Local CV audit with OpenATS

This manual workflow compares a rendered CV with a saved job description. It does not change Cursor job scoring or application generation. OpenATS scores are heuristic, not evidence that an employer's ATS will accept or reject an application.

## Set up the private workspace

Run from the repo root. Follow the [backend PDF setup](../backend/README.md) first; this reuses the backend's locked `pypdf` dependency. `pdftotext` (Poppler) is useful for independent extraction.

```bash
audit="$PWD/data/tmp/cv-review"
mkdir -p "$audit"
git check-ignore "$audit/openats" "$audit/job.txt" "$audit/report.json"
git clone https://github.com/3447nazmul/openats.git "$audit/openats"
git -C "$audit/openats" switch --detach 9f4523ff4ff17df5efaaae1ab4713aa44f0fe6aa
git -C "$audit/openats" rev-parse HEAD
```

Clone once. Reuse the pinned revision for comparisons; inspect the local CLI before using a new revision. Do not copy real CVs, reports, or job snapshots to tracked locations.

## Compare a baseline and candidate

Save a posting's responsibilities and qualifications in `$audit/job.txt` with its URL and capture date. Put a proposed revision in `$audit/candidate.md`. Keep the job text identical across the two scans. Repeat with a separate job snapshot for each role lane.

```bash
uv run --offline --locked --directory backend python -m app.services.pdf_render \
  ../data/cv/base.md "$audit/baseline.pdf"
uv run --offline --locked --directory backend python -m app.services.pdf_render \
  "$audit/candidate.md" "$audit/candidate.pdf"

for version in baseline candidate; do
  uv run --offline --locked --directory backend python "$audit/openats/cli.py" \
    --resume "$audit/$version.pdf" --jd "$audit/job.txt" --json \
    > "$audit/$version.json" || break
done
```

The CLI scan itself is local. `--offline` prevents `uv` dependency downloads; if the backend environment isn't set up, sync it first. Don't enable OpenATS' optional `--check-update` for audit runs.

## Verify and iterate

- Check the exported PDF with a second extractor (`pdftotext candidate.pdf -`) or by copying its text from a PDF viewer. Check contact info, ordered sections, dates paired with titles, and page breaks. Use `pdftotext -bbox` to check a suspected margin problem.
- To compare how extraction affects OpenATS, run `pdftotext "$audit/$version.pdf" "$audit/$version-extracted.txt"` and repeat the same scan with that text file as `--resume`. This is a separate text-only diagnostic, not a PDF layout audit. The pinned OpenATS `pypdf` path can split bullet markers onto their own lines and misreport margin text, even when the PDF is legible and in bounds.
- Review gaps against the posting and the candidate's actual experience. A listed tool can be an alternative, an unverified requirement, or a lexical false match. Highlight useful, genuine evidence and leave unsupported terms out. Compare the same job and extraction method before and after.
- Stop when the PDF reads correctly and remaining meaningful gaps need new evidence. Save the outcome locally. Use the role variant for applications; update the master only with reviewed facts that apply across roles.
