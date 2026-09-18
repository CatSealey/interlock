import { useManagedDatabases, useSchemas, useTables } from "@/hooks/useDatabase";
import { Select } from "@/components/ui/Select";

export interface DatabaseScopeValue {
  database_name: string;
  schema_name: string;
  table_name: string;
}

interface DatabaseScopeSelectorProps {
  value: DatabaseScopeValue;
  onChange: (value: DatabaseScopeValue) => void;
  className?: string;
}

// Cascading database -> schema -> table picker, shared by every form that
// targets a specific table (RLS and CLS policy creation). Selecting a
// database or schema resets whatever was chosen below it, since the old
// selection is almost certainly no longer valid.
export function DatabaseScopeSelector({ value, onChange, className }: DatabaseScopeSelectorProps) {
  const { data: databases = [] } = useManagedDatabases();
  const { data: schemas = [] } = useSchemas(value.database_name);
  const { data: tables = [] } = useTables(value.database_name, value.schema_name);

  return (
    <div className={className ?? "grid grid-cols-3 gap-3"}>
      <Select
        value={value.database_name}
        onChange={(event) => onChange({ database_name: event.target.value, schema_name: "", table_name: "" })}
        options={[{ label: "Select database", value: "" }, ...databases.map((db) => ({ label: db.database_name, value: db.database_name }))]}
      />
      <Select
        value={value.schema_name}
        onChange={(event) => onChange({ ...value, schema_name: event.target.value, table_name: "" })}
        disabled={!value.database_name}
        options={[{ label: "Select schema", value: "" }, ...schemas.map((schema) => ({ label: schema, value: schema }))]}
      />
      <Select
        value={value.table_name}
        onChange={(event) => onChange({ ...value, table_name: event.target.value })}
        disabled={!value.schema_name}
        options={[{ label: "Select table", value: "" }, ...tables.map((table) => ({ label: table, value: table }))]}
      />
    </div>
  );
}
