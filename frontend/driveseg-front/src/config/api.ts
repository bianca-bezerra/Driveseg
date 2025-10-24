import { refresh as refreshToken } from "@/routes/auth";
import axios from "axios";
import { deleteTokens, getTokens, setToken } from "./token-manager";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

let isRefreshing = false;

api.interceptors.request.use(async request => {
  const { access } = await getTokens();
  if (access) request.headers.Authorization = `Bearer ${access}`;
  return request;
}, Promise.reject);

api.interceptors.response.use(
  response => response,
  async error => {
    const originalRequest = error.config;

    const isAuthEndpoint =
      originalRequest.url?.includes('/auth/login') ||
      originalRequest.url?.includes('/auth/refresh')

    if (
      error?.response?.status !== 401 ||
      isRefreshing ||
      isAuthEndpoint ||
      originalRequest._retry
    ) {
      return Promise.reject(error);
    }

    isRefreshing = true;
    originalRequest._retry = true;

    try {
      const { refresh } = getTokens();

      if (!refresh) {
        deleteTokens();
        return Promise.reject({
          message: "Refresh token inválido",
          status: 401,
        });
      }

      const { access, refresh: newRefresh } = await refreshToken({ refresh });

      if (!access) throw new Error("Falha ao renovar o token");

      await setToken({ access, refresh: newRefresh });

      originalRequest.headers.Authorization = `Bearer ${access}`;

      return api(originalRequest);

    } catch (refreshError) {
      deleteTokens();
      return Promise.reject({
        message: "Erro ao renovar sessão",
        status: 401
      });
    } finally {
      isRefreshing = false;
    }
  }
);

export default api;
