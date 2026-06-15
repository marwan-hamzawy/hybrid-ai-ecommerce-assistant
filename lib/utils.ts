import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function countWords(value: string) {
  return value.trim().split(/\s+/).filter(Boolean).length;
}

export function limitWordsPreservingSpaces(value: string, limit: number) {
  const normalized = value.replace(/^\s+/, "").replace(/\s+/g, " ");
  const words = normalized.trim().split(" ").filter(Boolean);

  if (words.length <= limit) {
    return normalized;
  }

  return words.slice(0, limit).join(" ");
}
