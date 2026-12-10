import { api } from "./client";
import type { Job, JobQueueResponse } from "./types";

/** Prefetch a small deck so the next card is ready after a swipe. */
export const QUEUE_PREFETCH = 5;

export function getQueue(limit = QUEUE_PREFETCH): Promise<JobQueueResponse> {
  return api.getQueue(limit);
}

export function getJob(jobId: string): Promise<Job> {
  return api.getJob(jobId);
}
