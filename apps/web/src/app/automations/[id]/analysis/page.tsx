/** /automations/[id]/analysis — Workflow analysis (P15, WBS 4.4.3). Owner: Member 4. */
import { AnalysisView } from '@/features/watch-me-work';

export default async function AnalysisPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <AnalysisView workflowId={id} />;
}
