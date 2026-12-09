import type { Checkin, CheckinList, Me, Overview, Team } from "./types";

const TOKEN_KEY = "wellbeing.token";

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }

  get isNetwork() {
    return this.status === 0;
  }
}

let onUnauthorized: () => void = () => {};

export const tokenStore = {
  get: () => sessionStorage.getItem(TOKEN_KEY),
  set: (token: string) => sessionStorage.setItem(TOKEN_KEY, token),
  clear: () => sessionStorage.removeItem(TOKEN_KEY),
  onUnauthorized: (handler: () => void) => {
    onUnauthorized = handler;
  },
};

async function request<T>(path: string, init: { method?: string; body?: unknown } = {}): Promise<T> {
  const token = tokenStore.get();
  let response: Response;
  try {
    response = await fetch(path, {
      method: init.method ?? "GET",
      headers: {
        ...(init.body !== undefined ? { "Content-Type": "application/json" } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: init.body !== undefined ? JSON.stringify(init.body) : undefined,
    });
  } catch {
    throw new ApiError(0, "Could not reach the server. Check your connection and try again.");
  }

  if (response.status === 401 && token) onUnauthorized();
  if (!response.ok) {
    const detail = await response.json().then((b: { detail?: unknown }) => b.detail).catch(() => undefined);
    throw new ApiError(response.status, typeof detail === "string" ? detail : `Request failed (${response.status})`);
  }
  return (await response.json()) as T;
}

export type Answers = { connected: number | null; supported: number | null; workload: number | null };
export type CompleteAnswers = { [K in keyof Answers]: number };

export const api = {
  login: (email: string, password: string) =>
    request<{ access_token: string }>("/api/auth/login", { method: "POST", body: { email, password } }),
  me: () => request<Me>("/api/auth/me"),
  checkins: () => request<CheckinList>("/api/checkins"),
  checkin: (id: number) => request<Checkin>(`/api/checkins/${id}`),
  startCheckin: () => request<Checkin>("/api/checkins", { method: "POST" }),
  saveDraft: (id: number, answers: Answers) =>
    request<Checkin>(`/api/checkins/${id}`, { method: "PATCH", body: answers }),
  submit: (id: number, answers: CompleteAnswers) =>
    request<Checkin>(`/api/checkins/${id}/submit`, { method: "POST", body: answers }),
  teams: () => request<Team[]>("/api/hr/teams"),
  overview: (teamId: number | null) =>
    request<Overview>(teamId ? `/api/hr/overview?team_id=${teamId}` : "/api/hr/overview"),
};
