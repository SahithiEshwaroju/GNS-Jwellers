import type { Metadata, Viewport } from "next";
import "@fontsource/cormorant-garamond/500.css";
import "@fontsource/cormorant-garamond/600.css";
import "@fontsource/cormorant-garamond/700.css";
import "@fontsource/dm-sans/400.css";
import "@fontsource/dm-sans/500.css";
import "@fontsource/dm-sans/600.css";
import "@fontsource/dm-sans/700.css";
import "./globals.css";
import { Suspense } from "react";
import { publicEnv } from "@/lib/env";
import { getSiteImages } from "@/lib/data/site";
import { NavProgress } from "@/components/ui/NavProgress";

const TITLE = "GNS Jewellers — Gold, Diamond & Silver Jewellery";
const DESCRIPTION = "Browse GNS Jewellers' catalogue of gold, diamond and silver jewellery with approximate prices, and enquire on WhatsApp.";

// The "Sharing image" from Admin → Images is the link preview (WhatsApp, Facebook, …); a branded default is used until one is uploaded.
export async function generateMetadata(): Promise<Metadata> {
  let shareId: string | undefined;
  try { shareId = (await getSiteImages()).share; } catch { /* fall back to the default image */ }
  const image = shareId ? `/api/media/${shareId}` : "/brand/share-default.png";
  return {
    metadataBase: new URL(publicEnv.siteUrl),
    title: { default: TITLE, template: "%s · GNS Jewellers" },
    description: DESCRIPTION,
    icons: {
      icon: [{ url: "/favicon.ico", sizes: "any" }, { url: "/brand/favicon-32.png", sizes: "32x32", type: "image/png" }, { url: "/brand/icon-512.png", sizes: "512x512", type: "image/png" }],
      apple: "/brand/apple-touch-icon.png",
    },
    openGraph: { type: "website", siteName: "GNS Jewellers", title: TITLE, description: DESCRIPTION, images: [{ url: image, width: 1200, height: 630 }] },
    twitter: { card: "summary_large_image", title: TITLE, description: DESCRIPTION, images: [image] },
  };
}

export const viewport: Viewport = { themeColor: "#540404", width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en-IN">
      <body>
        <Suspense fallback={null}>
          <NavProgress />
        </Suspense>
        {children}
      </body>
    </html>
  );
}
