/** /automations/[id]/input — Input studio (P14, WBS 4.3.1). Owner: Member 4. Thin page. */
import { InputStudioView } from '@/features/watch-me-work';

export default async function InputPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <InputStudioView workflowId={id} />;
}
