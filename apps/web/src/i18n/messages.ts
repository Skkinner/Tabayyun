// Loads and merges the message namespaces (platform, discovery, data, wmw) for one locale.
// Module message files live inside each feature folder (conflict prevention rule); M1 owns this loader.
import type { AppLocale } from "./config";

type Messages = Record<string, unknown>;

/** Module message files contain only a `_placeholder` key until their owners add strings. */
function strip(messages: Messages): Messages {
  const rest = { ...messages };
  delete rest._placeholder;
  return rest;
}

export async function loadMessages(locale: AppLocale): Promise<Record<string, Messages>> {
  const [platform, discovery, data, wmw] = await Promise.all([
    import(`../messages/platform/${locale}.json`),
    import(`../features/discovery/messages/${locale}.json`),
    import(`../features/data-intelligence/messages/${locale}.json`),
    import(`../features/watch-me-work/messages/${locale}.json`),
  ]);
  return {
    platform: strip(platform.default),
    discovery: strip(discovery.default),
    data: strip(data.default),
    wmw: strip(wmw.default),
  };
}
