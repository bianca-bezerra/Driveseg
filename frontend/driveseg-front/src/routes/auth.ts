import api from "@/config/api";
import type {
  LoginRequest,
  LoginResponse,
  LogoutResponse,
  RefreshRequest,
  RefreshResponse,
  RegisterRequest,
  RegisterResponse,
  User,

} from "@/types/auth-types";

export async function login(data: LoginRequest): Promise<LoginResponse> {

  const { data: response } = await api.post<LoginResponse>(
    "/auth/login/",
    data
  );
  return response;
}

export async function register(data: RegisterRequest): Promise<RegisterResponse> {

  const { data: response } = await api.post<RegisterResponse>(
    "/auth/register/",
    data
  );
  return response;

}

export async function refresh(
  data: RefreshRequest
): Promise<RefreshResponse> {

  const { data: response } = await api.post(
    "/auth/refresh/",
    data
  );
  return response;

}

export async function logout(
): Promise<LogoutResponse> {

  const { data: response } = await api.post(
    "/auth/logout/"
  );
  return response;

}

export async function me(): Promise<User | null> {

  const { data: response } = await api.get("/auth/me");
  return response;

}



