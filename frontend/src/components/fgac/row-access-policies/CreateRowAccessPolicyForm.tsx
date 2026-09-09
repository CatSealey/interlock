import { useState, useEffect, useMemo } from "react";
import { CheckCircle, Plus, Wand2, Code2 } from "lucide-react";
import { useCreateRLSPolicy, useRLSPolicies } from "@/hooks/useRLS";
import { DatabaseScopeSelector } from "../shared/DatabaseScopeSelector";
import { OwnerRoleSelector } from "../shared/OwnerRoleSelector";
import { ConditionBuilder } from "./ConditionBuilder";
import {
  RLSCondition,
  RLS_EMPTY_CONDITION,
  buildRlsExpression,
  buildRlsPolicyName,
  buildRlsPolicyComment,
} from "./rlsExpressionBuilder";

export function CreateRowAccessPolicyForm() {
  const [rlsForm, setRlsForm] = useState({ policy_name: "", database_name: "", schema_name: "", table_name: "", expression: "", description: "", owner: "", owner_role_type: "ROLE" });
  const [rlsExpressionMode, setRlsExpressionMode] = useState<"builder" | "advanced">("builder");
  const [rlsConditions, setRlsConditions] = useState<RLSCondition[]>([{ ...RLS_EMPTY_CONDITION }]);
  const [rlsPolicyNameTouched, setRlsPolicyNameTouched] = useState(false);
  const [rlsCommentTouched, setRlsCommentTouched] = useState(false);

  const { data: policies = [] } = useRLSPolicies();
  const createRLSPolicy = useCreateRLSPolicy();
  const rowPolicies = useMemo(() => policies.filter((policy) => policy.policy_type === "ROW_ACCESS"), [policies]);
  const rlsNextSequence = useMemo(
    () => rowPolicies.filter((policy) => policy.table_name === rlsForm.table_name).length + 1,
    [rowPolicies, rlsForm.table_name],
  );

  useEffect(() => {
    const firstPolicy = rowPolicies[0];
    if (firstPolicy) {
      setRlsForm((current) => ({ ...current, database_name: current.database_name || firstPolicy.database_name || "", schema_name: current.schema_name || firstPolicy.schema_name || "", table_name: current.table_name || firstPolicy.table_name, expression: current.expression || firstPolicy.expression }));
    }
  }, [rowPolicies]);

  useEffect(() => {
    if (rlsExpressionMode !== "builder") return;
    const built = buildRlsExpression(rlsConditions);
    if (built) setRlsForm((current) => ({ ...current, expression: built }));
  }, [rlsConditions, rlsExpressionMode]);

  useEffect(() => {
    if (rlsPolicyNameTouched || !rlsForm.table_name) return;
    const generated = buildRlsPolicyName(rlsForm.table_name, rlsConditions, rlsNextSequence);
    if (generated) setRlsForm((current) => ({ ...current, policy_name: generated }));
  }, [rlsForm.table_name, rlsConditions, rlsPolicyNameTouched, rlsNextSequence]);

  useEffect(() => {
    if (rlsCommentTouched) return;
    const generated = buildRlsPolicyComment(rlsForm.table_name, rlsConditions);
    setRlsForm((current) => ({ ...current, description: generated }));
  }, [rlsForm.table_name, rlsConditions, rlsCommentTouched]);

  const updateRlsCondition = (index: number, patch: Partial<RLSCondition>) => {
    setRlsConditions((current) => current.map((condition, i) => (i === index ? { ...condition, ...patch } : condition)));
  };
  const addRlsCondition = () => setRlsConditions((current) => [...current, { ...RLS_EMPTY_CONDITION }]);
  const removeRlsCondition = (index: number) => setRlsConditions((current) => current.filter((_, i) => i !== index));

  return (
    <div>
      <div className="flex items-center gap-2 mb-6">
        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
          <Plus size={20} className="text-primary-600" />
        </div>
        <h3 className="text-lg font-semibold dark:text-white">
          Create Row Access Policy
        </h3>
      </div>
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Policy Name
          </label>
          <input
            type="text"
            value={rlsForm.policy_name}
            onChange={(event) => { setRlsPolicyNameTouched(true); setRlsForm({ ...rlsForm, policy_name: event.target.value }); }}
            placeholder="Auto-generated from the table and columns below"
            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
          />
          {!rlsPolicyNameTouched && rlsForm.policy_name && (
            <p className="text-[11px] text-gray-400 mt-1">Auto-generated from the table and filter columns below — edit it to take over naming yourself.</p>
          )}
        </div>
        <DatabaseScopeSelector
          value={rlsForm}
          onChange={(scope) => setRlsForm({ ...rlsForm, ...scope })}
        />
        <OwnerRoleSelector
          databaseName={rlsForm.database_name}
          ownerRoleType={rlsForm.owner_role_type}
          owner={rlsForm.owner}
          onOwnerRoleTypeChange={(owner_role_type) => setRlsForm({ ...rlsForm, owner_role_type })}
          onOwnerChange={(owner) => setRlsForm({ ...rlsForm, owner })}
        />
        <div>
          <div className="flex items-center justify-between mb-2">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300">
              Row Filter Logic (SQL Expression)
            </label>
            <div className="flex items-center gap-1 bg-gray-100 dark:bg-gray-900 p-0.5 rounded-lg border border-gray-200 dark:border-gray-700">
              <button
                type="button"
                onClick={() => setRlsExpressionMode("builder")}
                className={`px-2.5 py-1 text-xs font-semibold rounded-md flex items-center gap-1.5 transition-all ${rlsExpressionMode === "builder" ? "bg-white dark:bg-gray-800 text-primary-600 shadow-sm" : "text-gray-500"}`}
              >
                <Wand2 size={12} /> Builder
              </button>
              <button
                type="button"
                onClick={() => setRlsExpressionMode("advanced")}
                className={`px-2.5 py-1 text-xs font-semibold rounded-md flex items-center gap-1.5 transition-all ${rlsExpressionMode === "advanced" ? "bg-white dark:bg-gray-800 text-primary-600 shadow-sm" : "text-gray-500"}`}
              >
                <Code2 size={12} /> Advanced SQL
              </button>
            </div>
          </div>

          {rlsExpressionMode === "builder" ? (
            <ConditionBuilder
              databaseName={rlsForm.database_name}
              schemaName={rlsForm.schema_name}
              tableName={rlsForm.table_name}
              conditions={rlsConditions}
              expressionPreview={rlsForm.expression}
              onUpdate={updateRlsCondition}
              onAdd={addRlsCondition}
              onRemove={removeRlsCondition}
            />
          ) : (
            <textarea
              rows={4}
              value={rlsForm.expression}
              onChange={(event) => setRlsForm({ ...rlsForm, expression: event.target.value })}
              placeholder="CURRENT_ROLE() = 'SALES_MANAGER' AND REGION = CURRENT_USER()"
              className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all font-mono text-sm dark:text-white"
            ></textarea>
          )}
          {rlsExpressionMode === "advanced" && (
            <p className="text-[11px] text-gray-400 mt-1">Switching back to Builder regenerates the expression from the condition rows above; manual edits made here will be lost.</p>
          )}
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Comment
          </label>
          <textarea
            rows={2}
            value={rlsForm.description}
            onChange={(event) => { setRlsCommentTouched(true); setRlsForm({ ...rlsForm, description: event.target.value }); }}
            placeholder="Auto-generated from the conditions above"
            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all text-sm dark:text-white"
          ></textarea>
          {!rlsCommentTouched && rlsForm.description && (
            <p className="text-[11px] text-gray-400 mt-1">Auto-generated to hold the detail the short policy name no longer carries — edit it to take over yourself.</p>
          )}
        </div>
        <button
          type="button"
          onClick={() => createRLSPolicy.mutate({ ...rlsForm, database_name: rlsForm.database_name || "", schema_name: rlsForm.schema_name || "", columns_affected: Array.from(new Set(rlsConditions.map((condition) => condition.column).filter(Boolean))) }, { onSuccess: () => { setRlsForm({ policy_name: "", database_name: "", schema_name: "", table_name: "", expression: "", description: "", owner: "", owner_role_type: "ROLE" }); setRlsConditions([{ ...RLS_EMPTY_CONDITION }]); setRlsPolicyNameTouched(false); setRlsCommentTouched(false); } })}
          disabled={createRLSPolicy.isPending || !rlsForm.policy_name || !rlsForm.table_name || !rlsForm.expression}
          className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 disabled:opacity-50 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2"
        >
          <CheckCircle size={18} className="text-primary-600" />
          Create RLS Policy
        </button>
      </div>
    </div>
  );
}
