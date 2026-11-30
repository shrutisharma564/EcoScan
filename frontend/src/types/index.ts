export const CATEGORIES = ["t-shirt", "shirt", "jeans", "trousers", "dress", "skirt", "jacket", "sweater", "hoodie", "shorts", "saree", "kurta", "other"];
export const MATERIALS = ["cotton", "polyester", "wool", "linen", "viscose", "nylon", "silk", "acrylic"];

export type Page = "home" | "login" | "signup" | "dashboard" | "scanner" | "analysis" | "rewards" | "history" | "profile" | "about" | "forgot-password" | "reset-password";

export interface User { id: number; name: string; email: string; created_at: string }
export interface SourceRef { id: string; citation: string; url: string }
export interface Recognition {
  category: string; subcategory: string; color: string; material: string;
  material_confidence: "low" | "medium" | "high"; pattern: string; description: string;
}
export interface Estimate {
  footprint_kg_co2e: number; footprint_low: number | null; footprint_high: number | null; savings_kg_co2e: number;
  emission_factor: number; basis: "garment" | "fibre"; boundary: string; understates: boolean; sources: SourceRef[];
}
export interface AnalyzeResponse { recognition: Recognition; suggested_weight_kg: number; estimate: Estimate | null; needs_confirmation: boolean }
export interface Scan extends Estimate {
  id: number; ts: string; category: string; material: string; weight_kg: number;
  material_source: "ai" | "user"; color: string; description: string;
}
export interface LedgerEntry { activity_id: string; points: number; reason: string; ts: string }
export interface Badge { id: string; name: string; desc: string; icon: string; earned?: boolean; awarded_at?: string | null }
export interface Recommendation { action: string; text: string }
export interface CalcResponse {
  scan: Scan; points_awarded: LedgerEntry[]; points_earned: number; balance: number; new_badges: Badge[]; recommendations: Recommendation[];
}
export interface MonthRow { month: string; scans: number; footprint_kg_co2e: number; savings_kg_co2e: number }
export interface Dashboard {
  total_scans: number; total_footprint_kg_co2e: number; total_savings_kg_co2e: number; points: number;
  recent_scans: Scan[]; category_breakdown: Record<string, number>; material_footprint: Record<string, number>;
  monthly: MonthRow[]; badges_earned: number; badges_total: number;
}
export interface Offer { id: string; title: string; description: string; cost: number; valid_days: number }
export interface Redemption {
  id: number; offer_id: string; title: string; cost: number; code: string; status: "active" | "used" | "expired";
  ts: string; expires_at: string; used_at: string | null;
}
export interface RewardsData { balance: number; offers: Offer[]; ledger: LedgerEntry[]; redemptions: Redemption[] }
