import streamlit as st

from config import ACCESS_LEVELS, ROLE_TYPE_DESCRIPTIONS, TRUST_ROLE_TYPES
from utils.application import get_application_container
from utils.governance_models import RoleBinding, RoleDefinition

container = get_application_container()
services = container.services

st.title('RBAC Orchestration')
st.write(
    'Create trust-scoped roles, attach explicit bindings, and review the managed RBAC catalog. '
    'This page depends on injected RBAC and naming services.'
)

create_tab, bind_tab, catalog_tab = st.tabs(['Define roles', 'Bind roles', 'Catalog'])

with create_tab:
    with st.form('rbac_role_definition'):
        trust_code = st.text_input('Trust code', placeholder='GSTT').strip().upper()
        role_scope = st.selectbox('Role scope', ('ACCOUNT', 'DATABASE', 'SCHEMA'))
        role_type = st.selectbox('Role type', TRUST_ROLE_TYPES)
        access_level = st.selectbox('Access level', ACCESS_LEVELS)
        database_name = st.text_input('Database name', placeholder='PATIENT_DATA').strip().upper()
        schema_name = st.text_input('Schema name', placeholder='RAW').strip().upper()
        parent_role_name = st.text_input('Parent role', placeholder='GSTT__ENGINEER').strip().upper()
        notes = st.text_area('Notes', placeholder='Why this role exists and any review context.')
        is_enabled = st.checkbox('Enable role', value=True)
        submitted = st.form_submit_button('Save role draft')

    preview_role_name = services.naming.build_role_name(
        trust_code=trust_code,
        role_type=role_type,
        access_level=access_level,
        role_scope=role_scope,
        database_name=database_name,
        schema_name=schema_name,
    )
    st.code(services.naming.build_role_preview(preview_role_name, role_scope), language='sql')

    if submitted:
        if role_scope == 'ACCOUNT' and not trust_code:
            st.error('Account roles require a trust code.')
        elif role_scope != 'ACCOUNT' and not database_name:
            st.error('Database and schema roles require a database name.')
        elif role_scope == 'SCHEMA' and not schema_name:
            st.error('Schema roles require a schema name.')
        else:
            services.rbac.save_role_definition(
                RoleDefinition(
                    role_name=preview_role_name,
                    trust_code=trust_code or None,
                    role_scope=role_scope,
                    access_level=access_level if role_scope != 'ACCOUNT' else None,
                    role_type=role_type,
                    database_name=database_name or None,
                    schema_name=schema_name or None,
                    parent_role_name=parent_role_name or None,
                    is_bespoke=role_type == 'BESPOKE',
                    is_enabled=is_enabled,
                    source_model='GOVSPHERE',
                    notes=notes or None,
                )
            )
            st.success(f'Saved role draft for {preview_role_name}.')

    st.markdown('## Role type guide')
    for role_name, description in ROLE_TYPE_DESCRIPTIONS.items():
        st.write(f'- {role_name}: {description}')

with bind_tab:
    role_options = [role.role_name for role in services.rbac.list_role_definitions()]
    with st.form('rbac_role_binding'):
        role_name = st.selectbox('Managed role', role_options if role_options else [''], disabled=not role_options)
        grantee_type = st.selectbox('Grant to', ('ROLE', 'USER'))
        grantee_name = st.text_input('Grantee name', placeholder='GSTT__ENGINEER').strip().upper()
        binding_reason = st.text_area('Reason', placeholder='Inherited access path or approved exception context.')
        approved_by = st.text_input('Approved by', placeholder='SECURITY_ADMIN').strip().upper()
        submitted = st.form_submit_button('Save binding')

    if role_name:
        st.code(services.naming.build_binding_preview(role_name, grantee_name or 'TARGET_NAME', grantee_type), language='sql')
    if submitted:
        if not role_name or not grantee_name:
            st.error('A managed role and grantee name are required.')
        else:
            services.rbac.save_role_binding(
                RoleBinding(
                    role_name=role_name,
                    grantee_type=grantee_type,
                    grantee_name=grantee_name,
                    binding_reason=binding_reason or None,
                    is_exception=False,
                    approved_by=approved_by or None,
                )
            )
            st.success('Saved role binding.')

with catalog_tab:
    role_rows = [role.to_record() for role in services.rbac.list_role_definitions()]
    binding_rows = [binding.to_record() for binding in services.rbac.list_role_bindings()]
    st.markdown('## Managed role definitions')
    if role_rows:
        st.dataframe(role_rows, use_container_width=True)
    else:
        st.info('No role definitions yet.')
    st.markdown('## Role bindings')
    if binding_rows:
        st.dataframe(binding_rows, use_container_width=True)
    else:
        st.info('No role bindings yet.')
