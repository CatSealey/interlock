import streamlit as st

from utils.application import get_application_container
from utils.governance_models import RlsPolicy

container = get_application_container()
services = container.services
role_options = [role.role_name for role in services.rbac.list_role_definitions()]

st.title('RLS Planner')
st.write(
    'Capture row-level security intent as managed metadata. The page now works through injected RLS and naming services.'
)

with st.form('rls_policy_definition'):
    policy_name = st.text_input('Policy name', placeholder='RAP_PATIENT_REGION').strip().upper()
    target_database = st.text_input('Target database', placeholder='PATIENT_DATA').strip().upper()
    target_schema = st.text_input('Target schema', placeholder='CURATED').strip().upper()
    target_table = st.text_input('Target table', placeholder='ENCOUNTERS').strip().upper()
    filter_column = st.text_input('Filter column', placeholder='REGION_CODE').strip().upper()
    entitled_role_name = st.selectbox('Entitled role', role_options if role_options else [''], disabled=not role_options)
    filter_expression = st.text_area('Filter expression', placeholder='REGION_CODE = CURRENT_ROLE_REGION()')
    is_active = st.checkbox('Mark policy active', value=True)
    submitted = st.form_submit_button('Save policy draft')

preview_policy = RlsPolicy(
    policy_name=policy_name or 'RAP_EXAMPLE',
    target_database=target_database or None,
    target_schema=target_schema or None,
    target_table=target_table or 'TARGET_TABLE',
    filter_column=filter_column or 'FILTER_COLUMN',
    entitled_role_name=entitled_role_name or None,
    filter_expression=filter_expression or '<expression>',
    is_active=is_active,
)
st.code(services.naming.build_row_access_preview(preview_policy), language='sql')

if submitted:
    if not policy_name or not target_table or not filter_column:
        st.error('Policy name, target table, and filter column are required.')
    else:
        services.rls.save_policy(
            RlsPolicy(
                policy_name=policy_name,
                target_database=target_database or None,
                target_schema=target_schema or None,
                target_table=target_table,
                filter_column=filter_column,
                entitled_role_name=entitled_role_name or None,
                filter_expression=filter_expression or None,
                is_active=is_active,
            )
        )
        st.success(f'Saved policy draft for {policy_name}.')

policies = [policy.to_record() for policy in services.rls.list_policies()]
st.markdown('## Saved policy drafts')
if policies:
    st.dataframe(policies, use_container_width=True)
else:
    st.info('No RLS policies saved yet.')
