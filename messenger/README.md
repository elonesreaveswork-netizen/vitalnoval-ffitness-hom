# VitalNoval Messenger

Next.js community messenger with Supabase Auth, PostgreSQL persistence, row-level security and Realtime message updates.

## Configure backend
1. Create a Supabase project at https://supabase.com/dashboard.
2. In SQL Editor, run `supabase/schema.sql` from this directory.
3. In Vercel project settings, add these **Production, Preview and Development** variables:
   - `NEXT_PUBLIC_SUPABASE_URL`: Project URL from Supabase Project Settings → API.
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY`: Publishable/anon key from Supabase Project Settings → API.
4. Redeploy after saving the variables.
5. In Supabase Authentication → URL Configuration, set the Site URL to the Vercel production URL and add preview URLs to Redirect URLs if needed.

Never expose a Supabase service-role key in client code, GitHub, or a NEXT_PUBLIC variable.

## Local development
Copy `.env.example` to `.env.local`, fill in the public project URL and anon key, then run `npm install` and `npm run dev`.

## Current scope
Email/password sign-up and sign-in, authenticated community room, persistent messages, realtime inserts, basic display names, and RLS-protected reads/writes. Direct messages, attachments, moderation tools, abuse reporting, email delivery customization and end-to-end encryption are not included yet and must not be advertised as available.
