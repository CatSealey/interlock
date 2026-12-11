import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { ImportNormalizeTab } from '@/components/migration/ImportNormalizeTab'

const uploadMutate = vi.fn()
vi.mock('@/hooks/useMigration', () => ({
  useImportUpload: () => ({ mutate: uploadMutate, isPending: false, error: null }),
  useImportLive: () => ({ mutate: vi.fn(), isPending: false, error: null }),
}))

describe('ImportNormalizeTab', () => {
  it('rejects unsupported file types client-side', () => {
    render(<ImportNormalizeTab mappings={[]} onMappingsChange={vi.fn()} />)
    const input = screen.getByLabelText('Legacy roles file')
    fireEvent.change(input, { target: { files: [new File(['x'], 'roles.exe')] } })
    expect(screen.getByText(/Unsupported file type/)).toBeInTheDocument()
    expect(uploadMutate).not.toHaveBeenCalled()
  })

  it('rejects oversized files', () => {
    render(<ImportNormalizeTab mappings={[]} onMappingsChange={vi.fn()} />)
    const big = new File(['x'], 'roles.csv')
    Object.defineProperty(big, 'size', { value: 2 * 1024 * 1024 })
    fireEvent.change(screen.getByLabelText('Legacy roles file'), { target: { files: [big] } })
    expect(screen.getByText(/1 MiB limit/)).toBeInTheDocument()
  })

  it('uploads a valid file with the chosen prefix', () => {
    render(<ImportNormalizeTab mappings={[]} onMappingsChange={vi.fn()} />)
    fireEvent.change(screen.getByLabelText('Legacy roles file'), { target: { files: [new File(['a'], 'roles.csv')] } })
    expect(uploadMutate).toHaveBeenCalledWith(expect.objectContaining({ prefix: 'FR_' }), expect.anything())
  })
})
