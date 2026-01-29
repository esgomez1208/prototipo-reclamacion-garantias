import streamlit as st
from datetime import datetime
import pandas as pd


def _now_iso():
    return datetime.utcnow().isoformat() + "Z"


def _init_case_history():
    """
    Guarda un histórico de casos "tipo BD" en memoria (para demo).
    En producción esto iría a Base de Datos definida.
    """
    if "cases_history" not in st.session_state:
        st.session_state["cases_history"] = []  # list[dict]


def _upsert_current_case_snapshot():
    """
    Toma lo que haya en session_state y lo registra como una fila "snapshot".
    Si ya existe case_id en history, reemplaza el último snapshot.
    """
    case = st.session_state.get("case")
    fields = st.session_state.get("extracted_fields", {})
    validation = st.session_state.get("validation_result", {})
    receipt = st.session_state.get("portal_receipt", {})
    core_mark = st.session_state.get("core_mark", {})

    if not case:
        return

    row = {
        "timestamp": _now_iso(),
        "case_id": case.get("case_id"),
        "customer_id": case.get("customer_id"),
        "obligation_id": case.get("obligation_id"),
        "radicado_juzgado": fields.get("radicado"),
        "fecha_providencia": fields.get("fecha_providencia"),
        "score_validacion": validation.get("score"),
        "passed_validacion": validation.get("passed"),
        "estado_validacion": validation.get("status"),
        "radicado_portal": receipt.get("portal_radicado"),
        "estado_portal": receipt.get("status"),
        "estado_core": core_mark.get("new_status"),
        "last_event": _infer_last_event(receipt, core_mark, validation),
    }

    _init_case_history()
    # Reemplaza el último registro de ese case_id si existe
    hist = st.session_state["cases_history"]
    idx = next((i for i, r in enumerate(hist) if r.get("case_id") == row["case_id"]), None)
    if idx is None:
        hist.append(row)
    else:
        hist[idx] = row


def _infer_last_event(receipt: dict, core_mark: dict, validation: dict) -> str:
    if core_mark and core_mark.get("new_status"):
        return "CORE_MARKED"
    if receipt and receipt.get("portal_radicado"):
        return "SUBMITTED_PORTAL"
    if validation and validation.get("status"):
        return "VALIDATED"
    return "CREATED"


def _kpi_rate(df: pd.DataFrame, col: str, value=True) -> float:
    if df.empty or col not in df.columns:
        return 0.0
    return float((df[col] == value).mean())


st.title("Reportes y KPIs")

# Actualiza snapshot de caso actual
_upsert_current_case_snapshot()

_init_case_history()
df = pd.DataFrame(st.session_state["cases_history"])

st.caption(
    "Reporte en modo prototipo: usa memoria de sesión como 'base de datos'. "
)

if df.empty:
    st.info("Aún no hay casos registrados. Ejecuta el flujo en las páginas 1 a 4.")
    st.stop()

# Filtros
st.subheader("Filtros")
col1, col2, col3 = st.columns(3)

with col1:
    filtro_estado = st.multiselect(
        "Estado validación",
        options=sorted([x for x in df["estado_validacion"].dropna().unique().tolist()]),
        default=[],
    )

with col2:
    filtro_portal = st.multiselect(
        "Estado portal",
        options=sorted([x for x in df["estado_portal"].dropna().unique().tolist()]),
        default=[],
    )

with col3:
    filtro_core = st.multiselect(
        "Estado Core",
        options=sorted([x for x in df["estado_core"].dropna().unique().tolist()]),
        default=[],
    )

fdf = df.copy()

if filtro_estado:
    fdf = fdf[fdf["estado_validacion"].isin(filtro_estado)]
if filtro_portal:
    fdf = fdf[fdf["estado_portal"].isin(filtro_portal)]
if filtro_core:
    fdf = fdf[fdf["estado_core"].isin(filtro_core)]

st.divider()

# KPIs
st.subheader("KPIs (prototipo)")
k1, k2, k3, k4 = st.columns(4)

total = len(fdf)
aprobados = int((fdf["passed_validacion"] == True).sum())  # noqa: E712
enviados = int(fdf["radicado_portal"].notna().sum())
marcados = int(fdf["estado_core"].notna().sum())

with k1:
    st.metric("Casos", total)
with k2:
    st.metric("Aprobados validación", aprobados)
with k3:
    st.metric("Enviados a portal (mock)", enviados)
with k4:
    st.metric("Marcados en Core (mock)", marcados)

# Ratios
r1, r2, r3 = st.columns(3)
with r1:
    st.metric("% Aprobación", f"{(aprobados/max(total,1))*100:.1f}%")
with r2:
    st.metric("% Envío (sobre total)", f"{(enviados/max(total,1))*100:.1f}%")
with r3:
    st.metric("% Marcación (sobre total)", f"{(marcados/max(total,1))*100:.1f}%")

st.divider()

# Tabla principal
st.subheader("Tabla de casos")
cols = [
    "timestamp",
    "case_id",
    "customer_id",
    "obligation_id",
    "radicado_juzgado",
    "fecha_providencia",
    "score_validacion",
    "passed_validacion",
    "estado_validacion",
    "radicado_portal",
    "estado_portal",
    "estado_core",
    "last_event",
]
st.dataframe(fdf[cols].sort_values("timestamp", ascending=False), use_container_width=True)

# Export
st.subheader("Exportar")
csv = fdf[cols].to_csv(index=False).encode("utf-8")
st.download_button(
    "Descargar reporte (CSV)",
    data=csv,
    file_name="reporte_casos_kpis.csv",
    mime="text/csv",
)

st.divider()

# Hallazgos frecuentes
st.subheader("Errores frecuentes")
audit = pd.DataFrame(st.session_state.get("audit_log", []))
if audit.empty:
    st.write("No hay auditoría en esta sesión.")
else:
    # Cuenta eventos por tipo
    counts = audit["event_type"].value_counts().reset_index()
    counts.columns = ["event_type", "count"]
    st.dataframe(counts, use_container_width=True)