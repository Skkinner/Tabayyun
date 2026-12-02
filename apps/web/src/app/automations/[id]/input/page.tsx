/** /automations/[id]/input — Input studio (P14) — full UI on Wed–Thu (4.3.1). Owner: Member 4. */
import { RoutePending } from '@/features/watch-me-work';

export default async function InputPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <RoutePending route="input" workflowId={id} />;
}
