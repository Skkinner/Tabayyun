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
export { useDatasets } from "./hooks/useDatasets";
export { getDataService } from "./services/data.service";
