import streamlit as st

from utils.application import get_application_container

container = get_application_container()
services = container.services
documents = services.documentation.list_documents()

st.title('Knowledge Base')
st.write(
    'Browse the repository documentation from inside the app. The page depends on the injected documentation service.'
)

if not documents:
    st.warning('No documentation files were found.')
else:
    document_names = [document.name for document in documents]
    selected_name = st.selectbox('Document', document_names)
    selected_document = next(document for document in documents if document.name == selected_name)
    st.caption(selected_document.path)
    st.markdown(selected_document.content)
