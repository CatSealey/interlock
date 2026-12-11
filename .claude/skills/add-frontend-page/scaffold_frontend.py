#!/usr/bin/env python3
"""Scaffold a new frontend feature slice following InterLock's conventions.

Usage:
    python scaffold_frontend.py <feature-kebab> [--api-path /api/v1/x] [--dry-run]

    e.g. python scaffold_frontend.py access-reviews

Creates types, service, query keys, hook, a panel component, a thin page and
three starter tests, then prints the manual wiring (ServiceContext, query-key
index, App route, navigation, features, pages_config) it deliberately does not
edit. Never overwrites an existing file. Standard library only.
"""

# ruff: noqa: E501
# pylint: disable=line-too-long
# The TEMPLATES below are verbatim generated code and wiring snippets; wrapping
# them to the line limit would change the output, so line-length checks are disabled here.

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
FRONTEND = "frontend"

TEMPLATES: dict[str, str] = {
    "src/types/__kebab__.ts": """export interface __Pascal__Item {
  item_id: string
  name: string
  description?: string | null
}
""",
    "src/services/__Pascal__Service.ts": """import { BaseApiService } from './BaseApiService'
import type { __Pascal__Item } from '@/types/__kebab__'

export class __Pascal__Service extends BaseApiService {
  protected readonly basePath = '__API__'

  public async getItems() {
    const response = await this.get<__Pascal__Item[]>('')
    return response.data
  }

  public async getItem(itemId: string) {
    const response = await this.get<__Pascal__Item>(`/${itemId}`)
    return response.data
  }
}
""",
    "src/api/query-keys/__kebab__.ts": """export const __camel__QueryKeys = {
  all: ['__kebab__'] as const,
  items: () => [...__camel__QueryKeys.all, 'items'] as const,
  item: (itemId: string) => [...__camel__QueryKeys.all, 'item', itemId] as const,
}
""",
    "src/hooks/use__Pascal__.ts": """import { useQuery } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { __camel__QueryKeys } from '@/api/query-keys'

export function use__Pascal__Items() {
  const { __camel__Service } = useServices()
  return useQuery({
    queryKey: __camel__QueryKeys.items(),
    queryFn: () => __camel__Service.getItems(),
    staleTime: 30000,
  })
}

export function use__Pascal__Item(itemId: string) {
  const { __camel__Service } = useServices()
  return useQuery({
    queryKey: __camel__QueryKeys.item(itemId),
    queryFn: () => __camel__Service.getItem(itemId),
    enabled: Boolean(itemId),
  })
}
""",
    "src/components/__kebab__/__Pascal__Panel.tsx": """import { Layers } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Table } from '@/components/ui/Table'
import { use__Pascal__Items } from '@/hooks/use__Pascal__'
import { LoadingState, ErrorState } from '@/components/monitoring/shared/QueryStates'
import type { __Pascal__Item } from '@/types/__kebab__'

export function __Pascal__Panel() {
  const { data: items = [], isLoading, error } = use__Pascal__Items()

  const columns = [
    { header: 'Name', accessorKey: 'name', className: 'font-bold text-slate-900 dark:text-white' },
    { header: 'Description', accessorKey: 'description' },
  ]

  return (
    <StandardCard
      title="__Title__"
      subtitle="Replace with a one-line description of this panel"
      icon={<Layers size={20} />}
      noPadding
    >
      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message="Failed to fetch __title__" />
      ) : (
        <Table<__Pascal__Item>
          data={items}
          columns={columns}
          keyExtractor={(item) => item.item_id}
          emptyMessage="No __title__ found."
        />
      )}
    </StandardCard>
  )
}
""",
    "src/pages/__Pascal__.tsx": """import React from 'react'
import { Layers } from 'lucide-react'
import { PageHeader } from '@/components/ui/PageHeader'
import { __Pascal__Panel } from '@/components/__kebab__/__Pascal__Panel'

// Pages stay thin orchestrators: layout and tab state only; logic lives in
// components/__kebab__/ and hooks/use__Pascal__.ts.
const __Pascal__: React.FC = () => {
  return (
    <div className="pb-12">
      <PageHeader
        title="__Title__"
        description="Replace with a one-sentence page description."
        icon={<Layers size={32} />}
      />
      <__Pascal__Panel />
    </div>
  )
}

export default __Pascal__
""",
    "tests/components/__kebab__/__Pascal__Panel.test.tsx": """import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { __Pascal__Panel } from '@/components/__kebab__/__Pascal__Panel'

const state = vi.hoisted(() => ({
  value: {
    data: [{ item_id: '1', name: 'First item', description: 'desc' }] as unknown[] | undefined,
    isLoading: false,
    error: null as Error | null,
  },
}))

vi.mock('@/hooks/use__Pascal__', () => ({
  use__Pascal__Items: () => state.value,
}))

describe('__Pascal__Panel', () => {
  it('renders items', () => {
    render(<__Pascal__Panel />)
    expect(screen.getByText('First item')).toBeInTheDocument()
  })

  it('renders an error message when loading fails', () => {
    state.value = { data: undefined, isLoading: false, error: new Error('network error') }
    render(<__Pascal__Panel />)
    expect(screen.getByText(/Failed to fetch/i)).toBeInTheDocument()
  })
})
""",
    "tests/pages/__Pascal__.test.tsx": """import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import __Pascal__ from '@/pages/__Pascal__'

// Smoke test: the page renders at all. Behaviour is covered by the panel tests
// under frontend/tests/components/__kebab__/.
vi.mock('@/hooks/use__Pascal__', () => ({
  use__Pascal__Items: () => ({ data: [], isLoading: false, error: null }),
}))

describe('__Pascal__ page', () => {
  it('renders its heading', () => {
    render(<__Pascal__ />)
    expect(screen.getByRole('heading', { level: 1, name: '__Title__' })).toBeInTheDocument()
  })
})
""",
    "tests/services/__Pascal__Service.test.ts": """import { beforeEach, describe, expect, it, vi } from 'vitest'
import { apiClient } from '@/api/client'
import { __Pascal__Service } from '@/services/__Pascal__Service'

describe('__Pascal__Service', () => {
  const service = new __Pascal__Service()
  beforeEach(() => vi.restoreAllMocks())

  it('fetches the item list from the API', async () => {
    const get = vi.spyOn(apiClient, 'get').mockResolvedValue({ data: [{ item_id: '1', name: 'x' }] })
    const items = await service.getItems()
    expect(get).toHaveBeenCalledWith('__API__', undefined)
    expect(items).toHaveLength(1)
  })
})
""",
}


def words(kebab: str) -> list[str]:
    """Split a kebab-case name into words."""
    return kebab.split("-")


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", help="kebab-case feature name, e.g. access-reviews")
    parser.add_argument("--api-path", help="API base path (default /api/v1/<snake_case>)")
    parser.add_argument("--dry-run", action="store_true", help="list files, write nothing")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", args.feature):
        parser.error("feature must be kebab-case, e.g. access-reviews")

    parts = words(args.feature)
    pascal = "".join(p.capitalize() for p in parts)
    camel = parts[0] + "".join(p.capitalize() for p in parts[1:])
    title = " ".join(p.capitalize() for p in parts)
    api = args.api_path or "/api/v1/" + "_".join(parts)
    tokens = {
        "__kebab__": args.feature,
        "__Pascal__": pascal,
        "__camel__": camel,
        "__Title__": title,
        "__title__": title.lower(),
        "__API__": api,
    }

    def render(text: str) -> str:
        for key in sorted(tokens, key=len, reverse=True):
            text = text.replace(key, tokens[key])
        return text

    created = 0
    for template_path, body in TEMPLATES.items():
        target = REPO_ROOT / FRONTEND / render(template_path)
        rel = target.relative_to(REPO_ROOT)
        if target.exists():
            print(f"skip (exists)  {rel}")
            continue
        print(f"{'would create' if args.dry_run else 'create'}  {rel}")
        created += 1
        if not args.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(render(body), encoding="utf-8")

    snake = "_".join(parts)
    print(f"""
MANUAL WIRING (not auto-edited; insert next to neighbouring entries):

1. frontend/src/api/query-keys/index.ts
       export * from './{args.feature}'

2. frontend/src/contexts/ServiceContext.tsx  (3 places)
       import {{ {pascal}Service }} from '@/services/{pascal}Service';
       interface ServiceRegistry   ->  {camel}Service: {pascal}Service;
       useMemo({{...}})              ->  {camel}Service: new {pascal}Service(),

3. frontend/src/App.tsx
       const {pascal} = lazy(() => import('./pages/{pascal}'))
       <Route path="/{args.feature}" element={{<{pascal} />}} />

4. frontend/src/config/navigation.ts  - NAV entry, id must match step 6:
       {{ id: '<N>_{pascal}', path: '/{args.feature}', label: '{title}', icon: Layers }},
   frontend/src/config/features.ts   - card entry (same id, title, description, icon, colors)

5. Make sure the API exists (backend: /add-backend-feature or /add-api-endpoint).
   Service base path used: {api}

6. src/domain/settings/pages_config.py - add '<N>_{pascal}': {{'label': '{title}', 'tabs': []}}
   (ids are persisted in settings; keep the same id in navigation.ts / features.ts)

Then, from frontend/:
   npx vitest run tests/components/{args.feature} tests/pages/{pascal}.test.tsx tests/services/{pascal}Service.test.ts
   npx tsc --noEmit && npm run lint
(snake_case id for backend area, if it differs: {snake})
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
