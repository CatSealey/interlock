import { Lock, Tag, ShieldCheck, Layout } from "lucide-react";
import { StandardCard } from "@/components/ui/StandardCard";
import { CreateMaskingPolicyForm } from "./CreateMaskingPolicyForm";
import { ClassifyColumnForm } from "./ClassifyColumnForm";
import { ConfigureMaskingRuleForm } from "./ConfigureMaskingRuleForm";
import { ExistingMaskingPolicies } from "./ExistingMaskingPolicies";

export default function MaskingPoliciesTab() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="space-y-6">
        <StandardCard title="1. Create Masking Policy" icon={<Lock size={20} />}>
          <CreateMaskingPolicyForm />
        </StandardCard>

        <StandardCard title="2. Classify a Target Column" subtitle="Records sensitivity metadata against an existing policy — still creates nothing in Snowflake by itself." icon={<Tag size={20} />}>
          <ClassifyColumnForm />
        </StandardCard>

        <StandardCard title="3. Configure Masking Rule" subtitle="The step that actually deploys — creates and attaches a real masking policy in Snowflake." icon={<ShieldCheck size={20} />}>
          <ConfigureMaskingRuleForm />
        </StandardCard>
      </div>

      <StandardCard title="Existing Masking Policies" icon={<Layout size={20} />}>
        <ExistingMaskingPolicies />
      </StandardCard>
    </div>
  );
}
