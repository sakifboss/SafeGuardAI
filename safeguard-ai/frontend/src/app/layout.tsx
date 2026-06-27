import type { Metadata } from "next";
import "./globals.css";
import { Navbar } from "@/components/navbar";

export const metadata: Metadata = {
  title: "SafeGuard AI — Industrial Safety Agent",
  description: "Autonomous AI safety compliance & incident response for factories.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased">
        <Navbar />
        <main className="mx-auto max-w-7xl px-4 pb-20 pt-6">{children}</main>
      </body>
    </html>
  );
}
