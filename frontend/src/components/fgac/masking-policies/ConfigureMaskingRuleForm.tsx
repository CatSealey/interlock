import { useState, useEffect, useMemo } from "react";
import { ShieldCheck } from "lucide-react";
import { useCLSMutations, useCLSPolicies } from "@/hooks/useCLS";
import { useRLSPolicies } from "@/hooks/useRLS";

export function ConfigureMaskingRuleForm() {
  const [clsRuleForm, setClsRuleForm] = useState({ policyId: "", column_id: "", strategy: "HASH", parameters: "{}" });
  const { data: clsPolicies = [] } = useCLSPolicies();
  const clsMutations = useCLSMutations();
  const { data: policies = [] } = useRLSPolicies();

  const rowPolicies = useMemo(() => policies.filter((policy) => policy.policy_type === "ROW_ACCESS"), [policies]);
  const selectedRulePolicy = clsPolicies.find((policy) => policy.policy_id === clsRuleForm.policyId);
  // A column already used as a row access policy's argument can never also
  // carry a masking policy - Snowflake keeps the two exclusive per column -
  // so flag those columns here rather than let the attach fail after create.
  const rlsProtectedColumns = useMemo(() => {
    const byTable = new Map<string, Set<string>>();
    for (const policy of rowPolicies) {
      const columns = byTable.get(policy.table_name) ?? new Set<string>();
      for (const column of policy.columns_affected ?? []) columns.add(column.toUpperCase());
      byTable.set(policy.table_name, columns);
    }
    return byTable;
  }, [rowPolicies]);
  const selectedRuleColumnHasRls = !!(
    selectedRulePolicy && rlsProtectedColumns.get(selectedRulePolicy.table_name)?.has(clsRuleForm.column_id.toUpperCase())
  );

  useEffect(() => {
    const firstPolicy = clsPolicies[0];
    if (firstPolicy) {
      setClsRuleForm((current) => ({ ...current, policyId: current.policyId || firstPolicy.policy_id }));
    }
  }, [clsPolicies]);

  return (
    <div>
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
          <ShieldCheck size={24} className="text-primary-600" />
        </div>
        <div>
          <h3 className="text-xl font-bold dark:text-white">
            3. Configure Masking Rule
          </h3>
          <p className="text-xs text-gray-500 mt-0.5">The step that actually deploys — creates and attaches a real masking policy in Snowflake.</p>
        </div>
      </div>
      <div className="space-y-3">
        <select value={clsRuleForm.policyId} onChange={(event) => setClsRuleForm({ ...clsRuleForm, policyId: event.target.value, column_id: "" })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white">{clsPolicies.map((policy) => <option key={policy.policy_id} value={policy.policy_id}>{policy.policy_name} · {policy.table_name}</option>)}</select>
        <select value={clsRuleForm.column_id} onChange={(event) => setClsRuleForm({ ...clsRuleForm, column_id: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white">
          <option value="">Select column</option>
          {(selectedRulePolicy?.columns ?? []).map((column) => {
            const hasRls = rlsProtectedColumns.get(selectedRulePolicy?.table_name ?? "")?.has(column.column_name.toUpperCase());
            return <option key={column.column_name} value={column.column_name} disabled={hasRls}>{column.column_name}{hasRls ? " (has RLS — can't be masked)" : ""}</option>;
          })}
        </select>
        {selectedRuleColumnHasRls && (
          <p className="text-[11px] text-amber-500">'{clsRuleForm.column_id}' already has a row access policy attached — Snowflake won't let it also carry a masking policy. Choose a different column, or remove the row access policy first.</p>
        )}
        <select value={clsRuleForm.strategy} onChange={(event) => setClsRuleForm({ ...clsRuleForm, strategy: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option>REDACT</option><option>PARTIAL_MASK</option><option>HASH</option><option>ENCRYPT</option></select>
        <button type="button" disabled={!clsRuleForm.policyId || !clsRuleForm.column_id || selectedRuleColumnHasRls || clsMutations.createMaskingRule.isPending} onClick={() => clsMutations.createMaskingRule.mutate({ policyId: clsRuleForm.policyId, request: { column_id: clsRuleForm.column_id, strategy: clsRuleForm.strategy, parameters: {} } })} className="w-full py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Apply masking rule</button>
      </div>
    </div>
  );
}
