// docs/ as a website at https://firsttris.github.io/plugin.video.sendtokodi/; most of it comes from
// @speicherstadt/docs (Speicherstadt/bausteine). .github/workflows/docs.yml publishes it and adds /repo/.
import { docsConfig } from "@speicherstadt/docs";
import { defineConfig } from "astro/config";
import { footer } from "./src/footer.ts";
import { nav } from "./src/nav.ts";
import { DESCRIPTION, LANGUAGES, REPO, SITE, structuredData } from "./src/site.ts";

export default defineConfig(
  docsConfig({
    site: SITE,
    title: "SendToKodi · Kodi Add-on",
    description: DESCRIPTION,
    languages: LANGUAGES,
    // The blue of the icon (#17b2e7), darkened on white to stay readable as text
    accent: { light: "#0b7398", dark: "#5ccaf0" },
    repo: REPO,
    nav,
    footer,
    files: ["*.png", "assets/*.png"],
    pictures: ["banner.png", "browser-extension.png"],
    previewImage: "social-preview.png",
    structuredData,
    starlight: {
      logo: { src: "../docs/assets/icon.png" },
      favicon: "/assets/favicon.png",
      // The default branch is master, not main
      editLink: { baseUrl: `${REPO}/edit/master/website/` },
      customCss: ["./src/styles/start.css"],
    },
  }),
);
