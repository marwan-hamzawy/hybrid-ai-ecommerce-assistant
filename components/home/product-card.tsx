"use client";

import Image from "next/image";
import { Minus, Plus } from "lucide-react";
import { motion } from "framer-motion";
import type { Product } from "@/lib/data";

export function ProductCard({ product }: { product: Product }) {
  return (
    <motion.article
      whileHover={{ y: -5 }}
      className="flex min-h-[232px] flex-col items-center rounded-lg bg-white p-4 text-center shadow-card"
    >
      <div className="relative mb-3 h-20 w-full">
        <Image src={product.image} alt={product.name} fill className="object-contain" sizes="160px" />
      </div>
      <h3 className="min-h-[42px] text-[0.88rem] font-semibold leading-tight text-grocery-deep">
        {product.name}
        {product.detail ? <span className="block">{product.detail}</span> : null}
      </h3>
      <p className="mt-1 text-xs text-grocery-deep/38">{product.weight}</p>
      <p className="mt-2 text-[1.35rem] font-black tracking-normal text-grocery-deep">{product.price}</p>
      <div className="mt-auto w-full rounded-b-xl bg-[#f2f6ef] px-3 py-2">
        {product.count ? (
          <div className="mx-auto flex h-9 max-w-[112px] items-center justify-between rounded-xl bg-grocery-lime px-2 text-grocery-deep">
            <button aria-label={`Decrease ${product.name}`} className="rounded-full border border-grocery-deep/45 p-1">
              <Minus size={14} />
            </button>
            <span className="font-bold">{product.count}</span>
            <button aria-label={`Increase ${product.name}`} className="rounded-full border border-grocery-deep/45 p-1">
              <Plus size={14} />
            </button>
          </div>
        ) : (
          <button
            aria-label={`Add ${product.name}`}
            className="mx-auto flex h-9 w-12 items-center justify-center rounded-xl text-grocery-deep transition hover:bg-grocery-lime"
          >
            <Plus size={22} strokeWidth={2.6} />
          </button>
        )}
      </div>
    </motion.article>
  );
}
