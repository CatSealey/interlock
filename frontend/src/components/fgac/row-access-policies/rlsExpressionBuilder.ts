import { slugify } from "@/utils/slugify";

export interface RLSCondition {
  column: string;
  operator: string;
  valueType: "literal" | "context";
  value: string;
  connector: "AND" | "OR";
}

export const RLS_OPERATORS = ["=", "!=", ">", "<", ">=", "<=", "IN", "NOT IN", "LIKE", "IS NULL", "IS NOT NULL"];

export const RLS_CONTEXT_FUNCTIONS = [
  "CURRENT_USER()",
  "CURRENT_ROLE()",
  "CURRENT_ACCOUNT()",
  "CURRENT_DATABASE()",
  "CURRENT_SCHEMA()",
  "CURRENT_REGION()",
  "CURRENT_TIMESTAMP()",
];

export const RLS_EMPTY_CONDITION: RLSCondition = { column: "", operator: "=", valueType: "literal", value: "", connector: "AND" };

function formatRlsValue(condition: RLSCondition): string {
  const { operator, valueType, value } = condition;
  if (operator === "IS NULL" || operator === "IS NOT NULL") return "";
  if (valueType === "context") return ` ${value}`;
  if (operator === "IN" || operator === "NOT IN") {
    const items = value.split(",").map((item) => item.trim()).filter(Boolean);
    const quoted = items.map((item) => (Number.isNaN(Number(item)) ? `'${item.replace(/'/g, "''")}'` : item));
    return ` (${quoted.join(", ")})`;
  }
  return ` ${Number.isNaN(Number(value)) ? `'${value.replace(/'/g, "''")}'` : value}`;
}

export function buildRlsExpression(conditions: RLSCondition[]): string {
  return conditions
    .filter((condition) => condition.column)
    .map((condition, index) => {
      const clause = `${condition.column} ${condition.operator}${formatRlsValue(condition)}`;
      return index === 0 ? clause : `${condition.connector} ${clause}`;
    })
    .join(" ");
}

// Standardized so policy names are short and consistent regardless of who
// creates them: a sequence number (so multiple policies on the same table's
// same column don't collide) + table + primary column + "rls". The detail
// that used to live in the name (operator, value) now lives in the comment.
export function buildRlsPolicyName(
  tableName: string, conditions: RLSCondition[], sequence: number,
): string {
  const primaryColumn = conditions.find((condition) => condition.column)?.column ?? "";
  const seqPart = String(sequence).padStart(3, "0");
  const parts = [seqPart, tableName, primaryColumn, "rls"].filter(Boolean).map(slugify);
  return parts.join("_");
}

const RLS_OPERATOR_PHRASES: Record<string, string> = {
  "=": "equals",
  "!=": "does not equal",
  ">": "is greater than",
  "<": "is less than",
  ">=": "is at least",
  "<=": "is at most",
  "IN": "is in",
  "NOT IN": "is not in",
  "LIKE": "matches",
  "IS NULL": "is null",
  "IS NOT NULL": "is not null",
};

function rlsConditionPhrase(condition: RLSCondition): string {
  if (!condition.column) return "";
  const phrase = RLS_OPERATOR_PHRASES[condition.operator] ?? condition.operator.toLowerCase();
  if (condition.operator === "IS NULL" || condition.operator === "IS NOT NULL") {
    return `${condition.column} ${phrase}`;
  }
  const valueText = condition.operator === "IN" || condition.operator === "NOT IN"
    ? condition.value.split(",").map((item) => item.trim()).filter(Boolean).join(", ")
    : condition.value.replace(/\(\)$/, "");
  return `${condition.column} ${phrase} ${valueText}`;
}

// The detailed, human-readable summary that goes in the comment field now
// that the policy name itself is just a short sequence + table + column.
export function buildRlsPolicyComment(tableName: string, conditions: RLSCondition[]): string {
  const clause = conditions
    .map((condition, index) => {
      const phrase = rlsConditionPhrase(condition);
      if (!phrase) return null;
      return index === 0 ? phrase : `${condition.connector.toLowerCase()} ${phrase}`;
    })
    .filter(Boolean)
    .join(" ");
  return clause ? `Restricts ${tableName} rows where ${clause}` : "";
}
