/** /automations/[id]/test — Automation lab (P17, WBS 4.6.2). Owner: Member 4. */
import { LabView } from '@/features/watch-me-work';

export default async function TestPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <LabView workflowId={id} />;
}
