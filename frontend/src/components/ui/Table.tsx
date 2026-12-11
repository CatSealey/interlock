import { ReactNode } from 'react'

interface Column<T> {
  header: string
  accessorKey: keyof T | string
  render?: (value: any, item: T) => ReactNode
  className?: string
}

interface TableProps<T> {
  data: T[]
  columns: Column<T>[]
  keyExtractor: (item: T) => string | number
  emptyMessage?: string
}

export function Table<T>({
  data,
  columns,
  keyExtractor,
  emptyMessage = 'No data available',
}: TableProps<T>) {
  if (!data || data.length === 0) {
    return (
      <div className="p-8 text-center bg-slate-50 dark:bg-slate-900 border-t border-slate-100 dark:border-slate-800">
        <p className="text-sm text-slate-500 uppercase font-black tracking-widest">{emptyMessage}</p>
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse">
        <thead className="bg-slate-50 dark:bg-slate-900 border-b border-slate-50 dark:border-slate-800">
          <tr>
            {columns.map((col, idx) => (
              <th
                key={idx}
                className={`px-4 py-3 text-left text-[10px] font-black text-slate-500 uppercase tracking-widest ${col.className || ''}`}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-50 dark:divide-slate-800">
          {data.map((item) => (
            <tr
              key={keyExtractor(item)}
              className="hover:bg-slate-50/50 dark:hover:bg-slate-900/50 transition-colors group"
            >
              {columns.map((col, idx) => {
                const value = col.accessorKey in (item as any)
                  ? (item as any)[col.accessorKey]
                  : undefined

                return (
                  <td
                    key={idx}
                    className={`px-4 py-4 text-sm text-slate-700 dark:text-slate-300 ${col.className || ''}`}
                  >
                    {col.render ? col.render(value, item) : (value as ReactNode)}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
