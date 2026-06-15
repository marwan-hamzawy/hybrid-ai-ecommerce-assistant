"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { LockKeyhole, UserRound } from "lucide-react";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function SignInPage() {
  const router = useRouter();
  const [adminSelected, setAdminSelected] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!username.trim() || !password.trim()) {
      setError("Please enter username and password.");
      return;
    }
    if (username === "admin" && password === "202101214") {
      localStorage.setItem("gromuse-admin-auth", "true");
      router.push("/admin");
      return;
    }
    setError("Invalid admin credentials.");
  }

  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-10">
      <motion.section
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        className="relative w-full max-w-[620px] rounded-[1.15rem] border border-grocery-teal/10 bg-white px-6 pb-8 pt-16 shadow-soft sm:px-10"
      >
        <div className="absolute left-1/2 top-0 flex h-24 w-24 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full border-8 border-background bg-grocery-lime text-4xl shadow-card">
          🛒
        </div>

        <div className="grid grid-cols-2 gap-4">
          <Button variant="outline" disabled className="h-16 text-2xl">
            <UserRound size={22} />
            User
          </Button>
          <Button
            type="button"
            variant={adminSelected ? "lime" : "outline"}
            onClick={() => {
              setAdminSelected(true);
              setError("");
            }}
            className="h-16 text-2xl"
          >
            <LockKeyhole size={22} />
            Admin
          </Button>
        </div>

        {adminSelected ? (
          <motion.form initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} onSubmit={submit} className="mt-9 space-y-5">
            <div>
              <label className="mb-2 block text-lg font-black text-grocery-deep" htmlFor="username">
                Username
              </label>
              <Input id="username" value={username} onChange={(event) => setUsername(event.target.value)} autoComplete="username" />
            </div>
            <div>
              <label className="mb-2 block text-lg font-black text-grocery-deep" htmlFor="password">
                Password
              </label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                autoComplete="current-password"
              />
            </div>
            {error ? <p className="rounded-xl bg-red-50 px-4 py-3 text-sm font-bold text-red-700">{error}</p> : null}
            <Button type="submit" className="w-full" variant="lime">
              Sign in as Admin
            </Button>
          </motion.form>
        ) : (
          <p className="mt-8 rounded-2xl bg-grocery-mint px-4 py-4 text-center text-sm font-semibold text-grocery-deep">
            Select Admin to continue. User access is visible for now but not clickable.
          </p>
        )}
      </motion.section>
    </main>
  );
}
