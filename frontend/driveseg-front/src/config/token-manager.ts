"use client";

import type { Tokens } from "@/types/auth-types";

export async function setToken(tokens: Tokens) {
  const setCookie = (name: string, value: string) => {
    const maxAge = name === 'token' ? 60 * 15 : 60 * 60 * 24 * 7;
    document.cookie = `${name}=${value}; path=/; max-age=${maxAge}; SameSite=Lax`;
  };

  deleteCookie("token");
  deleteCookie("refresh");

  setCookie("token", tokens.access);
  setCookie("refresh", tokens.refresh);
}

export function getTokens() {
  const getCookie = (name: string) => {
    const match = document.cookie.match(new RegExp(`(^| )${name}=([^;]+)`));
    return match ? match[2] : null;
  };

  return {
    access: getCookie("token"),
    refresh: getCookie("refresh"),
  };
}

export function deleteTokens() {
  const deleteCookie = (name: string) => {
    document.cookie = `${name}=; path=/; max-age=0; expires=Thu, 01 Jan 1970 00:00:00 GMT`;
  };

  deleteCookie("token");
  deleteCookie("refresh");
}

function deleteCookie(name: string) {
  document.cookie = `${name}=; path=/; max-age=0; expires=Thu, 01 Jan 1970 00:00:00 GMT`;
}