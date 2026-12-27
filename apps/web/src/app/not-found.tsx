import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { PageTitle, primary } from "@/components/ui";

export default function NotFound() {
  return <AppShell><PageTitle title="There is no page here">The address may be wrong, or the page may have moved.</PageTitle><Link href="/" className={primary}>Go to the home page</Link></AppShell>;
}
