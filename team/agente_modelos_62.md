# Migración de modelos a GPT 6.2

## Identidad y autorización

Codex, responsable de la configuración de proveedores. El usuario delegó la creación y elección del archivo de equipo el 21 de noviembre de 2026.

## Tarea y alcance

Actualizar los modelos de la API y de Codex en el entorno local, las plantillas de despliegue, la demo, la reconstrucción 3D y los benchmarks. Dos subagentes GPT 6.2 Sol con razonamiento medio revisaron las rutas de ejecución y evaluación.

## Implementación

La aplicación usa GPT 6.2 Sol como proponente y GPT 6.2 Astra como revisor. Los benchmarks general y Plank conservan la familia Sol en ambas fases. Docker Compose transmite el modelo de revisión configurado al contenedor. La evaluación de despiece admite la lectura de capturas previas con su modelo original y exige Astra 6.2 al congelar una captura nueva.

## Verificación local

Con el intérprete de .venv, se ejecutaron estos grupos con python -m pytest -q.

| Archivos de prueba | Resultado |
| --- | --- |
| backend/tests/test_agent_runtime.py, backend/tests/test_audit_autonomous.py, tests/test_run_plank_corpus.py, tests/test_reconstruction3d.py | 30 pasaron |
| tests/test_codex_subscription_provider.py, tests/test_run_general_benchmark.py | 19 pasaron |
| tests/test_complex_cutlist_evaluation.py, tests/test_complex_cutlist_capture.py | 34 pasaron |

También se comprobaron los identificadores en el entorno local, las plantillas y Compose. Las pruebas de transporte simulan la API y Codex. El cambio se entrega en el checkout local.

## Ampliación a láminas mecánicas

El 21 de noviembre de 2026 el usuario amplió el encargo a aeronaves y motores. El visor local permite seleccionar una página de un PDF y obtener con la suscripción de Codex su tipo, resumen, elementos visibles, datos legibles y limitaciones. Las consultas visuales se ejecutan sin clave de API. La funcionalidad se incorporó al selector de páginas, al cliente HTTP y al backend de ingesta.

Se verificó la carga de ambos PDF y la lectura de las 11 páginas solicitadas mediante el endpoint de la app. La prueba de navegador cubrió la selección, lectura y cambio de página. Un esquema sintético de motor eléctrico sirvió para comprobar la identificación del estator, rotor y eje. Pasaron 14 pruebas de backend seleccionadas y 273 del frontend. Las respuestas de las láminas privadas se guardaron localmente en .runtime/aerospace-review.

## Ejecución del reconstructor y el despiece con Codex

Se añadió el transporte local codex-subscription para los flujos de propuesta, revisión, montaje y reconstrucción. Se ejecutaron las 11 páginas a través de la API HTTP de la aplicación local. Diez produjeron geometría de estudio y una se abstuvo. La carpeta Resultados Vexplorer - helicoptero del workspace contiene el ZIP verificado, el índice y la vista conjunta. Los modelos OBJ conservan las cajas y las coordenadas relativas de las propuestas. El GLB métrico es la envolvente de gálibo de la página 2 de Flexible Line. El flujo general produjo paquetes incompletos en las páginas documentadas en estado-revisiones.csv. Los demás trabajos quedaron registrados con sus errores de validación o de tiempo. Pasaron 47 pruebas seleccionadas del flujo y se confirmó la disponibilidad HTTP del visor tras el reinicio local con Codex.
