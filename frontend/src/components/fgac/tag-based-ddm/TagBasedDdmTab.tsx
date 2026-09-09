import { useState, useEffect, useMemo } from "react";
import { CheckCircle, Layout, Tag } from "lucide-react";
import { useRLSPolicies } from "@/hooks/useRLS";
import { useCLSPolicies } from "@/hooks/useCLS";
import { useSecurityGovernance } from "@/hooks/useSecurityGovernance";
import { useManagedDatabases, useSchemas, useTables, useColumns } from "@/hooks/useDatabase";
import { Select } from "@/components/ui/Select";

export default function TagBasedDdmTab() {
  const [tagScope, setTagScope] = useState({ database_name: "", schema_name: "", table_name: "", column_name: "" });
  const [tagForm, setTagForm] = useState({ tag_key: "GOV.PII_TYPE", tag_value: "EMAIL", policy_id: "", asset_name: "" });
  const [removalAsset, setRemovalAsset] = useState("");
  const [removalConfirmed, setRemovalConfirmed] = useState(false);
  const [removalSecondConfirmed, setRemovalSecondConfirmed] = useState(false);
  const [conflictOverride, setConflictOverride] = useState("");

  const { data: policies = [] } = useRLSPolicies();
  const { data: clsPolicies = [] } = useCLSPolicies();
  const governance = useSecurityGovernance();
  const { data: databases = [] } = useManagedDatabases();
  const { data: tagSchemas = [] } = useSchemas(tagScope.database_name);
  const { data: tagTables = [] } = useTables(tagScope.database_name, tagScope.schema_name);
  const { data: tagColumns = [] } = useColumns(tagScope.database_name, tagScope.schema_name, tagScope.table_name);

  const taxonomy = governance.taxonomy.data ?? {};
  const bindings = governance.bindings.data ?? [];
  const policyOptions = useMemo(() => [
    ...policies.map((policy) => ({ id: policy.policy_name, label: `RLS · ${policy.policy_name}` })),
    ...clsPolicies.map((policy) => ({ id: policy.policy_id, label: `CLS · ${policy.policy_name}` })),
  ], [policies, clsPolicies]);

  useEffect(() => {
    const firstPolicy = policyOptions[0];
    if (firstPolicy) {
      setTagForm((current) => ({ ...current, policy_id: current.policy_id || firstPolicy.id }));
    }
  }, [policyOptions]);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
            <Tag size={24} className="text-primary-600" />
          </div>
          <h3 className="text-xl font-bold dark:text-white">
            Create Tag-Based Rule
          </h3>
        </div>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Asset Name</label>
            <div className="grid grid-cols-2 gap-3 mb-3">
              <Select
                value={tagScope.database_name}
                onChange={(event) => { const database_name = event.target.value; setTagScope({ database_name, schema_name: "", table_name: "", column_name: "" }); setTagForm({ ...tagForm, asset_name: "" }); }}
                options={[{ label: "Select database", value: "" }, ...databases.map((db) => ({ label: db.database_name, value: db.database_name }))]}
              />
              <Select
                value={tagScope.schema_name}
                onChange={(event) => { const schema_name = event.target.value; setTagScope({ ...tagScope, schema_name, table_name: "", column_name: "" }); setTagForm({ ...tagForm, asset_name: "" }); }}
                disabled={!tagScope.database_name}
                options={[{ label: "Select schema", value: "" }, ...tagSchemas.map((schema) => ({ label: schema, value: schema }))]}
              />
              <Select
                value={tagScope.table_name}
                onChange={(event) => { const table_name = event.target.value; setTagScope({ ...tagScope, table_name, column_name: "" }); setTagForm({ ...tagForm, asset_name: table_name }); }}
                disabled={!tagScope.schema_name}
                options={[{ label: "Select table", value: "" }, ...tagTables.map((table) => ({ label: table, value: table }))]}
              />
              <Select
                value={tagScope.column_name}
                onChange={(event) => { const column_name = event.target.value; setTagScope({ ...tagScope, column_name }); setTagForm({ ...tagForm, asset_name: column_name ? `${tagScope.table_name}.${column_name}` : tagScope.table_name }); }}
                disabled={!tagScope.table_name}
                options={[{ label: "Whole table", value: "" }, ...tagColumns.map((column) => ({ label: column, value: column }))]}
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Tag Key
            </label>
            <select
              value={tagForm.tag_key}
              onChange={(event) => setTagForm({ ...tagForm, tag_key: event.target.value, tag_value: taxonomy[event.target.value]?.[0] ?? "" })}
              className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
            >
              {Object.keys(taxonomy).map((key) => <option key={key}>{key}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Tag Value
            </label>
            <select value={tagForm.tag_value} onChange={(event) => setTagForm({ ...tagForm, tag_value: event.target.value })} className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg dark:text-white">
              {(taxonomy[tagForm.tag_key] ?? []).map((value) => <option key={value}>{value}</option>)}
            </select>
          </div>
          <select value={tagForm.policy_id} onChange={(event) => setTagForm({ ...tagForm, policy_id: event.target.value })} className="w-full px-3 py-2 bg-gray-50 dark:bg-gray-900 border rounded-lg dark:text-white">{policyOptions.map((policy) => <option key={policy.id} value={policy.id}>{policy.label}</option>)}</select>
          <button
            type="button"
            onClick={() => governance.bindTag.mutate(tagForm, { onSuccess: () => setTagForm({ ...tagForm, policy_id: "", asset_name: "" }) })}
            disabled={governance.bindTag.isPending || !tagForm.policy_id || !tagForm.asset_name}
            className="w-full py-2.5 bg-primary-600 hover:bg-primary-700 disabled:opacity-50 text-white font-semibold rounded-lg shadow-md shadow-primary-500/20 transition-all flex items-center justify-center gap-2"
          >
            <CheckCircle size={18} />
            Create Tag Rule
          </button>
        </div>
      </div>

      <div className="bg-white dark:bg-gray-800 p-8 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
            <Layout size={24} className="text-primary-600" />
          </div>
          <h3 className="text-xl font-bold dark:text-white">
            Existing Tag Rules
          </h3>
        </div>
        {bindings.length === 0 ? <div className="py-20 text-center text-gray-400"><Tag size={48} className="mx-auto mb-3 opacity-20" /><p>No tag bindings defined</p></div> : <div className="space-y-3">{bindings.map((binding) => <div key={binding.binding_id} className="p-4 border border-gray-100 dark:border-gray-700 rounded-lg"><p className="font-semibold dark:text-white">{binding.tag_key}={binding.tag_value}</p><p className="text-sm text-gray-500">{binding.asset_name} · {binding.policy_id}</p></div>)}</div>}
        <div className="mt-4 border-t pt-4 dark:border-gray-700 space-y-2"><p className="text-sm font-semibold text-red-600">Remove tag binding</p><input value={removalAsset} onChange={(event) => setRemovalAsset(event.target.value)} placeholder="Asset name" className="w-full px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" /><label className="flex gap-2 text-xs text-gray-500"><input type="checkbox" checked={removalConfirmed} onChange={(event) => setRemovalConfirmed(event.target.checked)} /> I confirm the tag removal</label><label className="flex gap-2 text-xs text-gray-500"><input type="checkbox" checked={removalSecondConfirmed} onChange={(event) => setRemovalSecondConfirmed(event.target.checked)} /> I understand this is a high-severity audited action</label><button type="button" disabled={!removalAsset || !removalConfirmed || !removalSecondConfirmed || governance.removeLineageTag.isPending} onClick={() => governance.removeLineageTag.mutate({ asset_name: removalAsset, confirmed: removalConfirmed, second_confirmation: removalSecondConfirmed })} className="px-3 py-2 bg-red-700 text-white rounded-lg disabled:opacity-50">Remove binding</button></div>
        {bindings.length > 1 && <div className="mt-4 border-t pt-4 dark:border-gray-700"><p className="text-sm font-semibold dark:text-white">Conflict resolution</p><div className="flex gap-2 mt-2"><select value={conflictOverride} onChange={(event) => setConflictOverride(event.target.value)} className="flex-1 px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white"><option value="">Automatic priority</option>{Array.from(new Set(bindings.map((binding) => binding.tag_value))).map((value) => <option key={value}>{value}</option>)}</select><button type="button" onClick={() => governance.resolveConflict.mutate({ tag_values: bindings.map((binding) => binding.tag_value), override: conflictOverride || undefined })} className="px-3 py-2 bg-gray-800 text-white rounded-lg">Resolve</button></div>{governance.resolveConflict.data && <p className="text-xs text-primary-600 mt-2">Selected: {governance.resolveConflict.data.selected} · {governance.resolveConflict.data.ranked.map(([tag, priority]) => `${tag} (${priority})`).join(", ")}</p>}</div>}
      </div>
    </div>
  );
}
