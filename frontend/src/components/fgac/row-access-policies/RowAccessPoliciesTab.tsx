import { Plus, Layout } from "lucide-react";
import { StandardCard } from "@/components/ui/StandardCard";
import { CreateRowAccessPolicyForm } from "./CreateRowAccessPolicyForm";
import { EntitlementAssignmentForm } from "./EntitlementAssignmentForm";
import { ExistingRlsPolicies } from "./ExistingRlsPolicies";
import { LookupSchemasPanel } from "./LookupSchemasPanel";
import { DryRunSandbox } from "./DryRunSandbox";

export default function RowAccessPoliciesTab() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <StandardCard title="Create Row Access Policy" icon={<Plus size={20} />}>
        <CreateRowAccessPolicyForm />
        <EntitlementAssignmentForm />
      </StandardCard>

      <StandardCard title="Existing RLS Policies" icon={<Layout size={20} />}>
        <ExistingRlsPolicies />
        <LookupSchemasPanel />
        <DryRunSandbox />
      </StandardCard>
    </div>
  );
}
