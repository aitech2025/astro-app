import Link from "next/link";
import { Compass, Heart, Home, MessageCircle, UserRound } from "lucide-react";

const items = [
  { href: "/", label: "Home", icon: Home },
  { href: "/predictions", label: "Predictions", icon: Compass },
  { href: "/ask", label: "Ask Astro", icon: MessageCircle },
  { href: "/compatibility", label: "Compatibility", icon: Heart },
  { href: "/profile", label: "Profile", icon: UserRound },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-canvas pb-20 lg:pb-0">
      <header className="border-b bg-white px-5 py-4">
        <Link href="/" className="font-semibold tracking-[.2em]">✧ ASTRO</Link>
      </header>
      <div className="mx-auto grid max-w-7xl lg:grid-cols-[220px_1fr]">
        <aside className="hidden min-h-[calc(100vh-57px)] border-r bg-white p-5 lg:block">
          <nav aria-label="Main" className="space-y-3">
            {items.map(({ href, label, icon: Icon }) => (
              <Link key={href} href={href} className="flex items-center gap-3 text-sm text-slate-600"><Icon size={17} />{label}</Link>
            ))}
          </nav>
        </aside>
        <main className="min-w-0 px-5 py-8 sm:px-8">{children}</main>
      </div>
      <nav aria-label="Main" className="fixed inset-x-0 bottom-0 z-10 grid grid-cols-5 border-t bg-white px-2 py-2 lg:hidden">
        {items.map(({ href, label, icon: Icon }) => (
          <Link key={href} href={href} className="flex flex-col items-center gap-1 py-1 text-[10px] text-slate-600"><Icon size={18} />{label}</Link>
        ))}
      </nav>
    </div>
  );
}
