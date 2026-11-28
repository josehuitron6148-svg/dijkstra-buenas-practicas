# Título: Interfaz Web Interactiva con Streamlit - Proyecto 4
# Autor: José Carlos Isaí Huitrón Barrón
# Fecha: 2026-11-28
# Descripción: Frontend web para gestión de redes con SQLite y Dijkstra.

import streamlit as st

from db_handler import DBHandler, ErrorIntegridadBD, ErrorOperacionBD
from grafos import Grafo


def sincronizar_memoria(db: DBHandler) -> None:
    """Sincroniza el grafo en st.session_state desde la base de datos."""
    st.session_state.grafo = db.cargar_grafo_desde_bd()


def inicializar_estado() -> DBHandler:
    """Inicializa la conexión lógica y carga el grafo en st.session_state."""
    if "db" not in st.session_state:
        try:
            db = DBHandler("nodos.db")
            db.poblar_datos_prueba()
            st.session_state.db = db
        except ErrorOperacionBD as err:
            st.error(f"Error operativo al inicializar la BD: {err}")
            st.stop()
        except OSError as err:
            st.error(f"Error de acceso al archivo de base de datos: {err}")
            st.stop()

    db_actual: DBHandler = st.session_state.db

    if "grafo" not in st.session_state:
        try:
            sincronizar_memoria(db_actual)
        except ErrorOperacionBD as err:
            st.error(f"Error al cargar las conexiones desde la BD: {err}")
            st.session_state.grafo = Grafo()
        except ValueError as err:
            st.warning(f"Se omitieron datos con formato inválido: {err}")
            st.session_state.grafo = Grafo()

    return db_actual


def main() -> None:
    """Renderiza el registro de nodos, cálculo Dijkstra y tabla de red."""
    st.set_page_config(
        page_title="Sistema de Red de Transporte - Dijkstra",
        page_icon="🗺️",
        layout="wide",
    )

    db = inicializar_estado()

    st.title("🗺️ Sistema de Red de Transporte de Nodos")
    st.markdown(
        "Gestiona conexiones en **nodos.db** (SQLite) y calcula rutas "
        "óptimas con **Dijkstra**."
    )

    col_registro, col_dijkstra = st.columns(2)

    with col_registro:
        st.subheader("1. Agregar nueva conexión")

        with st.form("form_agregar_conexion", clear_on_submit=True):
            nodo_origen = st.text_input(
                "Nodo de origen", placeholder="Ej. CUGDL"
            )
            nodo_destino = st.text_input(
                "Nodo de destino", placeholder="Ej. CUCEI"
            )
            peso_tramo = st.number_input(
                "Peso / Distancia",
                min_value=0.1,
                value=5.0,
                step=0.5,
            )

            enviado = st.form_submit_button(
                "Guardar conexión", use_container_width=True
            )

            if enviado:
                try:
                    orig_limpio = nodo_origen.strip()
                    dest_limpio = nodo_destino.strip()

                    db.guardar_conexion(
                        orig_limpio, dest_limpio, float(peso_tramo)
                    )
                    sincronizar_memoria(db)

                    st.success(
                        f"✅ Conexión **{orig_limpio} ↔ {dest_limpio}** "
                        f"({peso_tramo}) guardada en SQLite."
                    )
                    st.rerun()

                except ValueError as err:
                    st.warning(f"⚠️ Dato inválido: {err}")
                except ErrorIntegridadBD as err:
                    st.error(f"❌ Error de integridad en la BD: {err}")
                except ErrorOperacionBD as err:
                    st.error(f"❌ Error operativo en la BD: {err}")

    with col_dijkstra:
        st.subheader("2. Calcular ruta más corta (Dijkstra)")

        grafo_actual: Grafo = st.session_state.grafo
        nodos_disponibles = grafo_actual.obtener_nodos()

        if len(nodos_disponibles) >= 2:
            calc_origen = st.selectbox(
                "Selecciona el nodo de origen",
                options=nodos_disponibles,
                key="select_origen",
            )
            calc_destino = st.selectbox(
                "Selecciona el nodo de destino",
                options=nodos_disponibles,
                index=1,
                key="select_destino",
            )

            if st.button(
                "Ejecutar Dijkstra", type="primary", use_container_width=True
            ):
                try:
                    if calc_origen == calc_destino:
                        raise ValueError(
                            "El nodo de origen y destino deben ser distintos."
                        )

                    costo, ruta = grafo_actual.dijkstra(
                        calc_origen, calc_destino
                    )

                    if costo is None or not ruta:
                        st.warning(
                            f"⚠️ No existe una ruta válida entre "
                            f"**{calc_origen}** y **{calc_destino}**."
                        )
                    else:
                        st.success(
                            f"**Costo / Distancia mínima:** {costo:.2f}"
                        )
                        st.info(f"**Ruta óptima:** {' ➔ '.join(ruta)}")

                except ValueError as err:
                    st.warning(f"⚠️ {err}")
                except KeyError as err:
                    st.error(f"❌ Nodo no encontrado en memoria: {err}")
        else:
            st.info(
                "Registra al menos dos nodos conectados para calcular rutas."
            )

    st.divider()
    st.subheader("3. Conexiones registradas en la red (Consulta SQL JOIN)")

    try:
        tabla_conexiones = db.obtener_dataframe_conexiones()
        if tabla_conexiones.empty:
            st.caption("No hay conexiones registradas en la base de datos.")
        else:
            st.dataframe(
                tabla_conexiones, use_container_width=True, hide_index=True
            )
    except ErrorOperacionBD as err:
        st.error(f" Error al consultar las conexiones en SQLite: {err}")
    except ValueError as err:
        st.warning(f" Error al procesar los registros: {err}")


if __name__ == "__main__":
    main()
