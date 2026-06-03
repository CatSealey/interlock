import streamlit as st

from config import RISK_LEVELS
from utils.application import get_application_container
from utils.governance_models import SodException, SodRule

container = get_application_container()
services = container.services
role_options = [role.role_name for role in services.rbac.list_role_definitions()]

st.title('SoD Workspace')
st.write(
    'Manage toxic-combination rules and break-glass exceptions through injected SoD services and typed models.'
)

rules_tab, exceptions_tab, review_tab = st.tabs(['Rules', 'Exceptions', 'Review'])

with rules_tab:
    with st.form('sod_rule_definition'):
        rule_id = st.text_input('Rule id', placeholder='SOD_001').strip().upper()
        rule_name = st.text_input('Rule name', placeholder='Engineer cannot approve own exception').strip()
        role_name_a = st.selectbox('Role name A', role_options if role_options else [''], disabled=not role_options)
        role_name_b = st.selectbox('Role name B', role_options if role_options else [''], disabled=not role_options, key='rule_role_b')
        risk_level = st.selectbox('Risk level', RISK_LEVELS)
        exception_allowed = st.checkbox('Exceptions allowed', value=False)
        description = st.text_area('Description', placeholder='Document why this role combination is toxic.')
        submitted = st.form_submit_button('Save SoD rule')

    if submitted:
        if not rule_id or not rule_name or not role_name_a or not role_name_b:
            st.error('Rule id, rule name, and both roles are required.')
        else:
            services.sod.save_rule(
                SodRule(
                    rule_id=rule_id,
                    rule_name=rule_name,
                    role_name_a=role_name_a,
                    role_name_b=role_name_b,
                    risk_level=risk_level,
                    exception_allowed=exception_allowed,
                    description=description or None,
                )
            )
            st.success(f'Saved SoD rule {rule_id}.')

with exceptions_tab:
    with st.form('sod_exception_definition'):
        user_name = st.text_input('User name', placeholder='ANALYST.USER').strip().upper()
        role_name_a = st.selectbox('Exception role A', role_options if role_options else [''], disabled=not role_options, key='exception_role_a')
        role_name_b = st.selectbox('Exception role B', role_options if role_options else [''], disabled=not role_options, key='exception_role_b')
        approved_by = st.text_input('Approved by', placeholder='SECURITY_ADMIN').strip().upper()
        expires_at = st.date_input('Expires at', value=services.sod.default_exception_expiry())
        justification = st.text_area('Justification', placeholder='Business reason and expiry rationale.')
        submitted = st.form_submit_button('Save exception')

    if submitted:
        if not user_name or not role_name_a or not role_name_b or not approved_by or not justification:
            st.error('User, roles, approver, and justification are required.')
        else:
            services.sod.save_exception(
                SodException(
                    user_name=user_name,
                    role_name_a=role_name_a,
                    role_name_b=role_name_b,
                    approved_by=approved_by,
                    expires_at=str(expires_at),
                    justification=justification,
                )
            )
            st.success(f'Saved SoD exception for {user_name}.')

with review_tab:
    rules = [rule.to_record() for rule in services.sod.list_rules()]
    exceptions = [exception.to_record() for exception in services.sod.list_exceptions()]
    st.markdown('## Conflict rules')
    if rules:
        st.dataframe(rules, use_container_width=True)
    else:
        st.info('No SoD rules saved yet.')
    st.markdown('## Exceptions')
    if exceptions:
        st.dataframe(exceptions, use_container_width=True)
    else:
        st.info('No SoD exceptions saved yet.')
