import { beforeEach, describe, expect, it, vi } from 'vitest'
import { apiClient } from '@/api/client'
import { TemplatesService } from '@/services/TemplatesService'

describe('TemplatesService', () => {
  const service = new TemplatesService()
  beforeEach(() => vi.restoreAllMocks())

  it('returns the blob and server filename for downloads', async () => {
    const blob = new Blob(['x'])
    const get = vi.spyOn(apiClient, 'get').mockResolvedValue({
      data: blob, headers: { 'content-disposition': 'attachment; filename="role_register.csv"' },
    })
    const file = await service.downloadRoleRegister('csv', { scope: 'ACCOUNT' })
    expect(file.filename).toBe('role_register.csv')
    expect(get).toHaveBeenCalledWith('/api/v1/templates/role-register/export', {
      params: { format: 'csv', scope: 'ACCOUNT' }, responseType: 'blob',
    })
  })

  it('decodes JSON error envelopes from blob error bodies', async () => {
    const body = new Blob([JSON.stringify({ error: { message: 'PDF export is not yet implemented.' } })])
    vi.spyOn(apiClient, 'get').mockRejectedValue({ response: { data: body } })
    await expect(service.exportTemplate('t1', 'pdf')).rejects.toThrow('PDF export is not yet implemented.')
  })
})
