
"""
# Taller de Buenas Prácticas - Programación III

**Autor:** José Carlos Isaí Huitrón Barrón
**Fecha de creación:** 13 de octubre del 2026
**Descripción:** Taller de buenas prácticas para la clase de programación III.

---

## Descripción del Proyecto

# Sistema de Cálculo de Rutas Óptimas (Dijkstra con SQLite)

## Descripción del Sistema
Este proyecto es una aplicación web desarrollada para gestionar una red de ubicaciones (nodos) y las distancias o tiempos de traslado entre ellas (conexiones), permitiendo calcular la ruta más corta entre dos puntos mediante el algoritmo de Dijkstra.

En esta versión final, el sistema evolucionó de guardar la información en archivos de texto plano (`.csv`) a utilizar una base de datos relacional local en SQLite (`nodos.db`). Para evitar datos repetidos y mantener la integridad de la información, la base de datos está dividida en dos tablas relacionadas: `nodos` (donde se guarda cada ubicación una sola vez) y `conexiones` (donde se registran los tramos enlazando los identificadores de origen y destino con su distancia).

## Cómo Funciona
1. **Registro de Conexiones:** El usuario ingresa un punto de origen, uno de destino y una distancia positiva. El sistema valida los datos, los guarda en SQLite y actualiza automáticamente la memoria de la sesión.
2. **Consulta Relacional (`JOIN`):** La aplicación lee las conexiones almacenadas cruzando ambas tablas mediante consultas SQL `JOIN` para reconstruir el grafo en memoria y mostrar la tabla completa en pantalla.
3. **Cálculo de Ruta Óptima:** El usuario elige un origen y un destino desde listas desplegables dinámicas, y el algoritmo de Dijkstra calcula el camino con menor costo total.

## Herramientas Utilizadas
* **Lenguaje:** Python 3.13
* **Interfaz Web:** Streamlit (`1.67.0`)
* **Manejo de Tablas:** Pandas (`3.0.5`)
* **Base de Datos y Gestión Visual:** SQLite (`sqlite3`) e inspección de tablas y llaves foráneas en **DBeaver**
* **Estándar de Calidad:** PEP 8 validado con `flake8`

## Ejecución del Programa
1. Clonar el repositorio e instalar las dependencias:
   ```bash
   pip install -r requirements.txt

## Conclusión de la Materia (Programación III)

A lo largo del semestre en Programación III aprendí la evolución progresiva del proyecto integrador: ver cómo la teoría de grafos y el algoritmo de Dijkstra cobraban vida primero en terminal, luego en una interfaz interactiva con Streamlit y finalmente respaldados por una base de datos formal inspeccionada en DBeaver. También valoré mucho aprender a aplicar estándares profesionales como el manejo específico de excepciones, la validación de datos y el cumplimiento de PEP 8 mediante `flake8`.

Por otro lado, lo que más se me dificultó fue mantener la disciplina de separar la lógica de negocio, la interfaz gráfica y la persistencia sin mezclar responsabilidades, así como acostumbrarme a limpiar cada detalle de estilo que exige el linter. Como área de mejora personal, considero que debo seguir practicando el diseño previo de la arquitectura antes de empezar a escribir código y profundizar más en pruebas automatizadas y consultas SQL avanzadas.

Finalmente, quiero expresar un sincero agradecimiento por el gran trabajo realizado durante todo el semestre. La claridad en el seguimiento de cada unidad, la exigencia enfocada en buenas prácticas reales de ingeniería y el acompañamiento constante hicieron de este curso una experiencia muy enriquecedora que cambia por completo mi forma de programar.
