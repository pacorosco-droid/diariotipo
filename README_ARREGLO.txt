ARREGLO AÑADIDO

- Se ha añadido un control nuevo en la app: Ajuste vertical.
- Si la fuente sale baja o fuera de la caja, usa valores negativos: -80, -120, -180, etc.
- El valor se guarda dentro del JSON del proyecto.
- Al generar la fuente, app.py aplica ese desplazamiento directamente al SVG antes de pasarlo a nanoemoji.

USO RECOMENDADO

1. Abre la app como siempre con ABRIR_APP_WINDOWS.bat o ABRIR_APP_MAC.command.
2. Carga tus SVG.
3. Baja el control Ajuste vertical a -100 aproximadamente.
4. Genera la fuente.
5. Si aún queda baja, prueba -160 o -220.

NOTA

No abras index.html directamente si quieres compilar fuentes. Hay que abrir la app con los archivos .bat o .command.
