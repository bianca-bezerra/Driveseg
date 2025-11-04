import { z } from "zod"

export const reservationSchema = z.object({
  vehicle: z.coerce.number(
    "O veículo é obrigatório"
  ),
  start_time: z
    .string()
    .min(1, "A data de início é obrigatória")
    .refine((val) => !isNaN(Date.parse(val)), "Formato de data inválido"),
  end_time: z
    .string()
    .min(1, "A data de término é obrigatória")
    .refine((val) => !isNaN(Date.parse(val)), "Formato de data inválido"),
  destination: z.string().min(1, "O destino é obrigatório"),
  purpose: z.string().optional(),
})
