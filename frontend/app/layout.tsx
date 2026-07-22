import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Web Research Agent",
  description: "Ask a research question. Watch it search, read, and cite its way to an answer.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="min-h-screen flex flex-col">
          <header className="border-b border-[var(--rule)]">
            <div className="max-w-5xl mx-auto px-6 py-5 flex items-center justify-between">
              <a href="/" className="font-display font-700 text-lg tracking-tight text-[var(--ink)]">
                <span className="text-[var(--teal)]">&#9679;</span> Research Agent
              </a>
              <nav className="flex gap-6 text-sm font-medium text-[var(--ink-soft)]">
                <a href="/" className="hover:text-[var(--ink)] transition-colors">New research</a>
                <a href="/history" className="hover:text-[var(--ink)] transition-colors">History</a>
              </nav>
            </div>
          </header>
          <main className="flex-1">{children}</main>
          <footer className="border-t border-[var(--rule)] py-6">
            <div className="max-w-5xl mx-auto px-6 text-xs text-[var(--ink-soft)] font-mono">
              AI Web Research Agent — portfolio project
            </div>
          </footer>
        </div>
      </body>
    </html>
  );
}
