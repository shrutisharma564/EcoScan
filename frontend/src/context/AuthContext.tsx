import { createContext, useCallback, useContext, useEffect, useState } from "react";
import type { ReactNode } from "react";
import { api, setUnauthorizedHandler, tokenStore } from "../services/api";
import type { User } from "../types";

interface Auth {
  user: User | null; loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void; setUser: (u: User) => void;
}
const Ctx = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(!!tokenStore.get());

  const logout = useCallback(() => { tokenStore.clear(); setUser(null); try { localStorage.removeItem("ecoscan_last_analysis"); } catch { /* ignore */ } }, []);

  useEffect(() => {
    setUnauthorizedHandler(logout);
    if (!tokenStore.get()) return;
    api.me().then((r) => setUser(r.user)).catch(() => tokenStore.clear()).finally(() => setLoading(false));
  }, [logout]);

  const login = async (email: string, password: string) => { const r = await api.login(email, password); tokenStore.set(r.token); setUser(r.user); };
  const signup = async (name: string, email: string, password: string) => { const r = await api.signup(name, email, password); tokenStore.set(r.token); setUser(r.user); };

  return <Ctx.Provider value={{ user, loading, login, signup, logout, setUser }}>{children}</Ctx.Provider>;
}

export function useAuth(): Auth {
  const v = useContext(Ctx);
  if (!v) throw new Error("useAuth must be used inside AuthProvider");
  return v;
}
