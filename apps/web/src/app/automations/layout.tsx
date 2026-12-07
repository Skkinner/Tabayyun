/** App shell for every Watch Me Work page (WBS 5.1.1, Member 1). The pages render their own h1 and breadcrumbs. */
import { ModuleShell } from "@/components/layout/ModuleShell";

export default function AutomationsLayout({ children }: { children: React.ReactNode }) {
  return <ModuleShell>{children}</ModuleShell>;
}
