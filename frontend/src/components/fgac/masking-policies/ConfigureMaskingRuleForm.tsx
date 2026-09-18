import { useState, useEffect, useMemo } from "react";
import { useCLSMutations, useCLSPolicies } from "@/hooks/useCLS";
import { useRLSPolicies } from "@/hooks/useRLS";
import { Select } from "@/components/ui/Select";
import { Button } from "@/components/ui/Button";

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
    <div className="space-y-3">
      <Select
        value={clsRuleForm.policyId}
        onChange={(event) => setClsRuleForm({ ...clsRuleForm, policyId: event.target.value, column_id: "" })}
        options={clsPolicies.map((policy) => ({ label: `${policy.policy_name} · ${policy.table_name}`, value: policy.policy_id }))}
      />
      <Select
        value={clsRuleForm.column_id}
        onChange={(event) => setClsRuleForm({ ...clsRuleForm, column_id: event.target.value })}
        options={[
          { label: "Select column", value: "" },
          ...(selectedRulePolicy?.columns ?? []).map((column) => {
            const hasRls = rlsProtectedColumns.get(selectedRulePolicy?.table_name ?? "")?.has(column.column_name.toUpperCase());
            return { label: `${column.column_name}${hasRls ? " (has RLS — can't be masked)" : ""}`, value: column.column_name, disabled: hasRls };
          }),
        ]}
      />
      {selectedRuleColumnHasRls && (
        <p className="text-[11px] text-amber-500">'{clsRuleForm.column_id}' already has a row access policy attached — Snowflake won't let it also carry a masking policy. Choose a different column, or remove the row access policy first.</p>
      )}
      <Select
        value={clsRuleForm.strategy}
        onChange={(event) => setClsRuleForm({ ...clsRuleForm, strategy: event.target.value })}
        options={["REDACT", "PARTIAL_MASK", "HASH", "ENCRYPT"].map((strategy) => ({ label: strategy, value: strategy }))}
      />
      <Button
        type="button"
        variant="secondary"
        className="w-full"
        disabled={!clsRuleForm.policyId || !clsRuleForm.column_id || selectedRuleColumnHasRls}
        isLoading={clsMutations.createMaskingRule.isPending}
        onClick={() => clsMutations.createMaskingRule.mutate({ policyId: clsRuleForm.policyId, request: { column_id: clsRuleForm.column_id, strategy: clsRuleForm.strategy, parameters: {} } })}
      >
        Apply masking rule
      </Button>
    </div>
  );
}
