import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-xl text-sm font-semibold transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-grocery-lime disabled:pointer-events-none disabled:opacity-45",
  {
    variants: {
      variant: {
        default: "bg-grocery-teal text-white shadow-sm hover:bg-grocery-deep",
        lime: "bg-grocery-lime text-grocery-deep hover:brightness-95",
        ghost: "bg-transparent text-grocery-deep hover:bg-grocery-mint",
        outline: "border border-grocery-teal/15 bg-white text-grocery-deep hover:border-grocery-teal/35",
        danger: "bg-red-50 text-red-700 hover:bg-red-100"
      },
      size: {
        default: "h-11 px-5",
        sm: "h-9 px-3",
        icon: "h-10 w-10"
      }
    },
    defaultVariants: {
      variant: "default",
      size: "default"
    }
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    return <Comp className={cn(buttonVariants({ variant, size, className }))} ref={ref} {...props} />;
  }
);
Button.displayName = "Button";

export { Button, buttonVariants };
