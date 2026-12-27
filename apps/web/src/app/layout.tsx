import type { Metadata, Viewport } from "next";
import "@fontsource-variable/anek-latin/wdth.css";
import "./globals.css";
import { SiteHeader, TabBar } from "@/components/site-nav";

export const metadata: Metadata = { title: "Astro: your life, your questions", description: "Personalised astrology guidance, thoughtfully explained." };
export const viewport: Viewport = { themeColor: "#E8EFF2" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="font-sans">
        <a href="#content" className="sr-only z-30 rounded-full bg-ink px-5 py-3 text-white focus:not-sr-only focus:fixed focus:left-4 focus:top-4">Skip to the page</a>
        <SiteHeader />
        {children}
        <footer className="mx-auto max-w-6xl px-5 pb-28 pt-6 text-sm leading-6 text-ink-soft sm:px-8 lg:pb-12">
          <p className="max-w-2xl border-t border-line pt-6">Astro presents traditional interpretations for reflection. Astrology is not a scientifically established way to forecast, and it does not replace medical, legal or financial advice.</p>
        </footer>
        <TabBar />
      </body>
    </html>
  );
}
