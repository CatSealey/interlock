import { Layout, Lock } from "lucide-react";
import { useCLSPolicies } from "@/hooks/useCLS";

export function ExistingMaskingPolicies() {
  const { data: clsPolicies = [] } = useCLSPolicies();

  return (
    <div>
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
          <Layout size={24} className="text-primary-600" />
        </div>
        <h3 className="text-xl font-bold dark:text-white">
          Existing Masking Policies
        </h3>
      </div>
      {clsPolicies.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
          <Lock size={48} className="mb-3 opacity-20" />
          <p className="font-medium">No masking policies found</p>
        </div>
      ) : (
        <div className="space-y-3">
          {clsPolicies.map((policy) => (
            <div key={policy.policy_id} className="p-4 border border-gray-100 dark:border-gray-700 rounded-lg">
              <p className="font-semibold dark:text-white">{policy.policy_name}</p>
              <p className="text-sm text-gray-500">{policy.table_name} · {policy.workflow_state}</p>
              {policy.columns.map((column) => <p key={column.column_name} className="text-xs mt-2 text-gray-500">{column.column_name} · {column.data_type} · {column.sensitivity_level} {column.contains_pii ? "· PII" : ""}</p>)}
              {policy.masking_rules.map((rule) => <p key={rule.rule_id} className="text-xs text-primary-600">Mask: {rule.column_id} · {rule.strategy}</p>)}
              {policy.description && (
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">{policy.description}</p>
              )}
              {policy.owner && (
                <p className="text-[11px] text-gray-400 mt-1">Owner: {policy.owner}{policy.owner_role_type ? ` (${policy.owner_role_type})` : ""}</p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
