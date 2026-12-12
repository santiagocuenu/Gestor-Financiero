# Gestor Financiero Personal

Aplicación de escritorio para registrar y analizar transacciones financieras personales. Desarrollada en Python con arquitectura en capas, persistencia en MySQL y visualización de datos con Matplotlib.

---

## Características

- Interfaz moderna en tema oscuro: panel con tarjetas de ingresos, gastos y balance, menú lateral y notificaciones
- Registro de ingresos y gastos con categoría y fecha automática
- Balance en tiempo real con clasificación de estado (Superávit / Déficit / Neutral)
- Historial persistente en MySQL: los datos se conservan al cerrar la aplicación
- Historial en tabla con filtros (Todos / Ingresos / Gastos)
- Gráficos de dona por categoría (ingresos y gastos) integrados en la ventana
- Exportación del historial completo a CSV
- Categorías normalizadas (sin espacios de más y en minúscula) para evitar duplicados como "Comida" y "comida"

---

## Requisitos

- Python 3.10 o superior
- MySQL 8.0.16 o superior (necesario para que se apliquen las restricciones CHECK)
- Las dependencias de `requirements.txt` (entre ellas `matplotlib`, `mysql-connector-python` y `python-dotenv`)

## Instalación y ejecución

1. Clonar el repositorio y entrar a la carpeta del proyecto.
2. Crear la base de datos: abrir `schema.sql` en MySQL Workbench y ejecutarlo (o `mysql -u root -p < schema.sql`).
3. Crear el usuario de la aplicación (como `root`, con la contraseña que prefieras). Solo necesita leer e insertar:
   ```sql
   CREATE USER 'gestor_app'@'localhost' IDENTIFIED BY 'tu_contraseña';
   GRANT SELECT, INSERT ON gestor_financiero.* TO 'gestor_app'@'localhost';
   ```
4. Crear el archivo `.env` copiando `.env.example` y escribir la contraseña del paso anterior en `DB_PASSWORD`, entre comillas simples. Este archivo nunca se sube a Git.
5. Crear el entorno virtual: `python -m venv .venv`
6. Activarlo:
   - Windows: `.venv\Scripts\activate`
   - macOS / Linux: `source .venv/bin/activate`
7. Instalar dependencias: `pip install -r requirements.txt`
8. Ejecutar la aplicación: `python main.py`

---

## Solución de problemas

| Mensaje | Causa probable |
|---|---|
| `Can't open named pipe` | La aplicación no encuentra el `.env` o `DB_HOST` está vacío. Verifica que el archivo se llame exactamente `.env` y esté junto a `main.py`. |
| `Access denied for user` (1045) | El usuario o la contraseña del `.env` no coinciden con los creados en MySQL (paso 3). |
| `Unknown database 'gestor_financiero'` | Falta ejecutar `schema.sql`. |
| `Falta configurar en el archivo .env` | Alguna de las cuatro variables está vacía o ausente. |

---

## Estructura del proyecto

```
├── transaction.py       # Modelo de datos (dataclass inmutable) y normalización
├── repository.py        # Persistencia en MySQL
├── finance_service.py   # Lógica de negocio y métricas
├── app.py               # Interfaz gráfica (tkinter)
├── main.py              # Punto de entrada
├── formato.py           # Formato de montos
├── resumen.py           # Resumen por consola
├── schema.sql           # Script para crear la base de datos
├── .env.example         # Plantilla de variables de entorno
├── requirements.txt
└── .gitignore
```

---

## Modelo de datos

Dos tablas relacionadas: una categoría puede tener muchas transacciones (1:N).

| Tabla | Columnas principales |
|---|---|
| `categoria` | `idcategoria` (PK, autoincremental), `nombre` (único) |
| `transaccion` | `idtransaccion` (PK, autoincremental), `tipo` (`Ingreso` / `Gasto`), `monto` (`DECIMAL(12,2)`), `fecha` (`DATETIME`), `idcategoria` (FK) |

Restricciones de integridad en la base de datos: `monto > 0` y nombre de categoría no vacío (`CHECK`), nombre de categoría único (`UNIQUE`) y clave foránea de `transaccion` hacia `categoria`.

---

## Arquitectura

**Domain** — `Transaccion` es un `@dataclass(frozen=True)` que valida y normaliza en `__post_init__`: el monto se convierte a `Decimal` redondeado a centavos y la categoría se guarda sin espacios sobrantes y en minúscula. Sin dependencias externas.

**Services** — `FinanceService` calcula métricas con actualización incremental O(1) y delega la persistencia al repositorio.

**Persistence** — `TransactionRepository` es la única capa que conoce MySQL: lee el historial y agrega transacciones.

**UI** — `AppFinanzas` construye la interfaz y delega toda la lógica al servicio.

---

## Decisiones de diseño

- **Montos exactos de punta a punta.** `Decimal` en Python (dominio, servicio y lectura de la interfaz) y `DECIMAL(12,2)` en MySQL, en lugar de `float`, para evitar errores de redondeo binario (por ejemplo, 0.1 + 0.2). Los montos se redondean a centavos al crear la transacción y se rechazan los que no caben en la columna.
- **Reglas de integridad en la base, no solo en Python.** Los `CHECK` y el `UNIQUE` protegen los datos aunque otro programa escriba en la misma base.
- **Escritura atómica.** Al registrar una transacción, la categoría y la transacción se guardan en una sola operación: si algo falla, se deshace todo (`rollback`).
- **Primero se guarda, después se actualiza la pantalla.** Si MySQL falla, la interfaz no muestra un movimiento que no existe.
- **Credenciales fuera del código.** La conexión se configura con variables de entorno (`.env`), que están en `.gitignore`.
- **Normalización en la capa de dominio.** Cualquier camino que cree una transacción pasa por la misma regla.
- **Cambio de persistencia sin tocar la interfaz.** El proyecto empezó guardando en un archivo JSON y se migró a MySQL; como la lógica de negocio solo conoce al repositorio, la interfaz no requirió cambios de lógica.

---

## Mejoras pendientes

- Agregar pruebas automatizadas (por ejemplo con `pytest`), empezando por `Transaccion` y `FinanceService`, y después por el repositorio de MySQL.

---

## Tecnologías

- Python 3.10+
- tkinter (interfaz gráfica)
- Matplotlib (gráficos de dona)
- MySQL 8 con `mysql-connector-python`
- `python-dotenv` (variables de entorno)
