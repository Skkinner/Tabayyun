/**
 * The last recording the user uploaded for each workflow, kept in this tab's memory only, so the
 * analysis page can play it. The server deletes its copy once the steps are extracted (privacy
 * promise on the input page), so after a reload there is nothing to play and the page shows the
 * keyframe thumbnails instead. WBS 4.4.3. Owner: Member 4.
 */
const recordings = new Map<string, File>();

export function rememberRecording(workflowId: string, file: File | null | undefined): void {
  if (file) recordings.set(workflowId, file);
  else recordings.delete(workflowId);
}

export function recordingFor(workflowId: string): File | null {
  return recordings.get(workflowId) ?? null;
}

export function forgetRecordings(): void {
  recordings.clear();
}
