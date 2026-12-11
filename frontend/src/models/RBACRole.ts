import { RoleDefinition } from '@/types/rbac'

export class RBACRole {
  constructor(private data: RoleDefinition) { }

  get id(): string { return this.data.role_id }
  get name(): string { return this.data.role_name }
  get type(): string { return this.data.role_type }
  get scope(): string { return this.data.role_scope }
  get parent(): string | undefined | null { return this.data.parent_role }
  get businessOwner(): string | undefined | null { return this.data.business_owner }
  get isEnabled(): boolean { return this.data.is_enabled }

  /**
  * Account roles are managed differently and often cannot be offboarded
  * as easily as bespoke or database-specific roles.
  */
  get canBeOffboarded(): boolean {
  return this.data.role_scope !== 'ACCOUNT'
  }

  /**
  * Determines if the role is a bespoke (custom) role.
  */
  get isBespoke(): boolean {
  return this.data.role_type.toUpperCase() === 'BESPOKE'
  }
}
