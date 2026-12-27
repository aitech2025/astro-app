import type { Config } from "tailwindcss";

export default {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: { DEFAULT: "#0E2230", soft: "#465C69" }, midnight: "#0E2230",
        gold: { DEFAULT: "#F7AB0A", deep: "#875000", pale: "#FFEDC4" },
        canvas: "#E8EFF2", sky: "#C9E2EC", line: "#CBD8DE",
        good: { DEFAULT: "#0B5A4A", pale: "#D3EDE4" }, care: { DEFAULT: "#8F2C12", pale: "#FBDDD3" },
      },
      fontFamily: { sans: ['"Anek Latin Variable"', "system-ui", "sans-serif"] },
      borderRadius: { card: "1.375rem" },
      transitionTimingFunction: { settle: "cubic-bezier(.22,.8,.2,1)" },
    },
  },
  plugins: [],
} satisfies Config;
