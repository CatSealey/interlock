import { useState, useEffect } from "react";
import { useRLSGovernance, useRLSPolicies } from "@/hooks/useRLS";
import { useRoles } from "@/hooks/useRBAC";
import { Select } from "@/components/ui/Select";

export function EntitlementAssignmentForm() {
  const [assignmentForm, setAssignmentForm] = useState({ policy_name: "", grantee_type: "ROLE", grantee_name: "", assignment_reason: "" });
  const { data: policies = [] } = useRLSPolicies();
  const { data: roles = [] } = useRoles();
  const rlsGovernance = useRLSGovernance();

  useEffect(() => {
    const firstPolicy = policies[0];
    if (firstPolicy) {
      setAssignmentForm((current) => ({ ...current, policy_name: current.policy_name || firstPolicy.policy_name }));
    }
  }, [policies]);

  return (
    <div className="border-t pt-4 space-y-3 dark:border-gray-700">
      <p className="text-sm font-semibold dark:text-white">Assign policy entitlement</p>
      <select value={assignmentForm.policy_name} onChange={(event) => setAssignmentForm({ ...assignmentForm, policy_name: event.target.value })} className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white">{policies.map((policy) => <option key={policy.policy_name} value={policy.policy_name}>{policy.policy_name}</option>)}</select>
      <Select
        value={assignmentForm.grantee_name}
        onChange={(event) => setAssignmentForm({ ...assignmentForm, grantee_name: event.target.value })}
        options={[{ label: "Select role", value: "" }, ...roles.map((role) => ({ label: role.name, value: role.name }))]}
      />
      <button type="button" disabled={!assignmentForm.policy_name || !assignmentForm.grantee_name || rlsGovernance.createAssignment.isPending} onClick={() => rlsGovernance.createAssignment.mutate(assignmentForm)} className="w-full py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Create entitlement mapping</button>
    </div>
  );
}
