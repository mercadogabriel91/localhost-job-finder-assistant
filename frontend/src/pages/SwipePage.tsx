import { useEffect, useRef, useState } from "react";
import { ApiError } from "../api/client";
import { getQueue, QUEUE_PREFETCH } from "../api/jobs";
import { swipeNo, swipeYes } from "../api/swipe";
import type { Job } from "../api/types";
import { JobCard } from "../components/JobCard";

type LoadState = "loading" | "ready" | "error";

const YES_CONFIRM_MS = 1800;

export function SwipePage() {
  const [deck, setDeck] = useState<Job[]>([]);
  const [loadState, setLoadState] = useState<LoadState>("loading");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [needsCoverLetter, setNeedsCoverLetter] = useState(false);
  const [yesConfirm, setYesConfirm] = useState<string | null>(null);
  const confirmTimer = useRef<number | null>(null);
  const submittingRef = useRef(false);

  const current = deck[0] ?? null;

  async function loadDeck() {
    setLoadState("loading");
    setErrorMessage(null);
    try {
      const res = await getQueue(QUEUE_PREFETCH);
      setDeck(res.items);
      setLoadState("ready");
    } catch (err) {
      setLoadState("error");
      setErrorMessage(
        err instanceof ApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : "Failed to load queue",
      );
    }
  }

  useEffect(() => {
    void loadDeck();
    return () => {
      if (confirmTimer.current != null) {
        window.clearTimeout(confirmTimer.current);
      }
    };
  }, []);

  function advanceDeck(remaining: Job[]) {
    setDeck(remaining);
    setNeedsCoverLetter(false);
    if (remaining.length === 0) {
      void loadDeck();
    }
  }

  async function decide(decision: "yes" | "no") {
    if (!current || submittingRef.current) return;

    submittingRef.current = true;
    setSubmitting(true);
    setErrorMessage(null);
    setYesConfirm(null);

    const jobId = current.id;
    const rest = deck.slice(1);

    try {
      if (decision === "yes") {
        const result = await swipeYes(jobId, needsCoverLetter);
        setYesConfirm(
          result.application_id
            ? "Application queued — status pending_generation"
            : "Yes recorded",
        );
        if (confirmTimer.current != null) {
          window.clearTimeout(confirmTimer.current);
        }
        confirmTimer.current = window.setTimeout(() => {
          setYesConfirm(null);
          confirmTimer.current = null;
        }, YES_CONFIRM_MS);
      } else {
        await swipeNo(jobId);
      }
      advanceDeck(rest);
    } catch (err) {
      setErrorMessage(
        err instanceof ApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : "Swipe failed",
      );
      // Refresh if conflict / stale deck
      if (err instanceof ApiError && (err.status === 409 || err.status === 404)) {
        void loadDeck();
      }
    } finally {
      submittingRef.current = false;
      setSubmitting(false);
    }
  }

  const decideRef = useRef(decide);
  decideRef.current = decide;

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (submittingRef.current) return;
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        void decideRef.current("no");
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        void decideRef.current("yes");
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <section className="page swipe-page">
      <header className="swipe-heading">
        <h1>Swipe</h1>
        <p>
          Review scored roles one at a time. Yes queues an application packet; no
          archives the listing.
        </p>
      </header>

      {yesConfirm ? (
        <div className="swipe-toast" role="status" aria-live="polite">
          {yesConfirm}
        </div>
      ) : null}

      {errorMessage && loadState !== "error" ? (
        <div className="swipe-banner swipe-banner-error" role="alert">
          {errorMessage}
        </div>
      ) : null}

      {loadState === "loading" && !current ? (
        <div className="swipe-state" aria-busy="true">
          Loading queue…
        </div>
      ) : null}

      {loadState === "error" && !current ? (
        <div className="swipe-state swipe-state-error" role="alert">
          <p>{errorMessage ?? "Could not load the queue."}</p>
          <button type="button" className="btn btn-secondary" onClick={() => void loadDeck()}>
            Retry
          </button>
        </div>
      ) : null}

      {loadState === "ready" && !current ? (
        <div className="swipe-empty">
          <p className="swipe-empty-title">No jobs to review</p>
          <p>
            Ask Cursor to ingest and score more roles, then refresh this deck.
          </p>
          <button type="button" className="btn btn-secondary" onClick={() => void loadDeck()}>
            Refresh queue
          </button>
        </div>
      ) : null}

      {current ? (
        <>
          <JobCard key={current.id} job={current} />

          <div className="swipe-actions">
            <label className="cover-check">
              <input
                type="checkbox"
                checked={needsCoverLetter}
                disabled={submitting}
                onChange={(e) => setNeedsCoverLetter(e.target.checked)}
              />
              Needs cover letter
            </label>

            <div className="swipe-buttons">
              <button
                type="button"
                className="btn btn-no"
                disabled={submitting}
                onClick={() => void decide("no")}
                aria-keyshortcuts="ArrowLeft"
              >
                No
              </button>
              <button
                type="button"
                className="btn btn-yes"
                disabled={submitting}
                onClick={() => void decide("yes")}
                aria-keyshortcuts="ArrowRight"
              >
                Yes
              </button>
            </div>

            <p className="swipe-hint">
              Keyboard: ← no · → yes
              {submitting ? " · sending…" : null}
            </p>
          </div>
        </>
      ) : null}
    </section>
  );
}
