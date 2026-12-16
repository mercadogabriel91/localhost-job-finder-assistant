import type {
  Application,
  ApplicationDetail,
  ApplicationListResponse,
  ApplicationPatch,
  ArtifactKind,
  HealthResponse,
  Job,
  JobQueueResponse,
  SwipeOut,
  SwipeRequest,
} from "./types";

const DEFAULT_API_BASE = "http://localhost:8000";

function apiBaseUrl(): string {
  const raw = import.meta.env.VITE_API_BASE_URL?.trim();
  return (raw && raw.length > 0 ? raw : DEFAULT_API_BASE).replace(/\/$/, "");
}

export class ApiError extends Error {
  readonly status: number;
  readonly body: unknown;

  constructor(status: number, message: string, body: unknown = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.body = body;
  }
}

async function request<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const url = `${apiBaseUrl()}${path.startsWith("/") ? path : `/${path}`}`;
  const headers = new Headers(init.headers);

  if (init.body !== undefined && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(url, { ...init, headers });

  if (response.status === 204) {
    return undefined as T;
  }

  const contentType = response.headers.get("Content-Type") ?? "";
  const isJson = contentType.includes("application/json");
  const payload = isJson ? await response.json() : await response.text();

  if (!response.ok) {
    const detail =
      typeof payload === "object" &&
      payload !== null &&
      "detail" in payload &&
      typeof (payload as { detail: unknown }).detail === "string"
        ? (payload as { detail: string }).detail
        : `Request failed (${response.status})`;
    throw new ApiError(response.status, detail, payload);
  }

  return payload as T;
}

/** Typed fetch wrapper for the job-swipe FastAPI. */
export const api = {
  baseUrl: apiBaseUrl,

  health(): Promise<HealthResponse> {
    return request<HealthResponse>("/health");
  },

  getQueue(limit = 20): Promise<JobQueueResponse> {
    const q = new URLSearchParams({ limit: String(limit) });
    return request<JobQueueResponse>(`/api/jobs/queue?${q}`);
  },

  getJob(jobId: string): Promise<Job> {
    return request<Job>(`/api/jobs/${jobId}`);
  },

  swipe(body: SwipeRequest): Promise<SwipeOut> {
    return request<SwipeOut>("/api/swipe", {
      method: "POST",
      body: JSON.stringify(body),
    });
  },

  listApplications(status?: string): Promise<ApplicationListResponse> {
    const q = status ? `?${new URLSearchParams({ status })}` : "";
    return request<ApplicationListResponse>(`/api/applications${q}`);
  },

  getApplication(applicationId: string): Promise<ApplicationDetail> {
    return request<ApplicationDetail>(`/api/applications/${applicationId}`);
  },

  patchApplication(
    applicationId: string,
    body: ApplicationPatch,
  ): Promise<ApplicationDetail> {
    return request<ApplicationDetail>(`/api/applications/${applicationId}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    });
  },

  retryGenerate(
    applicationId: string,
  ): Promise<{ application_id: string; status: string; detail: string }> {
    return request(`/api/applications/${applicationId}/generate`, {
      method: "POST",
    });
  },

  /** Absolute URL for artifact download (browser navigation / link href). */
  applicationFileUrl(applicationId: string, kind: ArtifactKind): string {
    return `${apiBaseUrl()}/api/applications/${applicationId}/files/${kind}`;
  },
};

export type { Application, Job, SwipeOut };
