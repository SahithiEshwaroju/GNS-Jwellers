import Link from "next/link";

/** The GNS Jewellers logo. An uploaded logo (Admin → Images) replaces the built-in one on light backgrounds. */
export function Logo({ name, light = false, href = "/", uploadedId, mark = false, className = "" }: {
  name: string; tagline?: string; light?: boolean; href?: string; uploadedId?: string | null; mark?: boolean; className?: string;
}) {
  const builtIn = `/brand/${mark ? "logo-mark" : "logo"}${light ? "-light" : ""}.png`;
  const src = uploadedId && !light && !mark ? `/api/media/${uploadedId}` : builtIn;
  const dims = mark ? { width: 490, height: 565 } : { width: 1431, height: 565 };
  return (
    <Link href={href} className={`inline-flex items-center ${className}`} aria-label={`${name} — home`}>
      {/* eslint-disable-next-line @next/next/no-img-element -- static brand artwork / authorised redirect */}
      <img src={src} alt="" {...dims} className={mark ? "h-10 w-auto" : "h-8 w-auto max-w-full sm:h-10 lg:h-12"} />
    </Link>
  );
}
