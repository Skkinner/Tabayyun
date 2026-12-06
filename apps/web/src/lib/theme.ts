// Theme preference (light / dark / system), stored in a cookie so the server renders the right
// data-theme on <html> with no flash. The Settings page (1.3.6) writes it via setThemePreference.

export const themes = ["light", "dark", "system"] as const;
export type ThemePreference = (typeof themes)[number];

export const themeCookie = "talia-theme";

export function resolveTheme(value: unknown): ThemePreference {
  return typeof value === "string" && (themes as readonly string[]).includes(value)
    ? (value as ThemePreference)
    : "system";
}

/** Fired on window when the theme changes, so every theme control shows the same choice. */
export const themeChangeEvent = "talia-theme-change";

/** Browser only: persist the choice and apply it without a reload. */
export function setThemePreference(theme: ThemePreference): void {
  document.cookie = `${themeCookie}=${theme}; path=/; max-age=31536000; samesite=lax`;
  if (theme === "system") delete document.documentElement.dataset.theme;
  else document.documentElement.dataset.theme = theme;
  window.dispatchEvent(new CustomEvent<ThemePreference>(themeChangeEvent, { detail: theme }));
}

/** Browser only: the saved choice ("system" when none). */
export function readThemePreference(): ThemePreference {
  const match = document.cookie.split("; ").find((c) => c.startsWith(`${themeCookie}=`));
  return resolveTheme(match?.split("=")[1]);
}
