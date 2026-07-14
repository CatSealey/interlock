"""Templates domain components - SOLID-compliant architecture."""

from src.ui.components.domains.templates.tables import (
    TemplateTable,
    ComplianceDocumentTable,
    AuditTrailTable,
)
from src.ui.components.domains.templates.forms import (
    TemplateForm,
    ComplianceDocumentExportForm,
)
from src.ui.components.domains.templates.transformers import (
    TemplateTransformer,
    ComplianceDocumentTransformer,
    AuditTrailTransformer,
)
from src.ui.components.domains.templates.renderers import (
    StreamlitTableRenderer,
    TemplateDetailRenderer,
    ComplianceDocumentDetailRenderer,
    AuditTrailDetailRenderer,
    TemplateFormRenderer,
    ComplianceDocumentExportFormRenderer,
)

__all__ = [
    # Tables
    "TemplateTable",
    "ComplianceDocumentTable",
    "AuditTrailTable",
    # Forms
    "TemplateForm",
    "ComplianceDocumentExportForm",
    # Transformers
    "TemplateTransformer",
    "ComplianceDocumentTransformer",
    "AuditTrailTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "TemplateDetailRenderer",
    "ComplianceDocumentDetailRenderer",
    "AuditTrailDetailRenderer",
    "TemplateFormRenderer",
    "ComplianceDocumentExportFormRenderer",
]
