"""UI Components - SOLID-compliant, organized by domain.

Architecture:
- core/          → Base classes and abstractions (SRP, LSP, ISP, DIP)
- shared/        → Reusable utilities and renderers (DRY, OCP)
- domains/       → Domain-specific components (organized by business domain)

SOLID Principles:
✓ Single Responsibility - Each class has one reason to change
✓ Open/Closed - Open for extension, closed for modification
✓ Liskov Substitution - All components follow consistent interface
✓ Interface Segregation - Focused interfaces, no method bloat
✓ Dependency Inversion - Depends on abstractions, not implementations

Usage:
    # Old way (before restructuring)
    from src.ui.components.auth_network_table import NetworkPolicyTable

    # New way (organized structure)
    from src.ui.components.domains.auth.tables import NetworkPolicyTable

    # Convenience imports
    from src.ui.components import NetworkPolicyTable
"""

# Re-export core abstractions for convenience
from src.ui.components.core import (
    BaseComponent,
    BaseForm,
    BaseTable,
    BaseDialog,
    TableDataTransformer,
    TableRenderer,
    DetailRenderer,
    DashboardRenderer,
    FormRenderer,
)

__all__ = [
    # Core abstractions
    "BaseComponent",
    "BaseForm",
    "BaseTable",
    "BaseDialog",
    "TableDataTransformer",
    "TableRenderer",
    "DetailRenderer",
    "DashboardRenderer",
    "FormRenderer",
]
