import streamlit as st

from utils.application import get_application_container

container = get_application_container()
services = container.services

st.title('Migration Studio')
st.write(
    'Map archived RBAC names into GovSphere-managed drafts. Parsing and import decisions flow through the injected migration service.'
)

legacy_text = st.text_area(
    'Paste legacy role names',
    placeholder='GSTT__ENGINEER\nGSTT__ANALYST\nPATIENT_DATA__DB__READER',
    height=200,
)
role_names = [line.strip() for line in legacy_text.splitlines() if line.strip()]
candidates = services.migration.parse_legacy_roles(role_names)
parsed_rows = [candidate.to_record() for candidate in candidates]

if parsed_rows:
    st.markdown('## Parsed preview')
    st.dataframe(parsed_rows, use_container_width=True)
else:
    st.info('Paste legacy role names to preview how GovSphere will classify them.')

if st.button('Import account-role drafts', disabled=not parsed_rows):
    imported = services.migration.import_account_role_candidates(candidates)
    if imported:
        st.success(f'Imported {len(imported)} account-role drafts into the RBAC catalog.')
    else:
        st.warning('No importable account-role names were found in the provided input.')
