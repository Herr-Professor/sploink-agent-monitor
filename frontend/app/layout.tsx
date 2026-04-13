import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Agent Monitor",
  description: "AI Agent Behavioral Monitoring System",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
