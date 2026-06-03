import streamlit as st

from utils.application import get_application_container

container = get_application_container()
services = container.services

st.title('Health Checks')
st.write(
    'Run a lightweight metadata scan to identify missing references, weak SoD rules, and incomplete RLS drafts. '
    'The page delegates scan logic to the injected health service.'
)

if st.button('Run health scan', type='primary'):
    findings = services.health.run_scan()
    if findings:
        st.success(f'Health scan completed with {len(findings)} findings.')
    else:
        st.success('Health scan completed with no automated findings.')

findings = [finding.to_record() for finding in services.health.list_findings()]
st.markdown('## Current findings')
if findings:
    st.dataframe(findings, use_container_width=True)
else:
    st.info('No findings recorded yet.')

st.markdown('## Scan coverage')
st.write('- RBAC roles missing required scope details')
st.write('- Bindings that reference undefined roles')
st.write('- RLS policies missing filter expressions or role references')
st.write('- SoD rules that compare a role to itself')
