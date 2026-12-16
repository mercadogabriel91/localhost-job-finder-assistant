import { api } from "./client";
import type {
  Application,
  ApplicationDetail,
  ApplicationListResponse,
  ApplicationPatch,
  ApplicationStatus,
  ArtifactKind,
} from "./types";

export function listApplications(
  status?: ApplicationStatus | string,
): Promise<ApplicationListResponse> {
  return api.listApplications(status);
}

export function getApplication(
  applicationId: string,
): Promise<ApplicationDetail> {
  return api.getApplication(applicationId);
}

export function patchApplication(
  applicationId: string,
  body: ApplicationPatch,
): Promise<ApplicationDetail> {
  return api.patchApplication(applicationId, body);
}

export function markApplied(
  applicationId: string,
): Promise<ApplicationDetail> {
  return api.patchApplication(applicationId, { status: "applied" });
}

export function retryGenerate(
  applicationId: string,
): Promise<{ application_id: string; status: string; detail: string }> {
  return api.retryGenerate(applicationId);
}

export function applicationFileUrl(
  applicationId: string,
  kind: ArtifactKind,
): string {
  return api.applicationFileUrl(applicationId, kind);
}

export type { Application, ApplicationDetail, ApplicationStatus, ArtifactKind };
