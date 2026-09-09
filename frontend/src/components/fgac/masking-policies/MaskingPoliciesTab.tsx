import { CreateMaskingPolicyForm } from "./CreateMaskingPolicyForm";
import { ClassifyColumnForm } from "./ClassifyColumnForm";
import { ConfigureMaskingRuleForm } from "./ConfigureMaskingRuleForm";
import { ExistingMaskingPolicies } from "./ExistingMaskingPolicies";

export default function MaskingPoliciesTab() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div className="space-y-6">
        <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
          <CreateMaskingPolicyForm />
        </div>

        <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
          <ClassifyColumnForm />
        </div>

        <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
          <ConfigureMaskingRuleForm />
        </div>
      </div>

      <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
        <ExistingMaskingPolicies />
      </div>
    </div>
  );
}
