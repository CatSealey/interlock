"""Data governance form components (SOLID-compliant refactor)

Architecture:
- FormRenderers: Encapsulate form field rendering (SRP)
- Forms: Orchestrate renderers using dependency injection (DIP)
- Components: Consistent interface for all forms (LSP)
"""

from typing import Optional, List, Dict, Any
from src.ui.components.core.base import BaseForm
from src.ui.components.domains.governance.renderers import (
    FormRenderer,
    AssetFormRenderer,
    LineageFormRenderer,
    QualityMetricFormRenderer,
)


class AssetRegistrationForm(BaseForm):
    """Register data assets - dependency injection pattern (DIP)."""

    def __init__(self, key_prefix: str = "asset_registration", renderer: Optional[FormRenderer] = None):
        super().__init__(key_prefix)
        self.renderer: FormRenderer = renderer or AssetFormRenderer()

    def _render_fields(self) -> Optional[Dict[str, Any]]:
        """Render form fields for asset registration"""
        return self.renderer.render_form()

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class LineageTrackingForm(BaseForm):
    """Track data lineage - dependency injection pattern (DIP)."""

    def __init__(self, available_assets: Optional[List[str]] = None, key_prefix: str = "lineage_tracking", renderer: Optional[FormRenderer] = None):
        super().__init__(key_prefix)
        self.available_assets: List[str] = available_assets or []
        self.renderer: FormRenderer = renderer or LineageFormRenderer()

    def _render_fields(self) -> Optional[Dict[str, Any]]:
        """Render form fields for lineage tracking"""
        return self.renderer.render_form(available_assets=self.available_assets)

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class QualityMetricForm(BaseForm):
    """Record quality metrics - dependency injection pattern (DIP)."""

    def __init__(self, available_assets: Optional[List[str]] = None, key_prefix: str = "quality_metric", renderer: Optional[FormRenderer] = None):
        super().__init__(key_prefix)
        self.available_assets: List[str] = available_assets or []
        self.renderer: FormRenderer = renderer or QualityMetricFormRenderer()

    def _render_fields(self) -> Optional[Dict[str, Any]]:
        """Render form fields for quality metrics"""
        return self.renderer.render_form(available_assets=self.available_assets)

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")
