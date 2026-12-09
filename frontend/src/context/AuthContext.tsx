import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { Session } from "@supabase/supabase-js";
import { supabase } from "../lib/supabase";
import { api, DEMO_TOKEN_KEY } from "../api/client";
import type { Profile } from "../types";

const DEMO_EXPIRY_KEY = "medinexus_demo_expiry";

interface AuthValue {
  session: Session | null;
  profile: Profile | null;
  loading: boolean;
  configured: boolean;
  isDemo: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  startDemo: () => Promise<void>;
  signOut: () => Promise<void>;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthValue | null>(null);

function clearDemoSession() {
  sessionStorage.removeItem(DEMO_TOKEN_KEY);
  sessionStorage.removeItem(DEMO_EXPIRY_KEY);
}

function getStoredDemoProfile(): Profile | null {
  const token = sessionStorage.getItem(DEMO_TOKEN_KEY);
  const expiry = Number(sessionStorage.getItem(DEMO_EXPIRY_KEY) || 0);

  if (!token || !expiry || Date.now() >= expiry) {
    clearDemoSession();
    return null;
  }

  return {
    id: "demo-viewer",
    full_name: "Guest Demo",
    role: "demo_viewer",
    facility_id: null,
    is_active: true,
    is_demo: true,
  };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);

  async function refreshProfile() {
    if (!supabase) return;
    const { data } = await supabase.auth.getSession();
    if (!data.session) {
      setProfile(null);
      return;
    }
    const response = await api.get("/auth/me");
    setProfile(response.data?.profile ?? response.data);
  }

  async function startDemo() {
    // Do not keep a staff session active alongside a guest session.
    if (supabase) {
      const { data } = await supabase.auth.getSession();
      if (data.session) await supabase.auth.signOut();
    }

    // Clear any previous/expired guest token before requesting a new one.
    clearDemoSession();

    const response = await api.post("/demo/session");
    const token = response.data?.access_token;
    const expiresIn = Number(response.data?.expires_in);

    if (!token || !Number.isFinite(expiresIn) || expiresIn <= 0) {
      throw new Error("The demo session could not be created.");
    }

    sessionStorage.setItem(DEMO_TOKEN_KEY, token);
    sessionStorage.setItem(
      DEMO_EXPIRY_KEY,
      String(Date.now() + expiresIn * 1000),
    );

    setSession(null);
    setProfile({
      id: "demo-viewer",
      full_name: "Guest Demo",
      role: "demo_viewer",
      facility_id: null,
      is_active: true,
      is_demo: true,
    });
  }

  async function signIn(email: string, password: string) {
    if (!supabase) {
      throw new Error("Supabase is not configured. Add VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY to the frontend environment.");
    }

    clearDemoSession();
    const { error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) throw error;
    await refreshProfile();
  }

  async function signOut() {
    clearDemoSession();
    if (supabase && session) {
      await supabase.auth.signOut();
    }
    setSession(null);
    setProfile(null);
  }

  useEffect(() => {
    let active = true;

    async function initialize() {
      const demoProfile = getStoredDemoProfile();

      if (demoProfile) {
        if (active) {
          setProfile(demoProfile);
          setLoading(false);
        }
        return;
      }

      if (!supabase) {
        if (active) setLoading(false);
        return;
      }

      const { data } = await supabase.auth.getSession();
      if (!active) return;

      setSession(data.session);
      if (data.session) {
        try {
          await refreshProfile();
        } catch {
          if (active) setProfile(null);
        }
      }
      if (active) setLoading(false);
    }

    initialize();

    if (!supabase) {
      return () => {
        active = false;
      };
    }

    const { data: listener } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession);

      if (!nextSession) {
        if (!sessionStorage.getItem(DEMO_TOKEN_KEY)) {
          setProfile(null);
        }
      } else {
        clearDemoSession();
        window.setTimeout(() => refreshProfile().catch(() => setProfile(null)), 0);
      }
    });

    return () => {
      active = false;
      listener.subscription.unsubscribe();
    };
  }, []);

  const isDemo = profile?.role === "demo_viewer" && profile?.is_demo === true;

  const value = useMemo(
    () => ({
      session,
      profile,
      loading,
      configured: !!supabase,
      isDemo,
      signIn,
      startDemo,
      signOut,
      refreshProfile,
    }),
    [session, profile, loading, isDemo],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used inside AuthProvider");
  return value;
}
