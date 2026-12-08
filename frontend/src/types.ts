export type Role = "network_admin" | "facility_manager" | "inventory_officer" | "procurement_officer";
export interface Profile { id: string; auth_user_id?: string; full_name?: string; email?: string; role: Role; facility_id?: string | null; is_active?: boolean; }
export interface ApiRecord { id?: string; name?: string; [key: string]: unknown; }
export interface ApiList<T = ApiRecord> { data: T[]; total?: number; }
