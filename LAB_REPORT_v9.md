# ORVANE V9 · Informe

Cinco pilotos mudos, 1080×1920. Material de prueba **con marca de agua**, sin licencia. 0 USD. Nada publicado. Identidad abierta: nada se fusiona ni pasa a producción.

## Qué cambia respecto a V8
| V8 | V9 |
|---|---|
| Planos bonitos de archivo, ordenados | Cada plano tiene que tener dueño: alguien conduce, llega, salta, celebra |
| Un objeto aislado | Dos cosas valiosas en el mismo plano siempre que existe |
| Zoom digital para dar energía | Movimiento real dentro del plano; deriva mínima solo en las fotos |
| Texto que entra y sale | Una frase inmóvil mientras cambia el mundo detrás |
| Voz sintética | Ninguna voz |

## Los pilotos
| | Duración | Planos | Idea de montaje | BPM | Primer fotograma |
|---|---|---|---|---|---|
| **A · NO RISK, NO RICH** | 13,0 s | 27 fotos | Una frase fija. 0,50 s → 0,25 s por imagen y parada larga en el superyate de frente | 120 | Superdeportivo naranja a un palmo |
| **B · THE LIFE I WANT** | 19,6 s | 28 vídeos | Categoría distinta en cada corte, escala creciente, un tiempo y medio de negro y cierre: «STARTS TODAY.» | 138 | Superdeportivo de frente lanzado hacia cámara |
| **C · FREEDOM IS THE GOAL** | 19,3 s | 13 vídeos | Planos largos y personas viviendo algo irrepetible. «MONEY WAS NEVER THE GOAL. / FREEDOM IS.» | 112 | Salto desde un avión sobre las nubes |
| **D · DISCIPLINE** | 19,0 s | 7 (3D) | Una gota de oro al día sobre una piedra. 99 días no pasa nada; el 100 se agrieta; el 365 se abre y sale quien estaba dentro | — | La gota cayendo |
| **E · REMEMBER WHY YOU STARTED** | 19,6 s | 20 | Esfuerzo frío y solo → negro → descarga de fotos → la vida. La silueta en la niebla y la silueta en la escalera dorada son la misma composición | 110 | Rostro que se levanta y mira |

## Rejilla rítmica ajustable
Cada corte está escrito en **tiempos musicales**, no en segundos. Al elegir la canción:

`python tools/edit9.py scripts/v9/V9_B_the_life_i_want.json --bpm 128 --offset 0.35`

`--bpm` estira todos los cortes y los textos; `--offset` coloca el primer golpe donde empieza el compás. Tu lista de canciones sigue siendo solo referencia: no se ha descargado ni imitado ninguna.

## Control de calidad
- Puntuación de los 88 planos con tus seis criterios: `research/shots_v9_scores.md`. Es una valoración mía, a ojo.
- Planos retirados tras ver el borrador: billete ilegible, interior de yate con televisor, segundo coche verde idéntico, todoterrenos comunes en la nieve, fuegos artificiales con árboles azules, brindis tapado por los brazos, salón gris, carretera a cámara demasiado oscura.
- Ningún clip se repite dentro de V9 ni viene de V2–V8 (`tools/check_v9.py`).

## Lo que todavía no me convence
1. **Mansiones**: las del banco son clásicas y de anuncio inmobiliario. Necesito las imágenes 04 y 05.
2. **Garaje privado, convoy nocturno y après-ski**: no hay planos legítimos a la altura. Imágenes 01, 02 y 07.
3. **Pareja antes/después de E**: funciona, pero con la misma persona en la misma composición (05 y 06) será mucho más fuerte.
4. **A** usa fotogramas de vídeo como fotografías. Con fotografías reales o las de ChatGPT ganará nitidez.
5. En **B** se repiten marcas de coche con distintos planos: el banco tiene pocos superdeportivos rodados en movimiento.

Lista completa: `docs/chatgpt_images_v9.md` (18 imágenes, 8 prioritarias).
