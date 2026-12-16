import { useEffect, useState } from "react";
import { ApiError } from "../api/client";
import {
  listApplications,
  markApplied,
  retryGenerate,
} from "../api/applications";
import type { Application, ApplicationStatus } from "../api/types";
import { ApplicationRow } from "../components/ApplicationRow";

type LoadState = "loading" | "ready" | "error";

type StatusFilter = "all" | ApplicationStatus;

const FILTERS: { value: StatusFilter; label: string }[] = [
  { value: "all", label: "All" },
  { value: "pending_generation", label: "Pending" },
  { value: "ready", label: "Ready" },
  { value: "applied", label: "Applied" },
  { value: "failed", label: "Failed" },
];

const POLL_MS = 3000;

export function AppliedPage() {
  const [items, setItems] = useState<Application[]>([]);
  const [filter, setFilter] = useState<StatusFilter>("all");
  const [loadState, setLoadState] = useState<LoadState>("loading");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [markingId, setMarkingId] = useState<string | null>(null);
  const [retryingId, setRetryingId] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadList() {
      setLoadState("loading");
      setErrorMessage(null);
      setItems([]);
      try {
        const res = await listApplications(
          filter === "all" ? undefined : filter,
        );
        if (cancelled) return;
        setItems(res.items);
        setLoadState("ready");
      } catch (err) {
        if (cancelled) return;
        setLoadState("error");
        setErrorMessage(
          err instanceof ApiError
            ? err.message
            : err instanceof Error
              ? err.message
              : "Failed to load applications",
        );
      }
    }

    void loadList();
    return () => {
      cancelled = true;
    };
  }, [filter]);

  // Poll while any visible row is pending_generation; stop when none remain.
  const hasPending = items.some((row) => row.status === "pending_generation");

  useEffect(() => {
    if (!hasPending || loadState === "error") return;

    let cancelled = false;

    async function poll() {
      try {
        const res = await listApplications(
          filter === "all" ? undefined : filter,
        );
        if (cancelled) return;
        setItems(res.items);
        setLoadState("ready");
      } catch {
        // Keep showing the last good list; next tick retries.
      }
    }

    const id = window.setInterval(() => {
      void poll();
    }, POLL_MS);

    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, [hasPending, filter, loadState]);

  async function refreshList() {
    setLoadState("loading");
    setErrorMessage(null);
    try {
      const res = await listApplications(
        filter === "all" ? undefined : filter,
      );
      setItems(res.items);
      setLoadState("ready");
    } catch (err) {
      setLoadState("error");
      setErrorMessage(
        err instanceof ApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : "Failed to load applications",
      );
    }
  }

  async function handleMarkApplied(applicationId: string) {
    setMarkingId(applicationId);
    setErrorMessage(null);
    try {
      const updated = await markApplied(applicationId);
      setItems((prev) =>
        prev
          .map((row) =>
            row.id === applicationId
              ? {
                  ...row,
                  status: updated.status,
                  updated_at: updated.updated_at,
                }
              : row,
          )
          .filter((row) =>
            filter === "all" ? true : row.status === filter,
          ),
      );
    } catch (err) {
      setErrorMessage(
        err instanceof ApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : "Could not mark as applied",
      );
    } finally {
      setMarkingId(null);
    }
  }

  async function handleRetryGenerate(applicationId: string) {
    setRetryingId(applicationId);
    setErrorMessage(null);
    try {
      await retryGenerate(applicationId);
      setItems((prev) =>
        prev.map((row) =>
          row.id === applicationId
            ? {
                ...row,
                status: "pending_generation",
                notes: null,
              }
            : row,
        ),
      );
    } catch (err) {
      setErrorMessage(
        err instanceof ApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : "Could not retry generation",
      );
    } finally {
      setRetryingId(null);
    }
  }

  const emptyCopy =
    filter === "pending_generation"
      ? {
          title: "Nothing pending",
          body: "Swipe yes on jobs to queue packets. Generation starts automatically in the background.",
        }
      : filter === "ready"
        ? {
            title: "No ready packets",
            body: "When generation finishes, ready applications show up here with CV and cover links.",
          }
        : filter === "applied"
          ? {
              title: "No applied jobs yet",
              body: "After you submit on the employer site, mark the packet Applied to track it here.",
            }
          : filter === "failed"
            ? {
                title: "No failed packets",
                body: "Failed generations list here — use Retry, or check CURSOR_API_KEY / data/cv/base.md.",
              }
            : {
                title: "No applications yet",
                body: "Swipe yes on the deck to create packets. Pending ones generate automatically.",
              };

  return (
    <section className="page applied-page">
      <header className="applied-heading">
        <h1>Applied</h1>
        <p>
          Open generated packets, jump to the employer apply URL, then mark
          applied after you submit yourself.
        </p>
      </header>

      <div
        className="filter-tabs"
        role="tablist"
        aria-label="Filter by status"
      >
        {FILTERS.map((tab) => (
          <button
            key={tab.value}
            type="button"
            role="tab"
            aria-selected={filter === tab.value}
            className={
              filter === tab.value ? "filter-tab active" : "filter-tab"
            }
            onClick={() => setFilter(tab.value)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {errorMessage && loadState !== "error" ? (
        <div className="swipe-banner swipe-banner-error" role="alert">
          {errorMessage}
        </div>
      ) : null}

      {loadState === "loading" && items.length === 0 ? (
        <div className="swipe-state" aria-busy="true">
          Loading applications…
        </div>
      ) : null}

      {loadState === "error" && items.length === 0 ? (
        <div className="swipe-state swipe-state-error" role="alert">
          <p>{errorMessage ?? "Could not load applications."}</p>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => void refreshList()}
          >
            Retry
          </button>
        </div>
      ) : null}

      {loadState === "ready" && items.length === 0 ? (
        <div className="swipe-empty">
          <p className="swipe-empty-title">{emptyCopy.title}</p>
          <p>{emptyCopy.body}</p>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => void refreshList()}
          >
            Refresh
          </button>
        </div>
      ) : null}

      {items.length > 0 ? (
        <ul className="app-list">
          {items.map((app) => (
            <li key={app.id}>
              <ApplicationRow
                application={app}
                marking={markingId === app.id}
                retrying={retryingId === app.id}
                onMarkApplied={handleMarkApplied}
                onRetryGenerate={handleRetryGenerate}
              />
            </li>
          ))}
        </ul>
      ) : null}

      {items.length > 0 ? (
        <div className="applied-footer">
          {hasPending ? (
            <p className="applied-polling-hint" aria-live="polite">
              Waiting for generation… list updates automatically.
            </p>
          ) : null}
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => void refreshList()}
            disabled={loadState === "loading"}
          >
            {loadState === "loading" ? "Refreshing…" : "Refresh list"}
          </button>
        </div>
      ) : null}
    </section>
  );
}
