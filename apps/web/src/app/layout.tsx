import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Astro — Your life. Your questions.", description: "Personalised astrology guidance, thoughtfully explained." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
