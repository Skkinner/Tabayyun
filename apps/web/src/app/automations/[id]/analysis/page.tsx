/** /automations/[id]/analysis — Workflow analysis (P15) — full UI on Fri–Sat (4.4.3). Owner: Member 4. */
import { RoutePending } from '@/features/watch-me-work';

export default async function AnalysisPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <RoutePending route="analysis" workflowId={id} />;
}
