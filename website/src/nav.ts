import type { Nav } from "@speicherstadt/docs";

/**
 * The sidebar: file without .md, then its English and German name, also the title of a page without its own `title:`.
 * A new page in docs/ is added here.
 */
export const nav: Nav = [
  ["index", "Start", "Start"],
  ["overview", "Overview", "Übersicht"],
  {
    label: ["Users", "Benutzen"],
    items: [
      ["installation", "Installation", "Installation"],
      ["usage", "Usage", "Bedienung"],
      ["settings", "Settings", "Einstellungen"],
      ["troubleshooting", "Troubleshooting", "Fehlersuche"],
      ["faq", "FAQ", "FAQ"],
    ],
  },
  { label: ["Integration", "Anbindung"], items: [["integration", "API & integration", "API und Anbindung"]] },
  {
    label: ["Background", "Hintergrund"],
    items: [
      ["how-it-works", "How it works", "So funktioniert es"],
      ["development", "Development", "Entwicklung"],
    ],
  },
];
