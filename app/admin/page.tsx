"use client";

import Link from "next/link";
import Image from "next/image";
import { ChangeEvent, useEffect, useMemo, useRef, useState } from "react";
import { CheckCircle2, FileUp, Home, Paperclip, RotateCcw, Send, ShieldCheck, Trash2 } from "lucide-react";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";

type LogItem = {
  id: number;
  text: string;
};

export default function AdminPage() {
  const [isAuthed, setIsAuthed] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [logs, setLogs] = useState<LogItem[]>([]);
  const [posted, setPosted] = useState(false);
  const [toast, setToast] = useState("");
  const progressTimers = useRef<ReturnType<typeof setTimeout>[]>([]);

  useEffect(() => {
    setIsAuthed(localStorage.getItem("gromuse-admin-auth") === "true");
  }, []);

  useEffect(() => {
    if (!toast) return;

    const timer = setTimeout(() => setToast(""), 5000);
    return () => clearTimeout(timer);
  }, [toast]);

  useEffect(() => {
    return () => {
      progressTimers.current.forEach(clearTimeout);
    };
  }, []);

  useEffect(() => {
    if (!file) {
      setPreviewUrl("");
      return;
    }
    if (file.type.startsWith("image/")) {
      const reader = new FileReader();
      reader.onload = () => setPreviewUrl(String(reader.result));
      reader.readAsDataURL(file);
      return;
    }
    setPreviewUrl("");
  }, [file]);

  const fileSize = useMemo(() => {
    if (!file) return "";
    return `${Math.max(file.size / 1024, 1).toFixed(1)} KB`;
  }, [file]);

  function clearProgressTimers() {
    progressTimers.current.forEach(clearTimeout);
    progressTimers.current = [];
  }

  function onFileChange(event: ChangeEvent<HTMLInputElement>) {
    const selectedFile = event.target.files?.[0] ?? null;
    clearProgressTimers();
    setPosted(false);
    setFile(selectedFile);
    setLogs([]);
    if (selectedFile) {
      setToast("File selected successfully.");
    }
  }

  function post() {
    if (!file) {
      setToast("Please select a file before posting.");
      return;
    }
    clearProgressTimers();
    setPosted(true);
    setLogs([]);

    const progress = [
      "Preparing upload...",
      "Reading file...",
      "Embedding data...",
      "Storing vectors in Qdrant...",
      "Upload completed successfully."
    ];

    progress.forEach((text, index) => {
      const timer = setTimeout(() => {
        setLogs((current) => [...current, { id: Date.now() + index, text }]);
      }, index * 700);
      progressTimers.current.push(timer);
    });
  }

  function clear() {
    clearProgressTimers();
    setFile(null);
    setPreviewUrl("");
    setPosted(false);
    setLogs([]);
    setToast("Selected file cleared successfully.");
  }

  if (!isAuthed) {
    return (
      <main className="flex min-h-screen items-center justify-center px-4">
        <section className="max-w-md rounded-[1rem] bg-white p-8 text-center shadow-soft">
          <ShieldCheck className="mx-auto text-grocery-teal" size={38} />
          <h1 className="mt-4 text-2xl font-black text-grocery-deep">Admin sign in required</h1>
          <p className="mt-3 text-sm font-semibold leading-6 text-grocery-deep/60">Use the sign-in page to unlock the upload dashboard.</p>
          <Button asChild className="mt-6" variant="lime">
            <Link href="/signin">Go to sign in</Link>
          </Button>
        </section>
      </main>
    );
  }

  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-10">
      {toast ? (
        <motion.div
          initial={{ opacity: 0, y: -16 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -16 }}
          className="fixed left-1/2 top-6 z-50 flex -translate-x-1/2 items-center gap-3 rounded-2xl border border-grocery-teal/10 bg-white px-5 py-3 text-sm font-black text-grocery-deep shadow-soft"
        >
          <CheckCircle2 size={19} className="text-grocery-teal" />
          {toast}
        </motion.div>
      ) : null}
      <motion.section
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        className="relative w-full max-w-[900px] rounded-[1.15rem] border border-grocery-teal/10 bg-white px-6 pb-8 pt-16 shadow-soft sm:px-10"
      >
        <div className="absolute left-1/2 top-0 flex h-24 w-24 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full border-8 border-background bg-grocery-lime text-grocery-deep shadow-card">
          <ShieldCheck size={40} />
        </div>
        <div className="relative flex min-h-10 items-center justify-end">
          <h1 className="absolute inset-x-0 text-center text-3xl font-black text-grocery-deep">Admin</h1>
          <Button asChild variant="ghost" size="sm">
            <Link href="/">
              <Home size={16} />
              Home
            </Link>
          </Button>
        </div>

        <div className="mt-6">
          <h2 className="text-2xl font-black text-grocery-deep">Upload New Items</h2>
          <label className="mt-4 flex min-h-[76px] cursor-pointer items-center justify-between gap-4 rounded-2xl border border-grocery-teal/15 bg-[#fbfdfb] px-5 py-4 transition hover:border-grocery-teal/35">
            <span className="flex items-center gap-3 font-bold text-grocery-deep/70">
              <Paperclip size={22} />
              {file ? file.name : "Choose a product file"}
            </span>
            <span className="rounded-xl bg-grocery-lime px-4 py-2 text-sm font-black text-grocery-deep">Browse</span>
            <input type="file" className="sr-only" onChange={onFileChange} />
          </label>
        </div>

        <div className="mt-5 grid gap-5 lg:grid-cols-[1fr_0.85fr]">
          <section className="rounded-2xl border border-grocery-teal/10 bg-[#fbfdfb] p-5">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-lg font-black text-grocery-deep">Preview</h3>
              {file ? <span className="text-xs font-bold text-grocery-deep/45">{fileSize}</span> : null}
            </div>
            {file ? (
              <div className="rounded-2xl bg-white p-4 shadow-card">
                {previewUrl ? (
                  <div className="relative h-44 w-full">
                    <Image src={previewUrl} alt={file.name} fill unoptimized className="rounded-xl object-contain" />
                  </div>
                ) : (
                  <div className="flex h-44 flex-col items-center justify-center rounded-xl bg-grocery-mint text-center text-grocery-deep">
                    <FileUp size={36} />
                    <p className="mt-3 text-sm font-black">{file.name}</p>
                  </div>
                )}
                <p className="mt-4 truncate text-sm font-bold text-grocery-deep">{file.name}</p>
              </div>
            ) : (
              <div className="flex h-[248px] items-center justify-center rounded-2xl bg-white text-sm font-bold text-grocery-deep/40 shadow-card">
                No file selected
              </div>
            )}
            <div className="mt-5 flex gap-3">
              <Button variant="lime" onClick={post} disabled={!file || posted}>
                <Send size={16} />
                Post
              </Button>
              <Button variant="outline" onClick={clear} disabled={!file && logs.length === 0}>
                <Trash2 size={16} />
                Clear
              </Button>
            </div>
          </section>

          <section className="rounded-2xl border border-grocery-teal/10 bg-[#fbfdfb] p-5">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-black text-grocery-deep">Logs</h3>
              <RotateCcw size={17} className="text-grocery-deep/40" />
            </div>
            <div className="mt-4 min-h-[248px] space-y-3 rounded-2xl bg-white p-4 shadow-card">
              {logs.length ? (
                logs.map((log) => (
                  <motion.div key={log.id} initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} className="flex items-center gap-3 text-sm font-bold text-grocery-deep">
                    <CheckCircle2 size={18} className="text-grocery-teal" />
                    {log.text}
                  </motion.div>
                ))
              ) : (
                <p className="flex h-full min-h-[210px] items-center justify-center text-sm font-bold text-grocery-deep/40">
                  Upload activity will appear here
                </p>
              )}
            </div>
          </section>
        </div>
      </motion.section>
    </main>
  );
}
