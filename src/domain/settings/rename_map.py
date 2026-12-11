"""Append-only history of page/tab id renames.

Page and tab visibility settings are keyed by these ids (see
``SettingsRepository``), not by an id separate from the display label -
so renaming a page or a tab's label is also renaming its settings key.
Without this map, a rename silently orphans whatever a user already
configured: the old key's row sits dead in the control table, and the
new key starts over at the default (visible).

Add an entry here in the same change that renames a page or tab, and the
next startup carries the existing setting forward onto the new key. Never
remove or edit past entries - this is a changelog, not current state, and
old installations may not migrate again until they've seen every entry
since whatever version they last ran.
"""

from typing import Dict, List, Tuple

#: old_page_id -> new_page_id
PAGE_RENAMES: Dict[str, str] = {
    "2_RLS_and_CLS_Planner": "2_FGAC_Planner",
}

#: (old_page_id, old_tab_name, new_page_id, new_tab_name)
#: old_page_id is the id the record was saved under *before* any page rename
#: above, so a page rename and its tabs' renames migrate correctly together
#: in one pass regardless of order.
TAB_RENAMES: List[Tuple[str, str, str, str]] = [
    (
        "2_RLS_and_CLS_Planner", "Masking Policies (CLS)",
        "2_FGAC_Planner", "Column-Level Security (CLS)",
    ),
    (
        "2_RLS_and_CLS_Planner", "Policy Preview",
        "2_FGAC_Planner", "Policy Review",
    ),
]
