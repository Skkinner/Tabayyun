/** /automations/[id]/test — Automation lab (P17) — full UI on Sat–Sun (4.6.2). Owner: Member 4. */
import { RoutePending } from '@/features/watch-me-work';

export default async function TestPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <RoutePending route="test" workflowId={id} />;
}
