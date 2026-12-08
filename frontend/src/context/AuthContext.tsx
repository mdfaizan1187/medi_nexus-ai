import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { Session } from "@supabase/supabase-js";
import { supabase } from "../lib/supabase";
import { api } from "../api/client";
import type { Profile } from "../types";

interface AuthValue { session: Session | null; profile: Profile | null; loading: boolean; configured: boolean; signIn: (email: string, password: string) => Promise<void>; signOut: () => Promise<void>; refreshProfile: () => Promise<void>; }
const AuthContext = createContext<AuthValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);

  async function refreshProfile() {
    if (!supabase) return;
    const { data } = await supabase.auth.getSession();
    if (!data.session) { setProfile(null); return; }
    const response = await api.get("/auth/me");
    setProfile(response.data?.profile ?? response.data);
  }

  useEffect(() => {
    if (!supabase) { setLoading(false); return; }
    supabase.auth.getSession().then(async ({ data }) => {
      setSession(data.session);
      if (data.session) {
        try { await refreshProfile(); } catch { setProfile(null); }
      }
      setLoading(false);
    });
    const { data: listener } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession);
      if (!nextSession) setProfile(null);
      else window.setTimeout(() => refreshProfile().catch(() => setProfile(null)), 0);
    });
    return () => listener.subscription.unsubscribe();
  }, []);

  async function signIn(email: string, password: string) {
    if (!supabase) throw new Error("Supabase is not configured. Add the VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY values to .env.");
    const { error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) throw error;
    await refreshProfile();
  }
  async function signOut() {
    if (supabase) await supabase.auth.signOut();
    setSession(null); setProfile(null);
  }
  const value = useMemo(() => ({ session, profile, loading, configured: !!supabase, signIn, signOut, refreshProfile }), [session, profile, loading]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used inside AuthProvider");
  return value;
}