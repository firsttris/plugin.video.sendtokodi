import type { Footer } from "@speicherstadt/docs";
import { REPO } from "./site.ts";

export const footer: Footer = {
  claim: {
    en: "The Kodi add-on that plays the links you send it.",
    de: "Das Kodi-Add-on, das die Links abspielt, die du ihm schickst.",
  },
  columns: [
    {
      title: { en: "Project", de: "Projekt" },
      links: [
        { label: { en: "Source code on GitHub", de: "Quellcode auf GitHub" }, href: REPO },
        { label: { en: "Download the latest release", de: "Neueste Version herunterladen" }, href: `${REPO}/releases/latest` },
      ],
    },
    {
      title: { en: "Browser extension", de: "Browser-Erweiterung" },
      links: [
        {
          label: { en: "Chrome Web Store", de: "Chrome Web Store" },
          href: "https://chrome.google.com/webstore/detail/sendtokodi/gbcpfpcacakaadapjcdchbdmdnfbnbaf",
        },
        { label: { en: "Mozilla Add-ons", de: "Mozilla Add-ons" }, href: "https://addons.mozilla.org/firefox/addon/sendtokodi/" },
      ],
    },
  ],
  legal: {
    text: { en: "MIT License", de: "MIT-Lizenz" },
    links: [],
    note: {
      en: "Kodi is a trademark of the XBMC Foundation. This project is not affiliated with the XBMC Foundation or yt-dlp.",
      de: "Kodi ist eine Marke der XBMC Foundation. Dieses Projekt steht in keiner Verbindung zur XBMC Foundation oder zu yt-dlp.",
    },
  },
};
