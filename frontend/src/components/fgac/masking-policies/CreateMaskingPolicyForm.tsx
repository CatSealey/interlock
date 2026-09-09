import { useState, useEffect, useMemo } from "react";
import { CheckCircle, Lock } from "lucide-react";
import { useCLSPolicies, useCreateCLSPolicy } from "@/hooks/useCLS";
import { DatabaseScopeSelector } from "../shared/DatabaseScopeSelector";
import { OwnerRoleSelector } from "../shared/OwnerRoleSelector";
import { buildClsPolicyName, buildClsPolicyComment } from "./clsPolicyNaming";

export function CreateMaskingPolicyForm() {
  const [clsForm, setClsForm] = useState({ policy_name: "", table_name: "", description: "", owner: "", owner_role_type: "ROLE" });
  const [clsScope, setClsScope] = useState({ database_name: "", schema_name: "" });
  const [clsPolicyNameTouched, setClsPolicyNameTouched] = useState(false);
  const [clsCommentTouched, setClsCommentTouched] = useState(false);

  const { data: clsPolicies = [] } = useCLSPolicies();
  const createCLSPolicy = useCreateCLSPolicy();
  const clsNextSequence = useMemo(
    () => clsPolicies.filter((policy) => policy.table_name === clsForm.table_name).length + 1,
    [clsPolicies, clsForm.table_name],
  );

  useEffect(() => {
    if (clsPolicyNameTouched || !clsForm.table_name) return;
    const generated = buildClsPolicyName(clsForm.table_name, clsNextSequence);
    if (generated) setClsForm((current) => ({ ...current, policy_name: generated }));
  }, [clsForm.table_name, clsPolicyNameTouched, clsNextSequence]);

  useEffect(() => {
    if (clsCommentTouched || !clsForm.table_name) return;
    setClsForm((current) => ({ ...current, description: buildClsPolicyComment(clsForm.table_name) }));
  }, [clsForm.table_name, clsCommentTouched]);

  return (
    <div>
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
          <Lock size={24} className="text-primary-600" />
        </div>
        <div>
          <h3 className="text-xl font-bold dark:text-white">
            1. Create Masking Policy
          </h3>
          <p className="text-xs text-gray-500 mt-0.5">A governance grouping for one table's masked columns — creates no masking in Snowflake by itself.</p>
        </div>
      </div>
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Policy Name
          </label>
          <input
            type="text"
            value={clsForm.policy_name}
            onChange={(event) => { setClsPolicyNameTouched(true); setClsForm({ ...clsForm, policy_name: event.target.value }); }}
            placeholder="Auto-generated from the table below"
            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
          />
          {!clsPolicyNameTouched && clsForm.policy_name && (
            <p className="text-[11px] text-gray-400 mt-1">Auto-generated from the table below — edit it to take over naming yourself.</p>
          )}
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Table Name
          </label>
          <DatabaseScopeSelector
            value={{ ...clsScope, table_name: clsForm.table_name }}
            onChange={({ database_name, schema_name, table_name }) => {
              setClsScope({ database_name, schema_name });
              setClsForm({ ...clsForm, table_name });
            }}
          />
        </div>
        <OwnerRoleSelector
          databaseName={clsScope.database_name}
          ownerRoleType={clsForm.owner_role_type}
          owner={clsForm.owner}
          onOwnerRoleTypeChange={(owner_role_type) => setClsForm({ ...clsForm, owner_role_type })}
          onOwnerChange={(owner) => setClsForm({ ...clsForm, owner })}
        />
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Comment
          </label>
          <textarea
            rows={2}
            value={clsForm.description}
            onChange={(event) => { setClsCommentTouched(true); setClsForm({ ...clsForm, description: event.target.value }); }}
            placeholder="Auto-generated from the table above"
            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all text-sm dark:text-white"
          ></textarea>
        </div>
        <button
          type="button"
          onClick={() => createCLSPolicy.mutate({ ...clsForm, database_name: clsScope.database_name, schema_name: clsScope.schema_name }, { onSuccess: () => { setClsForm({ policy_name: "", table_name: "", description: "", owner: "", owner_role_type: "ROLE" }); setClsPolicyNameTouched(false); setClsCommentTouched(false); } })}
          disabled={createCLSPolicy.isPending || !clsForm.policy_name || !clsForm.table_name}
          className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 disabled:opacity-50 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2"
        >
          <CheckCircle size={18} />
          Create Masking Policy
        </button>
      </div>
    </div>
  );
}
