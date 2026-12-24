import type { Metadata, Viewport } from "next";
import { Bricolage_Grotesque } from "next/font/google";
import "./globals.css";

const face = Bricolage_Grotesque({ subsets: ["latin"], variable: "--face" });

export const metadata: Metadata = {
  title: "Dog Mix Grid",
  description: "Every dog breed crossed with every other dog breed, in one giant photo grid.",
};
export const viewport: Viewport = { themeColor: "#16211c" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={face.variable}>
      <body>{children}</body>
    </html>
  );
}
