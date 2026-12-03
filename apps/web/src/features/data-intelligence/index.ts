// Public frontend API of the data-intelligence feature (Member 3).
// Pages and other features import ONLY from this file. Named re-exports, no export *.
export { FileCard } from "./components/sources/FileCard";
export { FilePreview } from "./components/sources/FilePreview";
export { OcrStatus } from "./components/sources/OcrStatus";
export { PiiBadge } from "./components/sources/PiiBadge";
export { SchemaTable } from "./components/sources/SchemaTable";
export { UploadProgress } from "./components/sources/UploadProgress";
export { UploadZone } from "./components/sources/UploadZone";
export { DataPageShell } from "./components/shell/DataPageShell";
export type { DataPage } from "./components/shell/DataPageShell";
export { BarList } from "./components/quality/BarList";
export { DimensionBars } from "./components/quality/DimensionBars";
export { IssueTable } from "./components/quality/IssueTable";
export { KpiGrid } from "./components/quality/KpiGrid";
export { ScoreCard } from "./components/quality/ScoreCard";
export { StatsTable } from "./components/quality/StatsTable";
export { distributionBars, missingBars } from "./components/quality/quality-utils";
export type { EdaStats } from "./components/quality/quality-utils";
export { useDatasets } from "./hooks/useDatasets";
export { useQuality } from "./hooks/useQuality";
export { getDataService } from "./services/data.service";
