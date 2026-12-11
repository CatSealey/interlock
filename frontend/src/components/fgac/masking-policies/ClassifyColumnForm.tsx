import { useState, useEffect } from "react";
import { useCLSMutations, useCLSPolicies } from "@/hooks/useCLS";
import { useColumns } from "@/hooks/useDatabase";
import { Select } from "@/components/ui/Select";
import { Button } from "@/components/ui/Button";

export function ClassifyColumnForm() {
  const [clsColumnForm, setClsColumnForm] = useState({ policyId: "", column_name: "", data_type: "VARCHAR", sensitivity_level: "CONFIDENTIAL", contains_pii: true });
  const { data: clsPolicies = [] } = useCLSPolicies();
  const clsMutations = useCLSMutations();
  const selectedClsPolicy = clsPolicies.find((policy) => policy.policy_id === clsColumnForm.policyId);
  // The column picker below must list the target table's real columns, not
  // the policy's already-classified ones - a fresh policy has none yet, which
  // otherwise leaves the dropdown permanently empty with nothing to pick.
  const { data: clsClassifiableColumns = [] } = useColumns(
    selectedClsPolicy?.database_name, selectedClsPolicy?.schema_name, selectedClsPolicy?.table_name,
  );

  useEffect(() => {
    const firstPolicy = clsPolicies[0];
    if (firstPolicy) {
      setClsColumnForm((current) => ({ ...current, policyId: current.policyId || firstPolicy.policy_id }));
    }
  }, [clsPolicies]);

  return (
    <div className="space-y-3">
      <Select
        value={clsColumnForm.policyId}
        onChange={(event) => setClsColumnForm({ ...clsColumnForm, policyId: event.target.value, column_name: "" })}
        options={clsPolicies.map((policy) => ({ label: `${policy.policy_name} · ${policy.table_name}`, value: policy.policy_id }))}
      />
      <div className="grid grid-cols-2 gap-2">
        <Select
          value={clsColumnForm.column_name}
          onChange={(event) => setClsColumnForm({ ...clsColumnForm, column_name: event.target.value })}
          disabled={!selectedClsPolicy}
          options={[
            { label: "Select column", value: "" },
            ...clsClassifiableColumns
              .filter((column) => !selectedClsPolicy?.columns.some((existing) => existing.column_name === column))
              .map((column) => ({ label: column, value: column })),
          ]}
        />
        <input value={clsColumnForm.data_type} onChange={(event) => setClsColumnForm({ ...clsColumnForm, data_type: event.target.value })} placeholder="Data type (optional)" className="px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" />
      </div>
      {selectedClsPolicy && !selectedClsPolicy.database_name && (
        <p className="text-[11px] text-amber-500">This policy was created before database/schema tracking was added, so its columns can't be looked up automatically.</p>
      )}
      <Select
        value={clsColumnForm.sensitivity_level}
        onChange={(event) => setClsColumnForm({ ...clsColumnForm, sensitivity_level: event.target.value })}
        options={[
          { label: "PUBLIC", value: "PUBLIC" },
          { label: "INTERNAL", value: "INTERNAL" },
          { label: "CONFIDENTIAL", value: "CONFIDENTIAL" },
          { label: "RESTRICTED", value: "RESTRICTED" },
        ]}
      />
      <Button
        type="button"
        variant="secondary"
        className="w-full"
        disabled={!clsColumnForm.policyId || !clsColumnForm.column_name}
        isLoading={clsMutations.addColumn.isPending}
        onClick={() => clsMutations.addColumn.mutate({ policyId: clsColumnForm.policyId, request: { ...clsColumnForm, table_name: clsPolicies.find((policy) => policy.policy_id === clsColumnForm.policyId)?.table_name ?? "" } })}
      >
        Add column classification
      </Button>
    </div>
  );
}
