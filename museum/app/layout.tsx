import type { Metadata } from 'next';
import { museumPublicURL, socialImageFile } from '../lib/social-preview.mjs';
import { Geist, Geist_Mono } from 'next/font/google';
import './globals.css';
import './console.css';
import './museum-deck.css';
import './children-of-bhsm.css';
import './berger-hopf.css';
import './bhsm-transition.css';
import './ai-access.css';
import './exhibit-review.css';
import './evidence-features.css';
import './phone-experience.css';
import './blackhole-tracker.css';
import './quiet-halo.css';
import './einstein-ring-tour.css';
import './bhsm-lifecycle.css';
// Global exhibit styles must load with the layout so static Pages exports
// do not request route CSS from the hostname root during lazy hydration.
import './bhsm-scale-slices.css';
import './atlas-tour.css';
import './museum-visitor-guide.css';
import './museum-evidence-guide.css';
import './atlas-hypersphere.css';
import './bhsm-falsifiability.css';
import './museum-cinema.css';
import './research-findings.css';

const geistSans = Geist({
  variable: '--font-geist-sans',
  subsets: ['latin'],
});

const geistMono = Geist_Mono({
  variable: '--font-geist-mono',
  subsets: ['latin'],
});

export const metadata: Metadata = {
  metadataBase: new URL(
    'https://ncarberry64.github.io/Berger-Hopf-Standard-Model/',
  ),
  title: 'BHSM Museum | Geometry, Evidence and Open Questions',
  description:
    'Zoom into nine slices of the BHSM Scale Atlas, from the proposed core to the cosmos. Explore particle families, electric charge, heat and molecular collisions.',
  icons: {
    icon: './bhsm-symbol.svg',
  },
  alternates: {
    canonical: './',
  },
  openGraph: {
    type: 'website',
    url: 'https://ncarberry64.github.io/Berger-Hopf-Standard-Model/',
    siteName: 'BHSM Museum',
    title: 'BHSM Museum | Geometry, Matter and Interaction',
    description:
      'Explore interactive exhibits on matter, forces and cosmology. Geometry, evidence and open scientific questions in the Berger–Hopf Standard Model.',
    images: [
      {
        url: `${museumPublicURL}${socialImageFile}`,
        width: 1200,
        height: 630,
        type: 'image/png',
        alt: 'BHSM Museum — Geometry, matter and interaction, with linked geometric fibers in amber, lavender and cyan.',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'BHSM Museum | Geometry, Matter and Interaction',
    description:
      'Explore interactive exhibits on matter, forces and cosmology. Geometry, evidence and open questions.',
    images: [
      {
        url: `${museumPublicURL}${socialImageFile}`,
        alt: 'BHSM Museum — Geometry, matter and interaction, with linked geometric fibers in amber, lavender and cyan.',
      },
    ],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <head>
        <link
          rel="alternate"
          type="text/plain"
          title="BHSM AI-readable guide"
          href="./llms.txt"
        />
        <link
          rel="alternate"
          type="application/json"
          title="BHSM exhibit index"
          href="./ai/index.json"
        />
      </head>
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased`}
      >
        {children}
      </body>
    </html>
  );
}
