import streamlit as st

st.title("Cargar Caso")

case_id = st.text_input("ID Caso (interno)", value="")


pdf = st.file_uploader("Subir Documento PDF", type=["pdf"])

if st.button("Guardar y continuar"):
    if not case_id or not pdf:
        st.error("Debes ingresar el ID Caso y subir un documento PDF.")
    else:
        st.session_state["case"] = {
            "case_id": case_id,
            "pdf": pdf.read(),
        }
        st.success("Caso guardado en la sesión. Puedes continuar al siguiente paso: Extraccion.")