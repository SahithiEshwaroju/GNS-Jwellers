"use client";
import { useEffect, useRef, useState } from "react";
import { Icon } from "@/components/ui/Icon";

/** Desktop: inline search box. Smaller screens: a search button that opens a search bar under the header. */
export function HeaderSearch() {
  const [open, setOpen] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (!open) return;
    input.current?.focus();
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);
  return (
    <>
      <form action="/jewellery" role="search" className="relative hidden xl:block">
        <label htmlFor="header-search" className="sr-only">Search jewellery</label>
        <input id="header-search" name="q" type="search" placeholder="Search jewellery..." className="input h-10 w-[230px] pr-10" maxLength={80} />
        <button type="submit" className="absolute right-1 top-1/2 grid h-9 w-9 -translate-y-1/2 place-items-center text-espresso" aria-label="Search">
          <Icon name="search" />
        </button>
      </form>
      <button type="button" className="grid h-10 w-10 place-items-center text-espresso hover:text-burgundy sm:h-11 sm:w-11 xl:hidden" aria-label={open ? "Close search" : "Search jewellery"} aria-expanded={open} aria-controls="search-bar" onClick={() => setOpen(!open)}>
        <Icon name={open ? "close-x" : "search"} size={20} />
      </button>
      {open ? (
        <div id="search-bar" className="fade-in absolute inset-x-0 top-full z-40 border-b border-line bg-card px-4 py-3 shadow-[var(--shadow-panel)] xl:hidden">
          <form action="/jewellery" role="search" className="wrap">
            <label htmlFor="bar-search" className="sr-only">Search jewellery</label>
            <div className="relative">
              <input ref={input} id="bar-search" name="q" type="search" placeholder="Search by name, code, category or tag…" className="input pr-12" maxLength={80} />
              <button type="submit" className="absolute right-1 top-1/2 grid h-10 w-10 -translate-y-1/2 place-items-center text-espresso" aria-label="Search">
                <Icon name="search" />
              </button>
            </div>
          </form>
        </div>
      ) : null}
    </>
  );
}
