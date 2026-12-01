"use client";
import { useEffect, useRef, useState } from "react";
import { Icon } from "@/components/ui/Icon";

/** Shares a product link: the phone's share sheet when available, otherwise WhatsApp / copy link. */
export function ShareButton({ path, title, text, size = "md" }: { path: string; title: string; text: string; size?: "sm" | "md" }) {
  const [menu, setMenu] = useState(false);
  const [copied, setCopied] = useState(false);
  const box = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (!menu) return;
    const close = (e: MouseEvent) => { if (!box.current?.contains(e.target as Node)) setMenu(false); };
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setMenu(false);
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", esc);
    return () => { document.removeEventListener("mousedown", close); document.removeEventListener("keydown", esc); };
  }, [menu]);
  const url = () => new URL(path, window.location.origin).toString();
  async function onClick() {
    if (typeof navigator !== "undefined" && typeof navigator.share === "function") {
      try { await navigator.share({ title, text, url: url() }); } catch { /* cancelled */ }
      return;
    }
    setMenu((m) => !m);
  }
  async function copy() {
    try { await navigator.clipboard.writeText(url()); setCopied(true); setTimeout(() => setCopied(false), 2000); } catch { window.prompt("Copy this link", url()); }
  }
  const dim = size === "md" ? "h-11 w-11" : "h-10 w-10";
  return (
    <span className="relative" ref={box}>
      <button type="button" onClick={() => void onClick()} className={`grid ${dim} place-items-center rounded-full border border-line bg-card text-espresso hover:text-burgundy`} aria-label={`Share ${title}`} aria-expanded={menu}>
        <Icon name="share" size={19} />
      </button>
      {menu ? (
        <span className="fade-in absolute right-0 top-full z-30 mt-2 w-48 rounded-md border border-line bg-card p-1 text-[15px] shadow-[var(--shadow-panel)]" role="menu">
          <a role="menuitem" className="block rounded px-3 py-2 hover:bg-champagne" target="_blank" rel="noopener noreferrer" onClick={() => setMenu(false)}
            href={`https://wa.me/?text=${encodeURIComponent(`${text}\n${typeof window === "undefined" ? "" : url()}`)}`}>Share on WhatsApp</a>
          <button role="menuitem" type="button" className="block w-full rounded px-3 py-2 text-left hover:bg-champagne" onClick={() => void copy()}>{copied ? "Link copied ✓" : "Copy link"}</button>
        </span>
      ) : null}
    </span>
  );
}
