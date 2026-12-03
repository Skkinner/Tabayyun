/** /automations/[id]/opportunities — Automation opportunities (P16, WBS 4.5.1). Owner: Member 4. */
import { OpportunitiesView } from '@/features/watch-me-work';

export default async function OpportunitiesPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <OpportunitiesView workflowId={id} />;
}
