/** /automations/[id]/opportunities — Automation opportunities (P16) — full UI on Sat–Sun (4.5.1). Owner: Member 4. */
import { RoutePending } from '@/features/watch-me-work';

export default async function OpportunitiesPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <RoutePending route="opportunities" workflowId={id} />;
}
