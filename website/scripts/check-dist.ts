/** Checks the built website: links and anchors, data for search engines, Markdown left as text, fonts from elsewhere. */
import { join } from "node:path";
import { runCheck } from "@speicherstadt/docs/check";
import { LANGUAGES, SITE } from "../src/site.ts";

await runCheck(join(import.meta.dirname, "../dist"), {
  site: SITE,
  languages: Object.keys(LANGUAGES),
  // .github/workflows/docs.yml adds the repository ZIP only after the build
  later: ["/repo/"],
  required: [
    ["index.html", "application/ld+json"],
    ["de/index.html", "application/ld+json"],
    ["de/overview.html", `hreflang="en" href="${SITE}/overview.html"`],
  ],
});
