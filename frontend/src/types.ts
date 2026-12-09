export type Role = "network_admin" | "facility_manager" | "inventory_officer" | "procurement_officer" | "demo_viewer";
export interface Profile { id: string; auth_user_id?: string; full_name?: string; email?: string | null; role: Role; facility_id?: string | null; is_active?: boolean; is_demo?: boolean; }
export interface ApiRecord { id?: string; name?: string; [key: string]: unknown; }
export interface ApiList<T = ApiRecord> { data: T[]; total?: number; }
