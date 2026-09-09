import { useState, useEffect } from "react";
import { Tag } from "lucide-react";
import { useCLSMutations, useCLSPolicies } from "@/hooks/useCLS";
import { useColumns } from "@/hooks/useDatabase";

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
    <div>
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
          <Tag size={24} className="text-primary-600" />
        </div>
        <div>
          <h3 className="text-xl font-bold dark:text-white">
            2. Classify a Target Column
          </h3>
          <p className="text-xs text-gray-500 mt-0.5">Records sensitivity metadata against an existing policy — still creates nothing in Snowflake by itself.</p>
        </div>
      </div>
      <div className="space-y-3">
        <select value={clsColumnForm.policyId} onChange={(event) => setClsColumnForm({ ...clsColumnForm, policyId: event.target.value, column_name: "" })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white">{clsPolicies.map((policy) => <option key={policy.policy_id} value={policy.policy_id}>{policy.policy_name} · {policy.table_name}</option>)}</select>
        <div className="grid grid-cols-2 gap-2">
          <select
            value={clsColumnForm.column_name}
            onChange={(event) => setClsColumnForm({ ...clsColumnForm, column_name: event.target.value })}
            disabled={!selectedClsPolicy}
            className="px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"
          >
            <option value="">Select column</option>
            {clsClassifiableColumns
              .filter((column) => !selectedClsPolicy?.columns.some((existing) => existing.column_name === column))
              .map((column) => <option key={column} value={column}>{column}</option>)}
          </select>
          <input value={clsColumnForm.data_type} onChange={(event) => setClsColumnForm({ ...clsColumnForm, data_type: event.target.value })} placeholder="Data type (optional)" className="px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" />
        </div>
        {selectedClsPolicy && !selectedClsPolicy.database_name && (
          <p className="text-[11px] text-amber-500">This policy was created before database/schema tracking was added, so its columns can't be looked up automatically.</p>
        )}
        <select value={clsColumnForm.sensitivity_level} onChange={(event) => setClsColumnForm({ ...clsColumnForm, sensitivity_level: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option>PUBLIC</option><option>INTERNAL</option><option>CONFIDENTIAL</option><option>RESTRICTED</option></select>
        <button type="button" disabled={!clsColumnForm.policyId || !clsColumnForm.column_name || clsMutations.addColumn.isPending} onClick={() => clsMutations.addColumn.mutate({ policyId: clsColumnForm.policyId, request: { ...clsColumnForm, table_name: clsPolicies.find((policy) => policy.policy_id === clsColumnForm.policyId)?.table_name ?? "" } })} className="w-full py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Add column classification</button>
      </div>
    </div>
  );
}
