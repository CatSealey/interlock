import { Plus, X } from "lucide-react";
import { useColumns } from "@/hooks/useDatabase";
import { Select } from "@/components/ui/Select";
import { RLSCondition, RLS_OPERATORS, RLS_CONTEXT_FUNCTIONS } from "./rlsExpressionBuilder";

interface ConditionBuilderProps {
  databaseName: string;
  schemaName: string;
  tableName: string;
  conditions: RLSCondition[];
  expressionPreview: string;
  onUpdate: (index: number, patch: Partial<RLSCondition>) => void;
  onAdd: () => void;
  onRemove: (index: number) => void;
}

// The click-driven condition rows behind the RLS "builder" mode: each row is
// column/operator/value(-or-context-function), joined by AND/OR, compiled by
// the caller into the SQL expression shown in the preview below.
export function ConditionBuilder({
  databaseName, schemaName, tableName, conditions, expressionPreview, onUpdate, onAdd, onRemove,
}: ConditionBuilderProps) {
  const { data: columns = [] } = useColumns(databaseName, schemaName, tableName);

  return (
    <div className="space-y-2">
      {conditions.map((condition, index) => (
        <div key={index} className="p-3 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg space-y-2">
          {index > 0 && (
            <Select
              value={condition.connector}
              onChange={(event) => onUpdate(index, { connector: event.target.value as "AND" | "OR" })}
              options={[{ label: "AND", value: "AND" }, { label: "OR", value: "OR" }]}
              className="w-24 py-1"
            />
          )}
          <div className="grid grid-cols-12 gap-2 items-start">
            <div className="col-span-4">
              <Select
                value={condition.column}
                onChange={(event) => onUpdate(index, { column: event.target.value })}
                disabled={!tableName}
                options={[{ label: "Select column", value: "" }, ...columns.map((col) => ({ label: col, value: col }))]}
              />
            </div>
            <div className="col-span-3">
              <Select
                value={condition.operator}
                onChange={(event) => onUpdate(index, { operator: event.target.value })}
                options={RLS_OPERATORS.map((op) => ({ label: op, value: op }))}
              />
            </div>
            {condition.operator !== "IS NULL" && condition.operator !== "IS NOT NULL" && (
              <>
                <div className="col-span-2">
                  <Select
                    value={condition.valueType}
                    onChange={(event) => onUpdate(index, { valueType: event.target.value as "literal" | "context", value: "" })}
                    options={[{ label: "Value", value: "literal" }, { label: "Function", value: "context" }]}
                  />
                </div>
                <div className="col-span-2">
                  {condition.valueType === "context" ? (
                    <Select
                      value={condition.value}
                      onChange={(event) => onUpdate(index, { value: event.target.value })}
                      options={[{ label: "Select function", value: "" }, ...RLS_CONTEXT_FUNCTIONS.map((fn) => ({ label: fn, value: fn }))]}
                    />
                  ) : (
                    <input
                      value={condition.value}
                      onChange={(event) => onUpdate(index, { value: event.target.value })}
                      placeholder={condition.operator === "IN" || condition.operator === "NOT IN" ? "US, EU" : "SALES_MANAGER"}
                      className="w-full px-3 py-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg text-sm dark:text-white"
                    />
                  )}
                </div>
              </>
            )}
            <div className="col-span-1 flex justify-end">
              {conditions.length > 1 && (
                <button type="button" onClick={() => onRemove(index)} className="p-2 text-gray-400 hover:text-rose-600" title="Remove condition">
                  <X size={16} />
                </button>
              )}
            </div>
          </div>
        </div>
      ))}
      <button
        type="button"
        onClick={onAdd}
        className="w-full py-2 border border-dashed border-gray-300 dark:border-gray-700 rounded-lg text-sm text-gray-500 hover:text-primary-600 hover:border-primary-400 flex items-center justify-center gap-1.5"
      >
        <Plus size={14} /> Add condition
      </button>
      <div className="bg-gray-950 p-3 rounded-lg text-xs font-mono text-gray-300 overflow-auto border border-gray-800">
        {expressionPreview || "-- Add at least one condition to generate the SQL expression"}
      </div>
    </div>
  );
}
