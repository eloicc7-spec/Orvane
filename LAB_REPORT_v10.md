# ORVANE V10 · Informe

**Coste: 0 USD. Nada publicado, licenciado ni descargado sin marca de agua.** Los pilotos son pruebas privadas y mudas.

## Entregado antes de los pilotos
- Equivalencias visuales (PDF privado, 26 referencias: 18 con metraje de uso comercial y 8 por crear).
- `docs/presupuesto_v10.md` · `docs/chatgpt_images_v10.md` · `research/refs_v10.md`.

## Hallazgo que cambia el plan
Storyblocks marca como **editoriales** sus Bugatti Chiron, los Ferrari ante el casino y muchos coches grabados ante hoteles. Una marca no puede usarlos. `tools/sb_rights.py` lee ese dato clip a clip.
- V10: 84 clips distintos, todos con uso comercial y ninguno usado antes.
- V9: 11 clips son editoriales (A 6, B 2, C 1, E 2) y 3 siguen sin comprobar. **Los pilotos V9 no se pueden publicar tal como están.**
- V2–V8 no se han revisado con esta herramienta.

## Pilotos
| | Duración | Idea | Estructura | Texto |
|---|---|---|---|---|
| **A · After Midnight** | 15,0 s, 29 planos | Arranque, velocidad y acumulación | Un Ferrari rodeado en una sola toma, arranque del motor, cortes de 0,43–0,86 s, ráfaga de 0,21 s y yate sostenido | Ninguno |
| **B · Nadie te lo va a regalar** | 10,4 s, 23 fotos | La frase no se mueve; las fotos **frenan** | 0,2 → 0,4 → 0,8 → 2,4 s, al revés que V9-A | Una frase |
| **C · Un día sin hora** | 24,7 s, 11 planos | Poder estar en cualquier sitio | De la carretera al sol bajo a la noche y a una mañana sobre el lago; planos de 1,3–3,3 s | Ninguno |
| **D · Disciplina** | 19,0 s | Una gota de oro al día sobre la piedra negra: día 1, día 100, día 365 | Una escena 3D original; la piedra se rompe y aparece una figura con grietas de oro | Contador y cierre |
| **E · Esto no lo ve nadie** | 22,2 s, 22 planos | Esfuerzo y recompensa con la misma forma | Despertador a las 5:00, esfuerzo en blanco y negro, negro, tres pares que riman, recompensa en color y silencio | Tres rótulos |

## Lectura crítica
Es mi criterio sobre los fotogramas; no hay datos de audiencia y no puedo juzgar el sonido.
- **A** es el más cercano a las referencias por luz y ritmo. Le faltan planos con dos símbolos a la vez (coche y jet, colección y casa): el banco no los tiene.
- **B** depende de la calidad de cada foto. Es donde antes se notarán las imágenes de ChatGPT.
- **C** es bonito, pero solo hay una persona. Le falta vida compartida; lo cubren las imágenes 05, 07 y 14.
- **D** se inició en V9 y no llegó a entregarse. Es la misma animación, terminada; no una idea nueva. Defecto conocido: hacia el segundo 6 asoma un instante una placa de luz en la esquina inferior derecha; corregirlo exige volver a renderizar ese tramo.
- **E** tiene la idea más clara. El siguiente paso es la pareja 08: el mismo hombre en el mismo sitio, antes y después.
- La marca de agua y los 480–720p siguen bajando la percepción de calidad en todos.
