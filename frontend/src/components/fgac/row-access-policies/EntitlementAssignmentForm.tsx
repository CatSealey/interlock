import { useState, useEffect } from "react";
import { useRLSGovernance, useRLSPolicies } from "@/hooks/useRLS";
import { useRoles } from "@/hooks/useRBAC";
import { Select } from "@/components/ui/Select";
import { Button } from "@/components/ui/Button";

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
      <Select
        value={assignmentForm.policy_name}
        onChange={(event) => setAssignmentForm({ ...assignmentForm, policy_name: event.target.value })}
        options={policies.map((policy) => ({ label: policy.policy_name, value: policy.policy_name }))}
      />
      <Select
        value={assignmentForm.grantee_name}
        onChange={(event) => setAssignmentForm({ ...assignmentForm, grantee_name: event.target.value })}
        options={[{ label: "Select role", value: "" }, ...roles.map((role) => ({ label: role.name, value: role.name }))]}
      />
      <Button
        type="button"
        variant="secondary"
        className="w-full"
        disabled={!assignmentForm.policy_name || !assignmentForm.grantee_name}
        isLoading={rlsGovernance.createAssignment.isPending}
        onClick={() => rlsGovernance.createAssignment.mutate(assignmentForm)}
      >
        Create entitlement mapping
      </Button>
    </div>
  );
}
