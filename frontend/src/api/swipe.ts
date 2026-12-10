import { api } from "./client";
import type { SwipeDecision, SwipeOut, SwipeRequest } from "./types";

export function swipe(body: SwipeRequest): Promise<SwipeOut> {
  return api.swipe(body);
}

export function swipeYes(
  jobId: string,
  needsCoverLetter = false,
): Promise<SwipeOut> {
  return api.swipe({
    job_id: jobId,
    decision: "yes",
    needs_cover_letter: needsCoverLetter,
  });
}

export function swipeNo(jobId: string): Promise<SwipeOut> {
  return api.swipe({
    job_id: jobId,
    decision: "no",
  });
}

export type { SwipeDecision, SwipeOut, SwipeRequest };
