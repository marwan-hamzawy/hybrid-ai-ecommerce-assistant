"use client";

import { AnimatePresence, motion } from "framer-motion";
import { Bot, Info, Maximize2, Minimize2, Send, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { nutritionChips } from "@/lib/data";
import { countWords, limitWordsPreservingSpaces } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

type Mode = "choice" | "quick" | "custom";
type ChatMessage = { role: "user" | "assistant"; text: string };
type CustomProduct = { product_name: string; brand?: string | null };

const caution =
  "our Assistant may do some mistakes. Please verify labels and nutrition details on the physical product packaging before purchase.";

export function AssistantModal({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  const [expanded, setExpanded] = useState(false);
  const [mode, setMode] = useState<Mode>("choice");

  function close() {
    onOpenChange(false);
    setTimeout(() => {
      setExpanded(false);
      setMode("choice");
    }, 180);
  }

  return (
    <AnimatePresence>
      {open ? (
        <motion.div
          className="fixed inset-0 z-50 flex items-center justify-center bg-grocery-deep/28 px-4 py-8 backdrop-blur-sm"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
        >
          <motion.section
            initial={{ y: 28, scale: 0.95, opacity: 0 }}
            animate={{ y: 0, scale: 1, opacity: 1 }}
            exit={{ y: 20, scale: 0.97, opacity: 0 }}
            transition={{ type: "spring", stiffness: 260, damping: 25 }}
            className={`relative flex max-h-[88vh] min-h-[560px] w-full flex-col overflow-hidden rounded-[1.15rem] border border-white/70 bg-[#fbfdfb] shadow-soft ${
              expanded ? "max-w-[920px]" : "max-w-[620px]"
            }`}
          >
            <div className="flex items-center justify-between border-b border-grocery-teal/10 px-5 py-4">
              <button
                onClick={() => setMode("choice")}
                className="flex items-center gap-2 rounded-full px-2 py-1 text-sm font-black text-grocery-deep hover:bg-grocery-mint"
              >
                <Bot size={19} className="text-grocery-teal" />
                Assistant
              </button>
              <div className="flex items-center gap-2">
                <button
                  aria-label={expanded ? "Minimize assistant" : "Maximize assistant"}
                  onClick={() => setExpanded((value) => !value)}
                  className="flex h-9 w-9 items-center justify-center rounded-full hover:bg-grocery-mint"
                >
                  {expanded ? <Minimize2 size={17} /> : <Maximize2 size={17} />}
                </button>
                <button
                  aria-label="Close assistant"
                  onClick={close}
                  className="flex h-9 w-9 items-center justify-center rounded-full hover:bg-red-50 hover:text-red-700"
                >
                  <X size={19} />
                </button>
              </div>
            </div>

            <AnimatePresence mode="wait">
              {mode === "choice" ? (
                <ChoiceMode key="choice" onSelect={setMode} />
              ) : mode === "quick" ? (
                <QuickChatMode key="quick" />
              ) : (
                <CustomChatMode key="custom" />
              )}
            </AnimatePresence>

            {mode === "choice" ? (
              <div className="group absolute bottom-5 right-5">
                <button className="flex h-11 w-11 items-center justify-center rounded-full border border-grocery-teal/15 bg-white text-grocery-deep shadow-card">
                  <Info size={21} />
                </button>
                <div className="pointer-events-none absolute bottom-14 right-0 w-72 translate-y-2 rounded-xl bg-grocery-deep p-3 text-xs font-medium leading-5 text-white opacity-0 shadow-soft transition group-hover:translate-y-0 group-hover:opacity-100">
                  {caution}
                </div>
              </div>
            ) : null}
          </motion.section>
        </motion.div>
      ) : null}
    </AnimatePresence>
  );
}

function ChoiceMode({ onSelect }: { onSelect: (mode: Mode) => void }) {
  return (
    <motion.div
      className="flex flex-1 flex-col px-7 py-8"
      initial={{ opacity: 0, x: 16 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: -16 }}
    >
      <div className="text-center">
        <p className="text-3xl font-black leading-tight text-grocery-deep">Morning, How can i help U</p>
      </div>
      <div className="mt-16 grid flex-1 grid-cols-1 gap-5 sm:grid-cols-2">
        <motion.button
          whileHover={{ y: -5 }}
          whileTap={{ scale: 0.98 }}
          onClick={() => onSelect("quick")}
          className="min-h-[180px] rounded-[1rem] border border-grocery-teal/15 bg-white p-7 text-left text-4xl font-black leading-tight text-grocery-deep shadow-card transition hover:border-grocery-lime hover:bg-grocery-mint"
        >
          3al
          <span className="block">Tayer</span>
        </motion.button>
        <motion.button
          whileHover={{ y: -5 }}
          whileTap={{ scale: 0.98 }}
          onClick={() => onSelect("custom")}
          className="min-h-[180px] rounded-[1rem] border border-grocery-teal/15 bg-white p-7 text-left text-4xl font-black leading-tight text-grocery-deep shadow-card transition hover:border-grocery-lime hover:bg-grocery-mint"
        >
          Customed
        </motion.button>
      </div>
    </motion.div>
  );
}

function QuickChatMode() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([
    { role: "assistant", text: "Tell me what grocery you need and I will answer directly." }
  ]);
  const words = countWords(input);

  function submit() {
    if (!input.trim() || words > 8) return;
    const question = input.trim();
    setMessages((current) => [
      ...current,
      { role: "user", text: question },
      { role: "assistant", text: `Direct pick: try the closest matching item for "${question}". For nutrition details, switch to Customed mode.` }
    ]);
    setInput("");
  }

  return (
    <motion.div className="flex flex-1 flex-col overflow-hidden" initial={{ opacity: 0, x: 18 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -18 }}>
      <div className="px-6 pt-5 text-center">
        <h2 className="text-3xl font-black text-grocery-deep">3al Tayer</h2>
        <p className="mt-4 rounded-2xl bg-grocery-mint px-4 py-3 text-sm font-semibold leading-6 text-grocery-deep">
          This mode gives direct answers. Want details and ask for nutrients? Go for Customed mode.
        </p>
      </div>
      <ChatMessages messages={messages} />
      <div className="border-t border-grocery-teal/10 p-5">
        <div className="mb-2 text-right text-xs font-bold text-grocery-deep/55">{words}/8</div>
        <div className="flex gap-3">
          <Input
            value={input}
            onChange={(event) => setInput(limitWordsPreservingSpaces(event.target.value, 8))}
            onKeyDown={(event) => {
              if (event.key === "Enter") submit();
            }}
            placeholder="Ask fast..."
          />
          <Button size="icon" onClick={submit} disabled={!input.trim()}>
            <Send size={17} />
          </Button>
        </div>
      </div>
    </motion.div>
  );
}

function CustomChatMode() {
  const [selected, setSelected] = useState<string[]>([]);
  const [details, setDetails] = useState("");
  const [started, setStarted] = useState(false);
  const [followUp, setFollowUp] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const sessionId = useRef(makeSessionId());
  const detailWords = countWords(details);
  const followWords = countWords(followUp);
  const canStart = selected.length > 0 || details.trim().length > 0;

  useEffect(() => {
    const currentSessionId = sessionId.current;
    return () => {
      void resetCustomSession(currentSessionId);
    };
  }, []);

  function toggleChip(chip: string) {
    setSelected((current) => (current.includes(chip) ? current.filter((item) => item !== chip) : [...current, chip]));
  }

  async function startChat() {
    if (!canStart || detailWords > 15) return;
    const message = details.trim() || selected.join(" ");
    const summary = [selected.join(", "), details.trim()].filter(Boolean).join(" - ");
    setStarted(true);
    await sendCustomMessage(message, summary || "Custom nutrition request", selected);
  }

  async function askFollowUp() {
    if (!followUp.trim() || followWords > 15) return;
    const question = followUp.trim();
    setFollowUp("");
    await sendCustomMessage(question, question, []);
  }

  async function sendCustomMessage(message: string, displayText: string, constraints: string[]) {
    if (isLoading) return;

    setIsLoading(true);
    setMessages((current) => [...current, { role: "user", text: displayText }, { role: "assistant", text: "Thinking..." }]);

    const controller = new AbortController();
    const timeoutId = window.setTimeout(() => controller.abort(), 45000);

    try {
      const response = await fetch(`${getBackendBaseUrl()}/api/chat/custom`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: controller.signal,
        body: JSON.stringify({
          session_id: sessionId.current,
          message,
          constraints,
        }),
      });

      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.detail || "The assistant is temporarily unavailable. Please try again.");
      }

      const answer = formatCustomAnswer(data.answer, data.products || []);
      setMessages((current) => [...current.slice(0, -1), { role: "assistant", text: answer }]);
    } catch (error) {
      const message =
        error instanceof DOMException && error.name === "AbortError"
          ? "The assistant took too long to respond. Please try again."
          : error instanceof Error
            ? error.message
            : "The assistant is temporarily unavailable. Please try again.";
      setMessages((current) => [...current.slice(0, -1), { role: "assistant", text: message }]);
    } finally {
      window.clearTimeout(timeoutId);
      setIsLoading(false);
    }
  }

  if (started) {
    return (
      <motion.div className="flex flex-1 flex-col overflow-hidden" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -16 }}>
        <div className="border-b border-grocery-teal/10 px-6 py-4">
          <h2 className="text-center text-2xl font-black text-grocery-deep">Customed</h2>
        </div>
        <ChatMessages messages={messages} />
        <div className="border-t border-grocery-teal/10 p-5">
          <div className="mb-2 text-right text-xs font-bold text-grocery-deep/55">{followWords}/15</div>
          <div className="flex gap-3">
            <Input
              value={followUp}
              onChange={(event) => setFollowUp(limitWordsPreservingSpaces(event.target.value, 15))}
              onKeyDown={(event) => {
                if (event.key === "Enter") askFollowUp();
              }}
              placeholder="Ask another query..."
              disabled={isLoading}
            />
            <Button size="icon" onClick={askFollowUp} disabled={!followUp.trim() || isLoading}>
              <Send size={17} />
            </Button>
          </div>
        </div>
      </motion.div>
    );
  }

  return (
    <motion.div className="flex flex-1 flex-col px-7 py-8" initial={{ opacity: 0, x: 18 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -18 }}>
      <h2 className="text-center text-4xl font-black leading-tight text-grocery-deep">Specify what u need</h2>
      <div className="mt-9">
        <p className="mb-3 text-lg font-black text-grocery-deep">nutriments:</p>
        <div className="hide-scrollbar flex gap-3 overflow-x-auto pb-3">
          {nutritionChips.map((chip) => {
            const active = selected.includes(chip);
            return (
              <button
                key={chip}
                onClick={() => toggleChip(chip)}
                className={`shrink-0 rounded-2xl border px-5 py-3 text-sm font-black transition ${
                  active
                    ? "border-grocery-lime bg-grocery-lime text-grocery-deep shadow-card"
                    : "border-grocery-teal/15 bg-white text-grocery-deep hover:border-grocery-teal/35"
                }`}
              >
                {chip}
              </button>
            );
          })}
        </div>
      </div>
      <div className="mt-auto pt-10">
        <label className="text-2xl font-black text-grocery-deep" htmlFor="custom-details">
          Explain more
        </label>
        <div className="mt-2 text-right text-sm font-bold text-grocery-deep/55">{detailWords}/15</div>
        <Input
          id="custom-details"
          value={details}
          onChange={(event) => setDetails(limitWordsPreservingSpaces(event.target.value, 15))}
          onKeyDown={(event) => {
            if (event.key === "Enter") startChat();
          }}
          placeholder="Example: snacks for training days"
          className="mt-2"
          disabled={isLoading}
        />
        <Button className="mt-5 w-full" variant="lime" onClick={startChat} disabled={!canStart || isLoading}>
          {isLoading ? "Checking products..." : "Start Customed chat"}
        </Button>
      </div>
    </motion.div>
  );
}

function ChatMessages({ messages }: { messages: ChatMessage[] }) {
  const renderedMessages = useMemo(() => messages, [messages]);

  return (
    <div className="flex-1 space-y-4 overflow-y-auto px-6 py-6">
      {renderedMessages.map((message, index) => (
        <motion.div
          key={`${message.text}-${index}`}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
        >
          <div
            className={`max-w-[78%] rounded-2xl px-4 py-3 text-sm font-semibold leading-6 ${
              message.role === "user" ? "rounded-br-sm bg-grocery-lime text-grocery-deep" : "rounded-bl-sm bg-white text-grocery-deep shadow-card"
            }`}
          >
            {message.text}
          </div>
        </motion.div>
      ))}
    </div>
  );
}

function makeSessionId() {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `custom-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function getBackendBaseUrl() {
  return process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";
}

async function resetCustomSession(sessionId: string) {
  try {
    await fetch(`${getBackendBaseUrl()}/api/chat/custom/reset/${encodeURIComponent(sessionId)}`, {
      method: "POST",
      keepalive: true,
    });
  } catch {
    // The backend may already be offline while the modal is closing.
  }
}

function formatCustomAnswer(answer: string, products: CustomProduct[]) {
  const productLines = products
    .slice(0, 2)
    .map((product) => {
      const brand = product.brand ? ` (${product.brand})` : "";
      return `- ${product.product_name}${brand}`;
    })
    .join("\n");

  if (!productLines) {
    return answer || "I could not find products that satisfy the selected constraints.";
  }

  return `Recommended products:\n${productLines}`;
}
