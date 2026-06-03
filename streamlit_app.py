import streamlit as st

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from utils.application import get_application_container
from utils.bootstrapper import run_bootstrap_sequence

st.set_page_config(page_title='GovSphere', layout='wide')

container = get_application_container()
services = container.services
session_context = container.session_context
session = session_context.session if session_context.available else None

st.title('GovSphere')
st.caption('Snowflake governance prototype foundation')

if session is not None:
    if 'bootstrap_summary' not in st.session_state:
        with st.spinner('Bootstrapping governance control layer...'):
            st.session_state['bootstrap_summary'] = run_bootstrap_sequence(session)
    st.success(
        f'Connected to Snowflake. Control layer target: {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}'
    )
else:
    st.warning(session_context.message)

overview = services.metrics.overview()
left, right, lower_left, lower_right = st.columns(4)
left.metric('Managed roles', overview['managed_roles'])
right.metric('Role bindings', overview['role_bindings'])
lower_left.metric('Active RLS policies', overview['active_rls_policies'])
lower_right.metric('Open drift findings', overview['open_drift_findings'])

st.markdown('## Control plane status')
status_left, status_right = st.columns(2)
status_left.write(
    'Dependencies are now built once through an application container, which injects repository and domain services into the UI layer.'
)
status_right.write(
    'The service layer is split by domain boundaries: RBAC, RLS, SoD, migration, documentation, audit, metrics, and health scanning.'
)

st.markdown('## Recent activity')
recent_activity = [event.to_record() for event in services.audit.recent()]
if recent_activity:
    st.dataframe(recent_activity, use_container_width=True)
else:
    st.info('No governance activity recorded yet. Use the sidebar pages to create metadata drafts.')
