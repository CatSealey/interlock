import { slugify } from "@/utils/slugify";

// Standardized so policy names are consistent regardless of who creates
// them: a sequence number (so multiple policies on the same table don't
// collide) + table + "cls".
export function buildClsPolicyName(tableName: string, sequence: number): string {
  const seqPart = String(sequence).padStart(3, "0");
  return [seqPart, tableName, "cls"].filter(Boolean).map(slugify).join("_");
}

export function buildClsPolicyComment(tableName: string): string {
  return `Column-level masking governance for ${tableName}`;
}
