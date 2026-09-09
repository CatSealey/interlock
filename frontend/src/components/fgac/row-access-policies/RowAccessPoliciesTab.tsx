import { CreateRowAccessPolicyForm } from "./CreateRowAccessPolicyForm";
import { EntitlementAssignmentForm } from "./EntitlementAssignmentForm";
import { ExistingRlsPolicies } from "./ExistingRlsPolicies";
import { LookupSchemasPanel } from "./LookupSchemasPanel";
import { DryRunSandbox } from "./DryRunSandbox";

export default function RowAccessPoliciesTab() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
        <CreateRowAccessPolicyForm />
        <EntitlementAssignmentForm />
      </div>

      <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
        <ExistingRlsPolicies />
        <LookupSchemasPanel />
        <DryRunSandbox />
      </div>
    </div>
  );
}
