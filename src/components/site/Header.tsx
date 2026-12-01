import Link from "next/link";
import { Logo } from "@/components/ui/Logo";
import { Icon } from "@/components/ui/Icon";
import { getCategories, getSettings, getSiteImages } from "@/lib/data/site";
import { HeaderSearch } from "./HeaderSearch";
import { getCurrentUser, isCurrentUserAdmin } from "@/lib/auth";
import { NavLinks } from "./NavLinks";
import { MobileMenu } from "./MobileMenu";
import { AccountMenu } from "./AccountMenu";

export async function Header() {
  const [settings, categories, user, admin, images] = await Promise.all([getSettings(), getCategories(), getCurrentUser(), isCurrentUserAdmin(), getSiteImages()]);
  const cats = categories.map((c) => ({ name: c.name, slug: c.slug }));
  return (
    <header className="sticky top-0 z-40 border-b border-line bg-card/95 lg:backdrop-blur">
      <a href="#main" className="sr-only-focusable absolute left-2 top-2 z-50 rounded bg-burgundy px-3 py-2 text-white">Skip to content</a>
      <div className="wrap flex h-16 items-center justify-between gap-1 sm:gap-4 lg:h-[68px]">
        <div className="flex items-center lg:hidden">
          <MobileMenu categories={cats} />
        </div>
        <div className="min-w-0 flex-1 text-center lg:flex-none lg:text-left">
          <Logo name={settings.shop_name} uploadedId={images.logo} />
        </div>
        <NavLinks categories={cats} />
        <div className="flex shrink-0 items-center lg:gap-3">
          <HeaderSearch />
          <Link href="/saved" className="grid h-10 w-10 place-items-center text-espresso hover:text-burgundy sm:h-11 sm:w-11" aria-label="Saved designs">
            <Icon name="heart-outline" size={20} />
          </Link>
          <AccountMenu user={user ? { name: user.name, email: user.email } : null} isAdmin={admin} />
        </div>
      </div>
    </header>
  );
}
