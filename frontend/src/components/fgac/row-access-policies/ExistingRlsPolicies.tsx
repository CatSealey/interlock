import { Layout, Table } from "lucide-react";
import { useRLSPolicies } from "@/hooks/useRLS";

export function ExistingRlsPolicies() {
  const { data: policies = [] } = useRLSPolicies();
  const rowPolicies = policies.filter((policy) => policy.policy_type === "ROW_ACCESS");

  return (
    <div>
      <div className="flex items-center gap-2 mb-6">
        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
          <Layout size={20} className="text-primary-600" />
        </div>
        <h3 className="text-lg font-semibold dark:text-white">
          Existing RLS Policies
        </h3>
      </div>
      {rowPolicies.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-16 text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
          <Table size={48} className="mb-3 opacity-20" />
          <p className="font-medium">No RLS policies created yet</p>
          <p className="text-xs mt-1">
            Configure a new policy on the left to get started.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {rowPolicies.map((policy, idx) => (
            <div
              key={idx}
              className="p-5 border border-gray-100 dark:border-gray-700 rounded-xl bg-gray-50/50 dark:bg-gray-900/50 hover:bg-white dark:hover:bg-gray-900 transition-all shadow-sm hover:shadow-md"
            >
              <div className="flex justify-between items-start mb-3">
                <span className="font-bold text-gray-900 dark:text-white">
                  {policy.policy_name}
                </span>
                <span className="px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-400 rounded-full">
                  Active
                </span>
              </div>
              <p className="text-sm text-gray-500 dark:text-gray-400 mb-3 flex items-center gap-1.5">
                <Table size={14} className="text-gray-400" />
                Table:{" "}
                <code className="bg-white dark:bg-gray-800 px-1.5 py-0.5 border border-gray-200 dark:border-gray-700 rounded text-primary-600 dark:text-primary-400">
                  {policy.table_name}
                </code>
              </p>
              <div className="bg-gray-950 p-3 rounded-lg text-xs font-mono text-gray-300 overflow-auto max-h-32 border border-gray-800 leading-relaxed">
                {policy.expression}
              </div>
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
