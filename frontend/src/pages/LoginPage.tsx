import { useState, type FormEvent } from "react";

import { ApiError } from "../services/api";
import { useAuth } from "../services/auth";
import { Alert, Card } from "../components/ui";

export function LoginPage() {
  const { signIn } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (pending) return;
    setPending(true);
    setError(null);
    try {
      await signIn(email, password);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong. Please try again.");
      setPending(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-4 py-10">
      <img src="/entrelacs-logo.png" alt="Entrelacs" className="mx-auto mb-4 h-20 w-20" />
      <h1 className="mb-6 text-center text-2xl font-semibold text-teal-900">Wellbeing Portal</h1>
      <Card>
        <form onSubmit={onSubmit} className="space-y-4" noValidate>
          <h2 className="text-lg font-medium">Sign in</h2>
          {error && <Alert>{error}</Alert>}
          <div className="space-y-1">
            <label htmlFor="email" className="block text-sm font-medium">
              Email
            </label>
            <input
              id="email"
              type="email"
              autoComplete="username"
              required
              className="input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <div className="space-y-1">
            <label htmlFor="password" className="block text-sm font-medium">
              Password
            </label>
            <input
              id="password"
              type="password"
              autoComplete="current-password"
              required
              className="input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button type="submit" className="btn-primary w-full" disabled={pending}>
            {pending ? "Signing in…" : "Sign in"}
          </button>
        </form>
      </Card>
      <p className="mt-4 text-sm text-slate-600">
        Local demo accounts are listed in the README. All data is synthetic.
      </p>
    </main>
  );
}
