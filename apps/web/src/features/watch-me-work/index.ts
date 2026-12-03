/**
 * Public frontend API of the watch-me-work feature. Owner: Member 4.
 * App routes and other features import ONLY from this file. Named re-exports only.
 */
export { WorkspaceView } from './components/workspace/WorkspaceView';
export { NewWorkflowView } from './components/new/NewWorkflowView';
export { InputStudioView } from './components/input/InputStudioView';
export { AnalysisView } from './components/analysis/AnalysisView';
export { OpportunitiesView } from './components/opportunities/OpportunitiesView';
export { LabView } from './components/lab/LabView';
export { ResultsView } from './components/results/ResultsView';
export { RoutePending, type PendingRoute } from './components/RoutePending';
export { useWorkflows } from './hooks/useWorkflows';
export { computeSavings } from './services/savings';
