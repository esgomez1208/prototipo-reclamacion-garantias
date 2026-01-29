import streamlit as st
from src.config.settings import AppSettings, load_rules
from src.services.validation_service import validate

st.title("Validacion")

case_fields = st.session_state.get("extracted_fields")
if not case_fields:
    st.warning("Primero ejecuta la extraccion.")
    st.stop()

settings = AppSettings()
rules = load_rules(settings.rules_path)

result = validate(case_fields, rules, accuracy_score=1.0)
st.session_state["validation_result"] = result.model_dump()

st.metric("Score", result.score)
st.write("Estado:", result.status)

if result.passed:
    st.success("APROBADO para envio.")
else:
    st.warning("NO aprobado. Revisa los hallazgos.")

st.subheader("Hallazgos")
for f in result.findings:
    st.write("- ", f)
