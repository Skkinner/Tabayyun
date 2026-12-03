/** /automations/[id]/results — Automation results (P18, WBS 4.6.2). Owner: Member 4. */
import { ResultsView } from '@/features/watch-me-work';

export default async function ResultsPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <ResultsView workflowId={id} />;
}
