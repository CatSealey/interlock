import { useState, useMemo } from "react";
import { useRLSPolicies } from "@/hooks/useRLS";
import { useSecurityGovernance } from "@/hooks/useSecurityGovernance";
import { Select } from "@/components/ui/Select";
import { Button } from "@/components/ui/Button";

function RowsTable({ rows }: { rows: Array<Record<string, unknown>> }) {
  if (rows.length === 0) {
    return <p className="text-xs text-gray-400 italic py-4 text-center">No rows</p>;
  }
  const columns = Object.keys(rows[0]);
  return (
    <div className="overflow-auto max-h-64 border rounded-lg dark:border-gray-700">
      <table className="w-full text-xs">
        <thead className="bg-gray-50 dark:bg-gray-900 sticky top-0">
          <tr>
            {columns.map((column) => <th key={column} className="px-2 py-1.5 text-left font-semibold text-gray-500">{column}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={index} className="border-t dark:border-gray-800">
              {columns.map((column) => <td key={column} className="px-2 py-1.5 text-gray-700 dark:text-gray-300">{String(row[column])}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function DryRunSandbox() {
  const [policyName, setPolicyName] = useState("");
  const { data: policies = [] } = useRLSPolicies();
  const governance = useSecurityGovernance();
  const rowPolicies = useMemo(() => policies.filter((policy) => policy.policy_type === "ROW_ACCESS"), [policies]);
  const preview = governance.previewPolicy.data;

  return (
    <div className="mt-6 border-t pt-4 dark:border-gray-700 space-y-3">
      <p className="text-sm font-semibold dark:text-white">Preview policy against real data</p>
      <div className="flex gap-2">
        <div className="flex-1">
          <Select
            value={policyName}
            onChange={(event) => setPolicyName(event.target.value)}
            options={[{ label: "Select a row access policy", value: "" }, ...rowPolicies.map((policy) => ({ label: `${policy.policy_name} · ${policy.table_name}`, value: policy.policy_name }))]}
          />
        </div>
        <Button
          type="button"
          variant="secondary"
          disabled={!policyName}
          isLoading={governance.previewPolicy.isPending}
          onClick={() => governance.previewPolicy.mutate({ policyName })}
        >
          Preview
        </Button>
      </div>
      {governance.previewPolicy.isError && (
        <p className="text-[11px] text-amber-500">Couldn't sample this table — the policy may not have database/schema tracking, or the provider doesn't support live sampling.</p>
      )}
      {preview && (
        <div className="space-y-3">
          {!preview.expression_supported && (
            <p className="text-[11px] text-amber-500">This policy's expression uses syntax the preview evaluator can't fully parse (only plain `COLUMN = 'value'` clauses joined by AND/OR are supported) — the "after" column below may not reflect the real policy accurately.</p>
          )}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <p className="text-xs font-semibold text-gray-500 mb-1">Before ({preview.diff.total_rows} sample rows)</p>
              <RowsTable rows={preview.sample_rows} />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-500 mb-1">After ({preview.diff.visible_rows} visible)</p>
              <RowsTable rows={preview.visible_rows} />
            </div>
          </div>
          <p className="text-xs text-gray-500">{preview.diff.filtered_rows} of {preview.diff.total_rows} sample rows would be filtered out ({preview.diff.filtered_percentage}%).</p>
        </div>
      )}
    </div>
  );
}
