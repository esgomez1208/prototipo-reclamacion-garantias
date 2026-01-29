# Prototipo – Reclamación de Garantías

Este repositorio contiene un **prototipo (MVP)** construido con **Python + Streamlit** para apoyar el proceso de **reclamación de garantías** ante portales externos (FNG/FAG), incluyendo:

- **Extracción automática** de información desde un PDF tipo *Mandamiento de Pago*.
- **Validación** de calidad / integridad / exactitud con **umbral (score)** configurable.
- **Envío al portal (MOCK)** + **marcación en Core/AS400 (MOCK)** para demostrar el flujo end-to-end.
- **Reportes y KPIs** básicos para seguimiento del proceso.

> **Importante:** Este prototipo corre en **modo local** para evitar el uso de credenciales reales y cumplir con restricciones de seguridad.

---

## Flujo del prototipo (pantallas)

1. **Cargar Caso**: subir PDF + metadatos básicos (id caso, cliente, obligación).
2. **Extracción**: lectura del PDF y extracción de campos (editable en UI).
3. **Validación**: checklist + score + decisión (Aprobado / Subsanación / Rechazado).
4. **Envío y Marcación (MOCK)**: simula radicado del portal y cambia estado en Core/AS400.
5. **Reportes/KPIs**: tabla de casos + métricas + export CSV.

---

## Requisitos

- Python 3.10+ (recomendado 3.11)

---

## Instalación y ejecución (local)

### 1) Crear entorno virtual
```bash
python3.11 -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows
```

### 2) Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3) Ejecutar la app

```bash
python3.11 -m streamlit run app/Home.py
```

---

## Configuración (umbral y reglas)

Las reglas de validación están en:

* `src/config/validation_rules.yaml`

Parámetros clave:

* `thresholds.approve_score`: umbral para aprobar envío
* `thresholds.warn_score`: umbral para subsanación

---

## Portal y AS400

En este prototipo **no se realizan integraciones reales**.

* `submit_to_portal()` genera un **radicado simulado** (acuse de recibo).
* `mark_as400()` simula el cambio de estado en Core/AS400.

Adapters:

* `src/adapters/portal_mock_uploader.py`
* `src/adapters/as400_mock_marker.py`

Esto permite demostrar el flujo completo sin credenciales ni acceso a sistemas internos.

---

## Licencia

Uso académico / prototipo.
(Actualizar según política interna si aplica.)
