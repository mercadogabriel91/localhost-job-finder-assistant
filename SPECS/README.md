# Specs index

Implement in numeric order. Each spec is sized for **one clean-context agent session**.

| # | File | Depends on |
|---|------|------------|
| 00 | [00-agent-protocol-and-docs.md](00-agent-protocol-and-docs.md) | — |
| 01 | [01-repo-skeleton-and-compose.md](01-repo-skeleton-and-compose.md) | 00 |
| 02 | [02-postgres-schema.md](02-postgres-schema.md) | 01 |
| 03 | [03-fastapi-skeleton.md](03-fastapi-skeleton.md) | 02 |
| 04 | [04-jobs-api.md](04-jobs-api.md) | 03 |
| 05 | [05-swipe-and-applications-api.md](05-swipe-and-applications-api.md) | 04 |
| 06 | [06-artifact-storage.md](06-artifact-storage.md) | 05 |
| 07 | [07-react-scaffold.md](07-react-scaffold.md) | 03 |
| 08 | [08-swipe-ui.md](08-swipe-ui.md) | 05, 07 |
| 09 | [09-applied-gallery-ui.md](09-applied-gallery-ui.md) | 06, 08 |
| 10 | [10-mcp-server-skeleton.md](10-mcp-server-skeleton.md) | 03 |
| 11 | [11-mcp-job-tools.md](11-mcp-job-tools.md) | 04, 10 |
| 12 | [12-cv-pdf-pipeline.md](12-cv-pdf-pipeline.md) | 06 |
| 13 | [13-mcp-generation-tools.md](13-mcp-generation-tools.md) | 11, 12 |
| 14 | [14-cursor-wiring-and-workflow.md](14-cursor-wiring-and-workflow.md) | 13 |
| 15 | [15-smoke-seed-and-readme.md](15-smoke-seed-and-readme.md) | 14 |

Before coding: read [`../AGENTS.md`](../AGENTS.md) and [`../PROGRESS.md`](../PROGRESS.md).
