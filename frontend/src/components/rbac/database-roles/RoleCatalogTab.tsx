import DatabaseRolesCatalog from './DatabaseRolesCatalog'

export default function RoleCatalogTab() {
  return (
    <div className="space-y-6">
      <DatabaseRolesCatalog database="All Databases" />
    </div>
  )
}
