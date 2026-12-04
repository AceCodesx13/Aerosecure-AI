const SESSION_KEY = "aerosecure-session";


export async function login(username, password) {
  const response = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const result = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(result?.detail ?? `Login failed (${response.status})`);
  }

  const session = {
    token: result.access_token,
    username: result.username,
    role: result.role,
  };
  sessionStorage.setItem(SESSION_KEY, JSON.stringify(session));
  return session;
}


export function loadSession() {
  try {
    const session = JSON.parse(sessionStorage.getItem(SESSION_KEY));
    if (!session?.token || !session?.username || !session?.role) {
      return null;
    }
    return session;
  } catch {
    return null;
  }
}


export function clearSession() {
  sessionStorage.removeItem(SESSION_KEY);
}
