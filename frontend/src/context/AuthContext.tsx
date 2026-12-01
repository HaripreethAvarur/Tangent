// Who is logged in: the token, the profile, and signing in and out. Every screen can read it.

import { createContext, useCallback, useContext, useEffect, useState } from "react"; // React tools

import { deleteLoginToken, readLoginToken, saveLoginToken } from "../saved_login/login_token_storage"; // saved token
import { ServerProblem } from "../server_calls/call_server"; // failed call shape
import { logOutOnServer } from "../server_calls/login_calls"; // POST /logout
import { getProfile, Profile } from "../server_calls/profile_calls"; // GET /profile

type AuthValue = {
  status: "loading" | "signedOut" | "signedIn"; // loading also covers "server unreachable, retry"
  loginToken: string;
  profile: Profile | null;
  startupProblem: string | null; // shown on the splash screen with a retry button
  signIn: (newToken: string) => Promise<void>;
  signOut: () => Promise<void>;
  refreshProfile: () => Promise<void>;
  retry: () => void;
};

const AuthContext = createContext<AuthValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [status, setStatus] = useState<AuthValue["status"]>("loading");
  const [loginToken, setLoginToken] = useState<string>("");
  const [profile, setProfile] = useState<Profile | null>(null);
  const [startupProblem, setStartupProblem] = useState<string | null>(null);
  const [attempt, setAttempt] = useState<number>(0); // changing it re-runs the start-up check

  const loadSession = useCallback(async (token: string | null): Promise<void> => {
    if (!token) return setStatus("signedOut");
    try {
      setProfile(await getProfile(token)); // also proves the token still works
      setLoginToken(token);
      setStatus("signedIn");
    } catch (error) {
      if ((error as ServerProblem).status === 401) { await deleteLoginToken(); return setStatus("signedOut"); }
      setStartupProblem((error as ServerProblem).message); // for example no internet: keep the token, offer retry
    }
  }, []);

  useEffect(() => { readLoginToken().then(loadSession); }, [attempt, loadSession]);

  const value: AuthValue = {
    status, loginToken, profile, startupProblem,
    signIn: async (newToken) => { await saveLoginToken(newToken); await loadSession(newToken); },
    signOut: async () => { await logOutOnServer(loginToken); await deleteLoginToken(); setProfile(null); setLoginToken(""); setStatus("signedOut"); },
    refreshProfile: async () => setProfile(await getProfile(loginToken)),
    retry: () => { setStartupProblem(null); setAttempt(attempt + 1); },
  };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthValue {
  return useContext(AuthContext)!; // always inside AuthProvider (see App.tsx)
}
