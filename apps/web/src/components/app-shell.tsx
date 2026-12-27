/** The page area. The header, menu and footer are in app/layout.tsx, so they stay still between pages. */
export function AppShell({ children }: { children: React.ReactNode }) {
  return <main id="content" className="enter mx-auto min-h-[70vh] max-w-6xl px-5 pb-12 pt-6 sm:px-8 sm:pt-10">{children}</main>;
}
