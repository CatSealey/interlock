"""Database Role Governance Models - Metadata-driven automated RBAC"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from enum import Enum


class GovLayer(str, Enum):
    """The target object layer for the privilege"""
    DATABASE = "DATABASE"
    SCHEMA = "SCHEMA"
    TABLE = "TABLE"
    PLATFORM = "PLATFORM"


class GovPrivilegeType(str, Enum):
    """Whether the privilege is granted directly to the object or to children"""
    DIRECT = "DIRECT"
    CHILD = "CHILD"


@dataclass(frozen=True)
class GovAccessPrivilege:
    """Represents a standardized privilege mapping from the control table"""
    layer: GovLayer
    access_level: str  # e.g., 'OWNER', 'WRITER', 'READER', 'METADATA'
    privilege_type: GovPrivilegeType
    privilege: str     # e.g., 'SELECT', 'INSERT', 'OWNERSHIP'
    child_object_type: Optional[str] = None # e.g., 'TABLE', 'VIEW'


@dataclass(frozen=True)
class GovAccessHierarchyNode:
    """Represents an inheritance relationship in the governance model"""
    layer: GovLayer
    access_level: str
    parent_layer: str
    parent_access_level: Optional[str] = None


@dataclass(frozen=True)
class GovManagedDatabase:
    """Represents a database under InterLock management"""
    database_name: str
    is_imported_share: bool = False
    is_managed: bool = True
