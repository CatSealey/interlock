import { useDatabaseRoleNames } from "@/hooks/useDatabase";
import { useRoles } from "@/hooks/useRBAC";
import { Select } from "@/components/ui/Select";

interface OwnerRoleSelectorProps {
  databaseName: string;
  ownerRoleType: string;
  owner: string;
  onOwnerRoleTypeChange: (ownerRoleType: string) => void;
  onOwnerChange: (owner: string) => void;
}

// Owner Role Type -> Owner: pick the kind of role first (account role vs
// database role), then the specific role - the option list for Owner depends
// on that choice, so the two always travel together. Shared by RLS and CLS
// policy creation, which both record ownership the same way.
export function OwnerRoleSelector({
  databaseName, ownerRoleType, owner, onOwnerRoleTypeChange, onOwnerChange,
}: OwnerRoleSelectorProps) {
  const { data: roles = [] } = useRoles();
  const { data: databaseRoles = [] } = useDatabaseRoleNames(databaseName);
  const isDatabaseRole = ownerRoleType === "DATABASE_ROLE";

  return (
    <div className="grid grid-cols-2 gap-3">
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Owner Role Type</label>
        <Select
          value={ownerRoleType}
          onChange={(event) => { onOwnerRoleTypeChange(event.target.value); onOwnerChange(""); }}
          options={[{ label: "ROLE (account role)", value: "ROLE" }, { label: "DATABASE_ROLE", value: "DATABASE_ROLE" }]}
        />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Owner</label>
        <Select
          value={owner}
          onChange={(event) => onOwnerChange(event.target.value)}
          disabled={isDatabaseRole && !databaseName}
          options={isDatabaseRole
            ? [{ label: "Select database role", value: "" }, ...databaseRoles.map((role) => ({ label: role, value: role }))]
            : [{ label: "Select account role", value: "" }, ...roles.map((role) => ({ label: role.name, value: role.name }))]}
        />
      </div>
    </div>
  );
}
