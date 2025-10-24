export type LoginRequest = {
  username: string
  password: string
}

export type LoginResponse = {
  username: string
  refresh: string
  access: string
}


export type RegisterRequest = {
  username: string,
  password: string,
  password2: string,
  email: string,
  first_name: string,
  last_name: string
}

export type RegisterResponse = {
  user: User
  message: string
}

export type User = {
  id: number,
  username: string,
  email: string,
  first_name: string,
  last_name: string,
  full_name: string,
  role: string
}

export type RefreshRequest = {
  refresh: string
}

export type RefreshResponse = {
  access: string
  refresh: string
}

export type Tokens = {
  access: string
  refresh: string
}

export type ChangePasswordRequest = {
  old_password: string,
  new_password: string,
  new_password2: string
}

export type LogoutResponse = {
  message: string
}