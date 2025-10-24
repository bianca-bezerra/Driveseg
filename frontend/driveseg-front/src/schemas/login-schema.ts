import { z } from 'zod'

export const loginSchema = z.object({
  username: z
    .string().min(3, 'Usuário deve ter no mínimo 3 caracteres'),
  password: z.string().min(8, 'Senha deve ter no mínimo 8 caracteres'),
})