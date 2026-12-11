import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { useSaveStandardizedRole } from '@/hooks/useDatabase'
import type { StandardizedRole } from '@/types/database'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'

interface StandardRoleFormProps {
  onCancel: () => void
  onSuccess: () => void
  /** When provided, the form edits this role in place instead of creating a new one. */
  initialRole?: StandardizedRole
}

const LAYER_PREFIXES: Record<string, string> = {
  DATABASE: 'DB',
  SCHEMA: 'SCH',
}

export function StandardRoleForm({ onCancel, onSuccess, initialRole }: StandardRoleFormProps) {
  const saveRole = useSaveStandardizedRole()
  const isEditing = Boolean(initialRole)
  const { register, handleSubmit, reset, watch, setValue } =
    useForm<Omit<StandardizedRole, 'created_at' | 'updated_at'>>({
      defaultValues: initialRole,
    })

  const layer = watch('layer')
  const roleLevel = watch('role_level')

  useEffect(() => {
    if (isEditing) return
    const prefix = LAYER_PREFIXES[layer]
    if (prefix && roleLevel) {
      setValue('role_id', `${prefix}_${roleLevel}`)
    }
  }, [layer, roleLevel, setValue, isEditing])

  const handleAddRole = async (data: Omit<StandardizedRole, 'created_at' | 'updated_at'>) => {
    try {
      await saveRole.mutateAsync(data)
      reset()
      onSuccess()
    } catch (error) {
      console.error('Failed to save role:', error)
    }
  }

  return (
    <Card className="bg-slate-50 dark:bg-slate-900/50">
      <h4 className="font-semibold mb-4">{isEditing ? `Edit ${initialRole?.role_id}` : 'New Standard Role'}</h4>
      <form onSubmit={handleSubmit(handleAddRole)} className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">Layer *</label>
            <select
              disabled={isEditing}
              {...register('layer', { required: true })}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-100 dark:disabled:bg-slate-700"
            >
              <option value="">Select layer...</option>
              <option value="DATABASE">DATABASE</option>
              <option value="SCHEMA">SCHEMA</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">Role ID *</label>
            <input
              type="text"
              readOnly
              {...register('role_id', { required: true })}
              placeholder="Set Layer and Level Name first"
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-slate-100 dark:bg-slate-700 cursor-not-allowed"
            />
          </div>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">Level Name *</label>
            <select
              disabled={isEditing}
              {...register('role_level', { required: true })}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-100 dark:disabled:bg-slate-700"
            >
              <option value="">Select level...</option>
              {['OWNER', 'WRITER', 'READER', 'METADATA'].map((level) => <option key={level} value={level}>{level}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">Description</label>
            <input
              type="text"
              {...register('description')}
              placeholder="Role description"
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg"
            />
          </div>
        </div>
        <div className="flex space-x-3">
          <Button type="submit" isLoading={saveRole.isPending} className="flex-1">
            {isEditing ? 'Save Changes' : 'Save Role'}
          </Button>
          <Button
            type="button"
            variant="outline"
            onClick={onCancel}
            className="flex-1"
          >
            Cancel
          </Button>
        </div>
      </form>
    </Card>
  )
}

