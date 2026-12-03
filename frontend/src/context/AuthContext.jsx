import { createContext, useContext, useState } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem("arth_token"));
  const [user, setUser] = useState(() => {
    const stored = localStorage.getItem("arth_user");
    return stored ? JSON.parse(stored) : null;
  });

  async function login(credentials) {
    const { data } = await api.post("/auth/login", credentials);
    localStorage.setItem("arth_token", data.data.access_token);
    localStorage.setItem("arth_user", JSON.stringify(data.data.user));
    setToken(data.data.access_token);
    setUser(data.data.user);
  }

  async function register(values) {
    await api.post("/auth/register", values);
  }

  async function logout() {
    try {
      await api.post("/auth/logout");
    } finally {
      localStorage.removeItem("arth_token");
      localStorage.removeItem("arth_user");
      setToken(null);
      setUser(null);
    }
  }

  return <AuthContext.Provider value={{ token, user, login, register, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
