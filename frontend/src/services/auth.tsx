import { useQuery, useQueryClient } from "@tanstack/react-query";
import { createContext, use, useCallback, useEffect, useMemo, useState, type ReactNode } from "react";

import { api, tokenStore } from "./api";
import type { Me } from "../domain/types";

type AuthState = {
  token: string | null;
  me: Me | undefined;
  isLoading: boolean;
  error: Error | null;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => void;
};

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [token, setToken] = useState(tokenStore.get);

  const signOut = useCallback(() => {
    tokenStore.clear();
    setToken(null);
    queryClient.clear();
    window.history.replaceState(null, "", "/");
  }, [queryClient]);

  useEffect(() => tokenStore.onUnauthorized(signOut), [signOut]);

  const me = useQuery({ queryKey: ["me", token], queryFn: api.me, enabled: token !== null, retry: false });

  const signIn = useCallback(async (email: string, password: string) => {
    const { access_token } = await api.login(email, password);
    tokenStore.set(access_token);
    setToken(access_token);
  }, []);

  const value = useMemo<AuthState>(
    () => ({
      token,
      me: me.data,
      isLoading: token !== null && me.isPending,
      error: me.error,
      signIn,
      signOut,
    }),
    [token, me.data, me.isPending, me.error, signIn, signOut],
  );

  return <AuthContext value={value}>{children}</AuthContext>;
}

export function useAuth(): AuthState {
  const ctx = use(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
