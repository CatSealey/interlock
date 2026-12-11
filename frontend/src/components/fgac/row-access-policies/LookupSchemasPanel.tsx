import { useRLSGovernance } from "@/hooks/useRLS";

export function LookupSchemasPanel() {
  const rlsGovernance = useRLSGovernance();

  return (
    <div className="mt-6 border-t pt-4 dark:border-gray-700">
      <p className="text-sm font-semibold dark:text-white">Lookup and entitlement schemas</p>
      {Object.entries(rlsGovernance.schemas.data ?? {}).map(([name, schema]) => (
        <p key={name} className="text-xs text-gray-500 mt-2">{name}: {schema.table} ({schema.columns.join(", ")})</p>
      ))}
    </div>
  );
}
