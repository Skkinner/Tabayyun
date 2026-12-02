/** /automations/[id]/results — Automation results (P18) — full UI on Sat–Sun (4.6.2). Owner: Member 4. */
import { RoutePending } from '@/features/watch-me-work';

export default async function ResultsPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <RoutePending route="results" workflowId={id} />;
}
