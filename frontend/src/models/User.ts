import { UserResponse } from '@/types/user'

export class User {
  constructor(private data: UserResponse) { }

  get userName(): string { return this.data.user_name }
  get email(): string { return this.data.email }
  get displayName(): string { return this.data.display_name || this.data.user_name }
  get isEnabled(): boolean { return this.data.is_enabled }
  get lastLogin(): string | undefined { return this.data.last_login }

  get hasMfa(): boolean { return this.data.has_mfa }
  get hasPassword(): boolean { return this.data.has_password }
  get isLocked(): boolean { return this.data.snowflake_lock }
  get isSCIMManaged(): boolean { return this.data.is_scim_managed || this.data.owner === 'PROVISIONER' }

  /**
  * Determines if the user is compliant with core security policies.
  */
  get isCompliant(): boolean {
  return this.data.has_mfa && !this.data.snowflake_lock
  }

  /**
  * Generates initials for avatar display.
  */
  get initials(): string {
  if (this.data.first_name && this.data.last_name) {
      return `${this.data.first_name[0]}${this.data.last_name[0]}`.toUpperCase()
  }
  return this.data.user_name.substring(0, 2).toUpperCase()
  }

  /**
  * Returns a human-readable user type.
  */
  get formattedType(): string {
  return this.data.user_type.charAt(0).toUpperCase() + this.data.user_type.slice(1).toLowerCase()
  }
}
