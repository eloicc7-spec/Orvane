# LAB REPORT V8 — seis pilotos (30-12-2026)
Brief literal: `docs/briefs/V8_brief.md`. Montajes: `scripts/v8/`. Referencias: `research/refs_v8_analysis.md`. Fuentes: `research/sources_v8.md`. Identidad: `research/identity_v8.md`. Herramientas: `research/tools_v8.md`.
Prueba privada: vistas previas con marca de agua, sin licencia. Sin música. 0 USD. Nada publicado.

| Piloto | Dura | Planos | Emoción | Cómo cumple la dirección |
|---|---|---|---|---|
| A THE DREAM | 18,6 s | 14 | deseo | El espectador entra en la mansión detrás del coche; mar, ciudad, nieve, avión y casa de noche. Cambia de escenario en cada corte. Frase: «Todo esto fue antes una idea.» |
| B NO RISK, NO RICH | 17,5 s | 14 | valor | El dinero está dentro de las letras y la cámara las atraviesa. Alguien camina solo de noche → ráfaga. Cierre: «Arriesga tu comodidad», no tu dinero. |
| C FREEDOM | 21,6 s | 7 | aire | Caballo, vela, salto y zambullida, nado, montaña, dunas, nubes. Cuerpos en movimiento, no objetos. |
| D DISCIPLINE | 18 s | 5 | voluntad | 3D propio. Mar negro sin camino. La Motivación corre con una bengala y sus piedras se hunden; la Disciplina levanta una piedra por paso y quedan encendidas. |
| E MENTALITY | 33 s | 15 | verdad | Guion propio y voz grave en español. Blanco y negro en banda estrecha; en «Tú sí» la imagen se abre y el color entra con la cerilla. |
| F QUIET LUXURY | 16,5 s | 4 | calma | Madera sobre agua, villa en el lago, corazón de un reloj, una copa al anochecer. Agua y viento. |

## Revisión y rehechos
- Descartados por parecer banco de imágenes o por falta de calidad: correa de reloj, dados, garaje al aire libre, castillo con jardín y obra a pleno sol en plano general.
- Descartadas todas las vistas previas de 360p.
- A: se cambiaron dos clips que ya salieron en V6 (lo detectó `tools/check_v8.py`), se añadió un G-Class y se movió la frase al cielo.
- B: el título de apertura salió demasiado oscuro; rehecho. Se evitó una matrícula legible.
- C y F: la frase tapaba el sol y a la persona; recolocadas. Verdes y azules, más contenidos.

## Qué falta (sin rellenar)
1. **Garaje privado con varios superdeportivos, interior y de noche:** no hay ninguno bueno en Storyblocks; el mejor resultado es una cochera exterior.
2. **G-Class de noche en ciudad:** solo hay tomas de día; se usó una en nieve.
3. **Mansión moderna de noche con movimiento de cámara amplio:** una sola toma válida, casi estática.
4. **Persona masculina de espaldas en un entorno de lujo, sin pose de anuncio:** muy escaso.
5. **Dados o ruleta en 1080p sobre fondo oscuro.**
Vías: Artgrid, Filmsupply o un rodaje propio. Todas exigen presupuesto y autorización del propietario.

## Límites honestos
- La marca de agua se ve en A, B, C, E y F; solo desaparece con licencia.
- La voz de E es sintética y debe avisarse.
- Las «emociones» son intención creativa, no datos de audiencia.
- La licencia del modelo de voz debe confirmarse antes de publicar.

## Control técnico (final)
Seis másteres 1080×1920, píxel 1:1, sin tramos negros de más de 0,4 s. 54 clips de archivo, 0 repetidos entre pilotos y 0 repetidos de V2–V7. A y B, en silencio; C, D y F, ambiente natural; E, voz (≈ −14 LUFS). Locución transcrita automáticamente: coincide con el guion. Carrusel de dos imágenes con 3D propio, sin marca de agua.
