# Cartera Demo — software de gestión de cartera y crédito

Copia de **demostración** del software de gestión de cartera, con la misma estructura y módulos que la versión en producción, pero con **datos 100 % ficticios**. Ningún cliente, NIT, valor, usuario, gestión o recibo corresponde a información real.

## Módulos

Resumen · Edades de cartera · Gestión de cobro (bandeja, compromisos, novedades, liquidador de pronto pago, campañas, correos automáticos) · Agente virtual (plan del día, reglas, voz y mensajes, plan semanal de analistas) · Recaudo y cupos (proyección semanal, metas por gestor, pagos y recibos, estados de cuenta) · Solicitudes de cupo · Análisis de cupos y estudios de crédito · Provisiones · Centrales de riesgo · Reportes · Histórico y variaciones · Conectores · Usuarios y perfiles.

## Estructura

| Ruta | Contenido |
|---|---|
| `index.html` | Página principal: estilos, estructura y arranque (verifica acceso, descifra los datos y carga `app.js`). |
| `app.js` | Toda la lógica de la aplicación. |
| `lib/` | Librerías de terceros: jsPDF, AutoTable, PDF.js y SheetJS. |
| `enc/` | Datos ficticios cifrados con AES-GCM (cartera, histórico de cortes, recaudo, pagos, ventas y riesgo). |
| `seed/` | Documentos iniciales de la base de datos: usuarios y perfiles de prueba, llave de cifrado de la demo, proyecciones de noviembre y diciembre y gestiones de ejemplo. |
| `herramientas/` | `demo_gen.py` genera los datos ficticios; `cifra.py` cifra y descifra los archivos de `enc/`. |

## Cómo se ejecuta

La aplicación está hecha para correr como **artefacto de Claude** (claude.ai). Usa capacidades que el entorno de Claude le entrega a la página:

- `db`: base de datos de configuración, gestiones, metas, estudios y recibos (la llave de cifrado vive en `config/llave`).
- `user`: identifica al propietario; solo él abre la aplicación.
- `sample`: asistente virtual con IA.
- `assets`, `downloads`, `tts`: adjuntos, descargas y voz.

Por eso, abrir `index.html` directamente en un navegador o publicarlo en un hosting estático (GitHub Pages, Vercel) muestra la pantalla de acceso: faltan la base de datos y el inicio de sesión. Para llevarlo a un hosting propio hay que reemplazar esas capacidades por servicios equivalentes (base de datos, autenticación y API de IA).

### Publicar como artefacto de Claude

1. Publicar `index.html` con los archivos `app.js`, `lib/*` y `enc/*`, declarando las capacidades `db`, `user`, `assets`, `downloads`, `sample` y `tts`.
2. Cargar en la base de datos los documentos de `seed/` (por ejemplo, `seed/config_llave.json` en `config/llave` y `seed/config_acceso.json` en `config/acceso`).

### Regenerar los datos ficticios

```bash
python3 herramientas/demo_gen.py salida seed/config_acceso.json
python3 herramientas/cifra.py enc seed/config_llave.json salida/datos.js enc/datos.json
```

## Seguridad

- Repositorio **privado**: el código es propiedad de la empresa.
- Los datos de producción y la llave de producción no están en este repositorio y no deben agregarse.
- La llave incluida en `seed/` solo abre los datos ficticios de la demo.
- En la demo están desactivados el envío de correos (Microsoft 365), el portal de clientes y el WhatsApp de cartera.
