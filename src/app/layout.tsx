import type { Metadata } from "next";
import localFont from "next/font/local";
import Link from "next/link";
import type { ReactNode } from "react";
import "./globals.css";

const rubik = localFont({ src: "../../assets/fonts/Rubik.ttf", variable: "--font-rubik", weight: "300 900" });

export const metadata: Metadata = {
  title: "ВАШ ДРУГ ТУПОЙ — мультсериал",
  description: "Юмористический мультсериал про Витю, самопровозглашённого гения. Вертикальные серии с озвучкой Fish Audio.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="ru" className={rubik.variable}>
      <body className="min-h-screen bg-[#1d1533] text-[#fff8ea] antialiased">
        <header className="border-b border-white/10">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-5 py-4">
            <Link href="/" className="text-xl font-black uppercase tracking-tight">
              Ваш друг <span className="rounded-md bg-[#ffd23f] px-2 text-[#1d1533]">тупой</span>
            </Link>
            <nav className="flex gap-5 text-sm font-semibold text-white/70">
              <Link href="/#episodes" className="hover:text-[#ffd23f]">Серии</Link>
              <Link href="/#heroes" className="hover:text-[#ffd23f]">Герои</Link>
            </nav>
          </div>
        </header>
        {children}
      </body>
    </html>
  );
}
