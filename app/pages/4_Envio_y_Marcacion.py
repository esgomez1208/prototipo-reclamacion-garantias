import streamlit as st
from datetime import datetime
import pandas as pd

from src.adapters.portal_mock_uploader import submit_to_portal
from src.adapters.as400_mock_marker import mark_as400


def _now_iso():
    return datetime.utcnow().isoformat() + "Z"


def _init_audit():
    if "audit_log" not in st.session_state:
        st.session_state["audit_log"] = []  # list[dict]


def _log_event(event_type: str, details: dict):
    _init_audit()
    case = st.session_state.get("case", {})
    st.session_state["audit_log"].append(
        {
            "timestamp": _now_iso(),
            "case_id": case.get("case_id"),
            "event_type": event_type,
            "details": details,
        }
    )


st.title("Envío y Marcación")

case = st.session_state.get("case")
fields = st.session_state.get("extracted_fields")
validation = st.session_state.get("validation_result")

if not case or not fields or not validation:
    st.warning("Primero completa: 1) Cargar caso → 2) Extracción → 3) Validación.")
    st.stop()

# Resumen del caso
st.subheader("Resumen del caso")
col1, col2, col3 = st.columns(3)
with col1:
    st.write("**Case ID:**", case.get("case_id"))
    st.write("**Cliente:**", case.get("customer_id") or "—")
with col2:
    st.write("**Obligación:**", case.get("obligation_id") or "—")
    st.write("**Radicado (juzgado):**", fields.get("radicado") or "—")
with col3:
    st.write("**Score validación:**", validation.get("score"))
    st.write("**Estado validación:**", validation.get("status"))

passed = bool(validation.get("passed"))

st.divider()

# Construcción de payload "tipo portal"
st.subheader("Payload para portal externo")
payload = {
    "case_id": case.get("case_id"),
    "customer_id": case.get("customer_id"),
    "obligation_id": case.get("obligation_id"),
    "mandamiento": {
        "radicado": fields.get("radicado"),
        "fecha_providencia": fields.get("fecha_providencia"),
        "juzgado": fields.get("juzgado"),
        "demandante": fields.get("demandante"),
        "demandado": fields.get("demandado"),
        "valor_total": fields.get("valor_total"),
    },
    "metadata": {
        "created_at": _now_iso(),
        "source": "streamlit_prototype",
        "mode": "mock",
    },
}

st.json(payload)

st.info(
    "Este módulo: no usa credenciales reales, no navega portales reales. "
    "Simula el acuse de recibo y deja lista la interfaz para reemplazar por Playwright/Selenium/UiPath."
)

# Envío mock
st.subheader("1) Envío al portal (mock)")

if not passed:
    st.warning(
        "La validación no está aprobada. En un proceso real, esto bloquearía el envío."
    )

col_send, col_state = st.columns([1, 2])

with col_send:
    can_submit = passed or st.checkbox("Forzar envío (solo para demo)", value=False)
    if st.button("Enviar reclamación (mock)", disabled=not can_submit):
        receipt = submit_to_portal(case_id=case["case_id"], payload=payload)
        st.session_state["portal_receipt"] = receipt
        _log_event("PORTAL_SUBMIT", receipt)

with col_state:
    receipt = st.session_state.get("portal_receipt")
    if receipt:
        st.success("Envío simulado OK. Acuse recibido.")
        st.write("**Radicado portal:**", receipt.get("portal_radicado"))
        st.write("**Submitted at:**", receipt.get("submitted_at"))
        st.write("**Status:**", receipt.get("status"))
    else:
        st.write("Aún no se ha realizado un envío.")

st.divider()

# Marcación mock AS400 / Core
st.subheader("Marcación en Core (AS400)")

receipt = st.session_state.get("portal_receipt")
if not receipt:
    st.warning("Primero realiza el envío al portal para habilitar la marcación.")
else:
    estado = st.selectbox(
        "Nuevo estado a marcar en Core/AS400",
        options=[
            "GARANTIA_ENVIADA",
            "GARANTIA_EN_VALIDACION",
            "GARANTIA_APROBADA",
            "GARANTIA_RECHAZADA",
            "GARANTIA_SUBSANACION",
        ],
        index=0,
    )

    if st.button("Marcar estado en Core/AS400"):
        mark = mark_as400(
            customer_id=case.get("customer_id") or "UNKNOWN",
            obligation_id=case.get("obligation_id") or "UNKNOWN",
            status=estado,
        )
        st.session_state["core_mark"] = mark
        _log_event("AS400_MARK", mark)

    mark = st.session_state.get("core_mark")
    if mark:
        st.success("Marcación simulada OK.")
        st.write("**Cliente:**", mark.get("customer_id"))
        st.write("**Obligación:**", mark.get("obligation_id"))
        st.write("**Nuevo estado:**", mark.get("new_status"))
        st.write("**Marked at:**", mark.get("marked_at"))

st.divider()

# Auditoría visible
st.subheader("Auditoría / Trazabilidad")

_init_audit()
audit_df = pd.DataFrame(st.session_state["audit_log"])
if audit_df.empty:
    st.write("Aún no hay eventos registrados.")
else:
    st.dataframe(audit_df, use_container_width=True)

    csv = audit_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Descargar auditoría (CSV)",
        data=csv,
        file_name=f"audit_{case.get('case_id','case')}.csv",
        mime="text/csv",
    )