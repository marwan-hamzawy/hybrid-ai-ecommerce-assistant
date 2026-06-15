import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Gromuse AI Grocery Assistant",
  description: "Frontend UI for a SaaS e-commerce AI assistant."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="font-sans antialiased">{children}</body>
    </html>
  );
}
