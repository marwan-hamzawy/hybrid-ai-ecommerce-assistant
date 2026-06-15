import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        background: "#f3f6f4",
        foreground: "#092e2c",
        card: "#ffffff",
        "grocery-teal": "#045f5b",
        "grocery-deep": "#033f3c",
        "grocery-lime": "#b8f05a",
        "grocery-mint": "#e9f7ee",
        "grocery-orange": "#d76d31"
      },
      boxShadow: {
        soft: "0 18px 50px rgba(7, 48, 45, 0.12)",
        card: "0 16px 34px rgba(7, 48, 45, 0.08)"
      },
      borderRadius: {
        xl: "0.75rem",
        "2xl": "1rem",
        "3xl": "1.35rem"
      },
      fontFamily: {
        sans: ["var(--font-inter)", "Inter", "Segoe UI", "Arial", "sans-serif"]
      }
    }
  },
  plugins: []
};

export default config;
