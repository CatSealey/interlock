import DatabaseRolesCatalog from './DatabaseRolesCatalog'

export default function RoleCatalogTab() {
  return (
    <div className="space-y-6">
      <h3 className="text-lg font-semibold uppercase tracking-tight text-slate-900 dark:text-white">Role Catalog</h3>

      <DatabaseRolesCatalog database="All Databases" />
    </div>
  )
}
