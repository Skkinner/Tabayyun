// In-page anchors shared by the landing Navbar, Footer and sections (WBS 1.3.7).
export const landingSectionIds = {
  capabilities: "capabilities",
  howItWorks: "how-it-works",
  preview: "preview",
  saudiData: "saudi-data",
} as const;

export type LandingSection = keyof typeof landingSectionIds;

export const landingSectionOrder: LandingSection[] = ["capabilities", "howItWorks", "preview", "saudiData"];

/** Display heading: Bricolage Grotesque in English, IBM Plex Sans Arabic in Arabic (no letter-spacing). */
export const landingHeading =
  "font-display font-extrabold tracking-tight [&:lang(ar)]:font-arabic [&:lang(ar)]:font-bold [&:lang(ar)]:tracking-normal";

/** Sections sit under the sticky navbar, so anchors leave room for it. */
export const landingSection = "mx-auto w-full max-w-content scroll-mt-20 px-4 tablet:px-6";
