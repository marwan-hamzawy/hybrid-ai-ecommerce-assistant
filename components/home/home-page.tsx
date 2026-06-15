"use client";

import Image from "next/image";
import Link from "next/link";
import { ArrowRight, Bot, Menu, Search, ShoppingCart, UserRound, Zap } from "lucide-react";
import { useState } from "react";
import { motion } from "framer-motion";
import { categories, needProducts, promos, weeklyProducts } from "@/lib/data";
import { Button } from "@/components/ui/button";
import { ProductCard } from "@/components/home/product-card";
import { AssistantModal } from "@/components/assistant/assistant-modal";

export function HomePage() {
  const [assistantOpen, setAssistantOpen] = useState(false);

  return (
    <main className="mx-auto min-h-screen max-w-[1180px] px-4 py-5 sm:px-6 lg:px-8">
      <section className="rounded-[1.25rem] bg-grocery-teal px-5 py-4 text-white shadow-soft">
        <div className="flex items-center gap-4">
          <button className="flex h-10 w-10 items-center justify-center rounded-full hover:bg-white/10" aria-label="Open menu">
            <Menu size={22} />
          </button>
          <div className="flex min-w-[112px] items-center gap-2 text-sm font-bold">
            <ShoppingCart size={18} className="text-grocery-lime" />
            <span>Gromuse</span>
          </div>
          <label className="relative hidden flex-1 md:block">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-grocery-deep/45" size={17} />
            <input
              className="h-10 w-full rounded-full bg-white px-11 text-xs font-medium text-grocery-deep outline-none"
              placeholder="Search for Grocery, Store, Vegetable or Meat"
            />
          </label>
          <p className="ml-auto hidden items-center gap-2 text-xs font-semibold lg:flex">
            <Zap size={15} className="fill-grocery-lime text-grocery-lime" />
            Order now and get it within 15-min!
          </p>
          <button className="flex h-10 w-10 items-center justify-center rounded-full bg-white text-grocery-deep" aria-label="Open cart">
            <ShoppingCart size={18} />
          </button>
          <Link
            href="/signin"
            className="flex h-11 w-11 items-center justify-center rounded-full bg-grocery-lime text-grocery-deep shadow-sm transition hover:scale-105"
            aria-label="Open sign in"
          >
            <UserRound size={20} />
          </Link>
        </div>
      </section>

      <section className="relative mt-4 overflow-hidden rounded-[1.2rem] bg-grocery-teal px-8 py-11 text-white shadow-soft sm:px-12">
        <div className="relative z-10 max-w-[470px]">
          <h1 className="max-w-[360px] text-4xl font-black leading-tight tracking-normal sm:text-5xl">
            We bring the store to your door
          </h1>
          <p className="mt-5 max-w-[360px] text-sm font-medium leading-6 text-white/82">
            Get organic produce and sustainably sourced groceries delivery at up to 4% off grocery.
          </p>
          <Button variant="lime" className="mt-7 rounded-lg px-8">
            Shop now
          </Button>
        </div>
        <div className="absolute bottom-0 right-4 h-[78%] w-[42%] min-w-[260px]">
          <Image src="/assets/hero-bag.webp" alt="Grocery bag" fill className="object-contain object-bottom" priority />
        </div>
      </section>

      <section className="mt-8 grid grid-cols-2 gap-3 md:grid-cols-6">
        {categories.map((category) => (
          <motion.button
            key={category.name}
            whileHover={{ y: -3 }}
            className="flex min-h-[74px] items-center justify-between rounded-lg bg-white px-4 text-left shadow-card"
          >
            <span>
              <span className="block text-sm font-bold text-grocery-deep">{category.name}</span>
              <span className="text-[0.68rem] text-grocery-deep/42">{category.detail}</span>
            </span>
            <span className="text-3xl">{category.icon}</span>
          </motion.button>
        ))}
        <button className="flex min-h-[74px] items-center justify-center rounded-lg bg-grocery-lime text-sm font-bold text-grocery-deep shadow-card">
          <span className="mr-2 flex h-8 w-8 items-center justify-center rounded-full bg-white">
            <ArrowRight size={16} />
          </span>
          See all
        </button>
      </section>

      <ProductSection title="You might need" products={needProducts} />

      <section className="mt-12 grid grid-cols-2 gap-5 lg:grid-cols-4">
        {promos.map((promo) => (
          <motion.div key={promo.image} whileHover={{ y: -4 }} className="overflow-hidden rounded-lg shadow-card">
            <Image src={promo.image} alt={promo.alt} width={260} height={380} className="h-full w-full object-cover" />
          </motion.div>
        ))}
      </section>

      <section className="mt-12">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-black text-grocery-deep">Weekly best selling items</h2>
          <button className="flex items-center gap-2 text-sm font-semibold text-grocery-orange">
            See more <ArrowRight size={15} />
          </button>
        </div>
        <div className="hide-scrollbar mt-5 flex gap-3 overflow-x-auto pb-2">
          {["Frozen food", "Vegetables", "Snacks", "Chicken", "Meat & Ball", "Dairy & Milk", "Chocolate", "Fruits"].map((item, index) => (
            <button
              key={item}
              className={`shrink-0 rounded-full px-4 py-2 text-xs font-bold shadow-sm ${
                index === 0 ? "bg-grocery-teal text-white" : "bg-white text-grocery-deep"
              }`}
            >
              {item}
            </button>
          ))}
        </div>
        <div className="mt-5 grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-5">
          {weeklyProducts.map((product) => (
            <ProductCard key={product.name} product={product} />
          ))}
        </div>
      </section>

      <motion.button
        aria-label="Open intelligent assistant"
        onClick={() => setAssistantOpen(true)}
        whileHover={{ scale: 1.08, rotate: -2 }}
        whileTap={{ scale: 0.96 }}
        className="fixed bottom-8 right-8 z-40 flex h-16 w-16 items-center justify-center rounded-full bg-grocery-lime text-grocery-deep shadow-soft ring-8 ring-white/70"
      >
        <Bot size={30} />
      </motion.button>

      <AssistantModal open={assistantOpen} onOpenChange={setAssistantOpen} />
    </main>
  );
}

function ProductSection({ title, products }: { title: string; products: typeof needProducts }) {
  return (
    <section className="mt-12">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-black text-grocery-deep">{title}</h2>
        <button className="flex items-center gap-2 text-sm font-semibold text-grocery-orange">
          See more <ArrowRight size={15} />
        </button>
      </div>
      <div className="mt-5 grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-5">
        {products.map((product) => (
          <ProductCard key={`${title}-${product.name}`} product={product} />
        ))}
      </div>
    </section>
  );
}
