export type Product = {
  name: string;
  detail: string;
  weight: string;
  price: string;
  image: string;
  count?: number;
};

export const categories = [
  { name: "Vegetable", detail: "Local market", icon: "🥦" },
  { name: "Snacks & Breads", detail: "In store delivery", icon: "🥖" },
  { name: "Fruits", detail: "Comical free", icon: "🥕" },
  { name: "Chicken legs", detail: "Frozen Meat", icon: "🍗" },
  { name: "Milk & Dairy", detail: "Process food", icon: "🧃" }
];

export const needProducts: Product[] = [
  { name: "Beetroot", detail: "(Local shop)", weight: "500 gm.", price: "17.29$", image: "/assets/beetroot.webp" },
  { name: "Italian Avocado", detail: "(Local shop)", weight: "500 gm.", price: "12.29$", image: "/assets/avocado.webp", count: 1 },
  { name: "Szam amm", detail: "(Process food)", weight: "500 gm.", price: "14.29$", image: "/assets/szam.webp" },
  { name: "Beef Mixed", detail: "(Cut Bone)", weight: "500 gm.", price: "16.29$", image: "/assets/beef.webp" },
  { name: "Cold drinks", detail: "(Sprite)", weight: "500 gm.", price: "18.29$", image: "/assets/sprite.webp" },
  { name: "Plant Hunter", detail: "(Frozen pack)", weight: "500 gm.", price: "20.29$", image: "/assets/plant-hunter.webp" },
  { name: "Deshi Gajor", detail: "(Local Carrot)", weight: "500 gm.", price: "19.29$", image: "/assets/carrot.webp" },
  { name: "Deshi Shosha", detail: "(Local Cucumber)", weight: "500 gm.", price: "04.29$", image: "/assets/cucumber.webp" },
  { name: "Lays chips", detail: "(Bacon)", weight: "500 gm.", price: "21.29$", image: "/assets/lays.webp", count: 2 },
  { name: "Badhakopi", detail: "(Local Cabbage)", weight: "500 gm.", price: "09.29$", image: "/assets/cabbage.webp" }
];

export const weeklyProducts: Product[] = [
  { name: "Organic frozen deer", detail: "", weight: "500 gm.", price: "14.29$", image: "/assets/deer.webp" },
  { name: "Fresh Coral frozen fish", detail: "", weight: "500 gm.", price: "18.29$", image: "/assets/fish.webp" },
  { name: "Bonduelle royal mix", detail: "", weight: "500 gm.", price: "20.29$", image: "/assets/royal-mix.webp" },
  { name: "Frozen boneless meat", detail: "", weight: "500 gm.", price: "08.29$", image: "/assets/frozen-meat.webp", count: 2 },
  { name: "Halal frozen Chicken", detail: "", weight: "500 gm.", price: "15.29$", image: "/assets/chicken.webp" }
];

export const promos = [
  { image: "/assets/promo-rice.webp", alt: "Save 29 grocery discount" },
  { image: "/assets/promo-peanut.webp", alt: "Discount 30 grocery discount" },
  { image: "/assets/promo-skipppy.webp", alt: "Up to 50 discount" },
  { image: "/assets/promo-cereal.webp", alt: "Free ship discount" }
];

export const nutritionChips = [
  "high protein",
  "low fat",
  "low sugar",
  "gluten-free",
  "vegan",
  "nut-free",
  "high calcium"
];
