import { useState, useEffect, useMemo } from "react";
import { useRLSPolicies } from "@/hooks/useRLS";
import { useSecurityGovernance } from "@/hooks/useSecurityGovernance";

export function DryRunSandbox() {
  const [dryRunForm, setDryRunForm] = useState({ rows: "[]", expression: "", persona: "{}" });
  const { data: policies = [] } = useRLSPolicies();
  const governance = useSecurityGovernance();
  const rowPolicies = useMemo(() => policies.filter((policy) => policy.policy_type === "ROW_ACCESS"), [policies]);

  useEffect(() => {
    const firstPolicy = rowPolicies[0];
    if (firstPolicy) {
      setDryRunForm((current) => ({ ...current, expression: current.expression || firstPolicy.expression }));
    }
  }, [rowPolicies]);

  return (
    <div className="mt-6 border-t pt-4 dark:border-gray-700 space-y-3">
      <p className="text-sm font-semibold dark:text-white">View As dry-run sandbox</p>
      <textarea value={dryRunForm.rows} onChange={(event) => setDryRunForm({ ...dryRunForm, rows: event.target.value })} placeholder='[{"REGION":"US"},{"REGION":"EU"}]' rows={3} className="w-full p-3 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
      <input value={dryRunForm.expression} onChange={(event) => setDryRunForm({ ...dryRunForm, expression: event.target.value })} placeholder="REGION = 'US'" className="w-full px-3 py-2 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
      <input value={dryRunForm.persona} onChange={(event) => setDryRunForm({ ...dryRunForm, persona: event.target.value })} placeholder='{"REGION":"US"}' className="w-full px-3 py-2 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
      <button type="button" disabled={!dryRunForm.expression || governance.dryRun.isPending} onClick={() => { try { governance.dryRun.mutate({ rows: JSON.parse(dryRunForm.rows), expression: dryRunForm.expression, persona: JSON.parse(dryRunForm.persona) }) } catch { /* invalid JSON is shown by the disabled result state */ } }} className="px-4 py-2 bg-gray-800 text-white rounded-lg disabled:opacity-50">Run as persona</button>
      {governance.dryRun.data && <div className="grid grid-cols-2 gap-3 text-xs"><div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-lg"><p className="font-semibold dark:text-white">Admin rows</p><pre className="mt-2 overflow-auto">{JSON.stringify(JSON.parse(dryRunForm.rows), null, 2)}</pre></div><div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-lg"><p className="font-semibold dark:text-white">Persona rows</p><pre className="mt-2 overflow-auto">{JSON.stringify(governance.dryRun.data.visible_rows, null, 2)}</pre></div><p className="col-span-2 text-gray-500">{governance.dryRun.data.diff.visible_rows} visible / {governance.dryRun.data.diff.total_rows} total · {governance.dryRun.data.diff.filtered_percentage}% filtered</p></div>}
    </div>
  );
}
