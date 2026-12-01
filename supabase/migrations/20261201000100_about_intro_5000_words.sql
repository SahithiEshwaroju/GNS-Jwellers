-- About Us introduction: allow about 5,000 words (40,000 characters) instead of 300 characters.
alter table public.site_settings drop constraint if exists site_settings_about_intro_check;
alter table public.site_settings add constraint site_settings_about_intro_check check (char_length(about_intro) <= 40000);
