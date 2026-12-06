import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import 'maplibre-gl/dist/maplibre-gl.css';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'OneEV India - EV Charging Station Finder',
  description: 'Discover EV charging stations across India. Find compatible chargers, plan trips, and check real-time availability.',
  keywords: ['EV charging', 'electric vehicle', 'charging station', 'India', 'CCS2', 'Type 2', 'Bharat DC-001'],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>{children}</body>
    </html>
  );
}