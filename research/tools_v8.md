# Herramientas gratuitas — investigación V8 (30-12-2026)
Coste 0. «Probada» = usada en los pilotos V8. «No probada» = solo documentación consultada.

| Necesidad | Herramienta | Licencia / uso comercial | Estado |
|---|---|---|---|
| Animación 3D | **Blender (bpy + Cycles)** | GPL; lo que se crea es del autor | **Probada**: piloto D completo, sin GPU (≈20–40 s por fotograma) |
| Montaje, etalonaje, máscaras | **editor propio `tools/edit8.py`** (OpenCV + FFmpeg) | código propio | **Probada** |
| Tipografía animada | **motor propio** (palabra a palabra con la voz; título-máscara que se atraviesa) | fuentes OFL | **Probada** |
| Voz en español | **Supertonic 3** (vía sherpa-onnx), voz 7 de 10, ≈89 Hz | la copia descargada incluye licencia MIT; la ficha original del modelo hablaba de OpenRAIL-M con obligación de avisar de que es sintética → **avisar siempre** y confirmar antes de publicar | **Probada**: piloto E |
| Comprobar la locución | **Whisper small** (sherpa-onnx) | MIT | **Probada** |
| Selección de planos | buscador propio + tiras de 7 fotogramas + exclusión por ID (`check_v8.py`) | código propio | **Probada** |
| Detección de cortes | PySceneDetect | BSD-3 | No probada: basta con FFmpeg |
| Gráficos en movimiento | Remotion | gratis para particulares y equipos de hasta 3 personas, también con fines comerciales | No probada: el motor propio cubre lo necesario |
| Etalonaje manual | DaVinci Resolve (gratis) | uso comercial aceptado por el fabricante en su foro; exporta hasta 4K60 | No probada: requiere un ordenador con pantalla |
| Escenas generadas | Wan 2.2 TI2V-5B | Apache-2.0 | No probada: necesita GPU (≈8 GB de vídeo o más), este entorno no tiene |

**Conclusión:** el salto de calidad no depende de comprar un programa. Depende de (1) originales sin marca de agua, (2) selección manual de planos y (3) GPU si algún día se quieren escenas generadas.

Fuentes: [Remotion](https://www.remotion.dev/docs/license/faq) · [Wan 2.2](https://docs.comfy.org/tutorials/video/wan/wan2_2) · [PySceneDetect](https://scenedetect.com/copyright) · [Resolve, foro oficial](https://forum.blackmagicdesign.com/viewtopic.php?p=405106) · [TechRadar, Resolve 21](https://techradar.com/pro/software-services/davinci-resolve-21-2026-video-editing-software-review)
