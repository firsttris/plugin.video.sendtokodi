/** What several files of the website need: address, repository, languages, descriptions. */

export const SITE = "https://firsttris.github.io/plugin.video.sendtokodi";
export const REPO = "https://github.com/firsttris/plugin.video.sendtokodi";
export const DESCRIPTION =
  "SendToKodi is a Kodi add-on that plays videos and audio from YouTube, Twitch, Vimeo, SoundCloud and 1000+ other websites on Kodi. Send links from your browser, Android phone or iPhone, from playlists or via JSON-RPC; yt-dlp resolves them to playable streams.";
const DESCRIPTION_DE =
  "SendToKodi ist ein Kodi-Add-on, das Videos und Audio von YouTube, Twitch, Vimeo, SoundCloud und über 1000 weiteren Websites auf Kodi abspielt. Schick Links vom Browser, Android-Handy oder iPhone, aus Playlisten oder per JSON-RPC; yt-dlp macht daraus abspielbare Streams.";
export const LANGUAGES = { en: "English", de: "Deutsch" };

const TEXTS = {
  en: {
    home: `${SITE}/`,
    description: DESCRIPTION,
    help: `${SITE}/overview.html`,
    features: [
      "Plays 1000+ websites through yt-dlp",
      "Adaptive streaming up to 4K and 8K",
      "Automatic yt-dlp and Deno updates",
      "Playlists and queue",
      "SponsorBlock",
      "JSON-RPC integration",
    ],
  },
  de: {
    home: `${SITE}/de/`,
    description: DESCRIPTION_DE,
    help: `${SITE}/de/overview.html`,
    features: [
      "Spielt über 1000 Websites mit yt-dlp ab",
      "Adaptives Streaming bis 4K und 8K",
      "yt-dlp und Deno aktualisieren sich selbst",
      "Playlisten und Warteschlange",
      "SponsorBlock",
      "Anbindung per JSON-RPC",
    ],
  },
};

const graph = (lang: keyof typeof TEXTS) => {
  const { home, description, help, features } = TEXTS[lang];
  return {
    "@context": "https://schema.org",
    "@graph": [
      { "@type": "WebSite", "@id": `${home}#website`, name: "SendToKodi · Kodi Add-on", url: home, inLanguage: lang, description },
      {
        "@type": "SoftwareApplication",
        "@id": `${home}#software`,
        name: "SendToKodi",
        url: home,
        description,
        applicationCategory: "MultimediaApplication",
        operatingSystem: "Kodi 20+ on Windows, Linux, macOS, Android, LibreELEC, CoreELEC",
        inLanguage: lang,
        isAccessibleForFree: true,
        license: "https://opensource.org/licenses/MIT",
        image: `${SITE}/social-preview.png`,
        downloadUrl: `${REPO}/releases/latest`,
        installUrl: `${SITE}/installation.html`,
        softwareHelp: help,
        offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
        featureList: features,
        sameAs: [REPO],
      },
    ],
  };
};

/** Search engines read the start page as a website about a free application (schema.org) */
export const structuredData = { en: graph("en"), de: graph("de") };
