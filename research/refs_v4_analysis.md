# P02 · Análisis de las 2 grabaciones de referencia (28/12/2026)

**Fuente:** dos grabaciones de pantalla de TikTok del dueño, de 210 s y 217 s (444×960 a 60 fps).
- Se analizaron en local y no se suben al repo: son vídeos de terceros.
- Solo se guardan aquí las conclusiones y medidas.
- **Método:**
  - detección de cortes con ffmpeg (escena > 0.25);
  - tempo con librosa (onset → tempo), sonoridad RMS y brillo espectral;
  - 4 hojas de contacto (1 fotograma cada 3 s) y 5 tiras de detalle por cuenta.
- **Aviso:** al ser grabaciones de pantalla con scroll, las medidas de corte son aproximadas (±1 fotograma, y el scroll añade falsos cortes).

## 1. Medidas por cuenta
| Cuenta (seguidores TikTok verificados 28/12) | Contenido visto | Tempo música | Plano medio | Brillo audio |
|---|---|---|---|---|
| Luxe.chronicles (580 K) | Noche: G-Wagon con luces, Porsche GT, yate al atardecer, jet sobre nubes, Lamborghini | ~136 BPM (o 68 half-time) | **0,60 s**, 1 corte por beat | medio |
| Jamesology | Alpes: jet en nieve, helipuerto, lámpara de araña, The Alpina Gstaad, Lago de Como | 112-144 | **0,43-0,63 s** | oscuro (942 Hz en Como) |
| BillionaireMeex | Range Rover nocturno, jet + McLaren, terraza al atardecer, fajos de billetes, McLaren en carretera | ~136 | **0,83 s** | medio-brillante |
| Arvelor | Rolls-Royce de noche, Lamborghini, helicóptero, LaFerrari, jet sobre nubes, lancha Riva **POV con reloj** | ~112 | **0,43 s** | medio |
| 7Luxury_ (606 K) | Maybach de noche: parrilla, luz ambiente azul y morada, pilotos rojos, sin gente | ~99 (tomas largas) | 3-5 s (ritmo lento) | medio |
| Momentum.app | Tipografía: "WIN" → "WIN." sobre grano → "BORN TO WIN." | ~129 | **0,33 s** | medio |
| Focus | Discurso con subtítulos (Brian Tracy, "Ser disciplinado") | — | tomas largas | voz |
| Cryothum (134 K) | Animación minimalista blanco/negro: figura, escalera, "$485,367", nota "D", marcador "22 / 04", laberinto | ~129 | 0,35 s dentro de una toma continua | brillante (UI) |
| Noctrenze / Successify / MillionaireMotivation | Corredor de noche, bosque oscuro, retrovisor, reloj AP, fajos, "Winning is the only option" | 136-152 | 0,7-1,2 s | **muy oscuro (719 Hz)** |
| UGC "courchevel is calling…", "Richest ski resort in Switzerland" | Comida en terraza de nieve, hotel alpino, coches de lujo en nieve, helicóptero, spa | ~123-129 | 0,5-1,3 s | brillante |

Seguidores: Luxe.chronicles 580,3 K · 7luxury_ 605,8 K · cryothum 134 K. Las demás cuentas no tienen un handle verificable sin login.
Likes visibles en pantalla: Arvelor 350 K · Cryothum 520 K · Momentum.app 486 K · Noctrenze 1,2 M · Focus 1,2 M.

## 2. Técnicas comunes (lo que hay que hacer)
1. **Primer fotograma ya es "el momento".** Ninguna abre con paisaje vacío.
   - Abren con faros encendidos de noche, un jet sobre nubes, una mano en el volante con reloj o una palabra enorme.
2. **Montaje al beat.**
   - Lujo: 1 plano por beat (0,4-0,85 s) durante todo el clip.
   - "Dark/automoción" (7Luxury): lo contrario, tomas lentas de 3-5 s con luz ambiente.
   - Son dos registros, no uno.
3. **POV y manos.**
   - Arvelor (mano en el volante de la Riva con reloj), Liam Gallagher (cinta, garaje, vestirse), "courchevel" (mesa con copas desde el asiento).
   - Sentir que tú estás ahí.
4. **Paleta.**
   - Dark luxury: negros profundos, luces prácticas (faros, ambiente, ciudad), contraste alto, saturación baja salvo un acento (rojo pilotos / azul ambiente).
   - Experiencias: blanco nieve muy luminoso, cielo azul, piel cálida.
   - Dream: atardecer naranja-teal.
5. **Texto.**
   - (a) Arvelor/Jamesology: versalitas pequeñas, muy espaciadas, centro de pantalla, 2-4 palabras por línea, frase completada a lo largo del vídeo ("MAYBE NOT TODAY" → "NEXT MONTH" → "TRUE" → "PROMISE").
   - (b) UGC: minúsculas con puntos suspensivos ("…is calling…").
   - (c) Motivación: una palabra gigante, sans negra o serif condensada ("WIN.").
   - (d) Cryothum: UI minimalista con números.
   - Nunca párrafos.
6. **Duración.**
   - 7-15 s en lujo (bucle: el final enlaza con el principio).
   - 15-30 s en motivación (historia).
7. **Música.**
   - Lujo: house melódico/deep house a 120-128, temas "slowed + reverb" (graves profundos, voz lejana), drill/phonk lento.
   - Motivación: piano + cuerdas cinematográficas, golpes graves, o discurso.
   - Todos usan pistas comerciales del catálogo de TikTok. **Nosotros no**: música original con el mismo *ambiente* (tempo, densidad, timbre), nunca melodías ni samples suyos.
8. **Emoción.**
   - Lujo: anhelo tranquilo ("algún día").
   - Experiencias: invitación ("te está llamando").
   - Motivación: tensión → orgullo.
   - Exclusividad por **acceso** (helipuerto, mesa en pista, garaje privado), no por enseñar logos.

## 3. Lo que NO copiamos
- Ningún clip, frase, pista ni plantilla suya.
- Sus frases ("MAYBE NOT TODAY…", "WIN.", "courchevel is calling") solo sirven como **patrón** de longitud y estructura. Las nuestras son originales.
- Muchas de estas cuentas son recopilaciones de metraje ajeno. Nuestra diferencia: metraje con licencia comercial verificada, música propia, grafismo propio y una firma visual reconocible.
- No nombramos un lugar (Courchevel, Gstaad, Mónaco) si el metraje no lo muestra realmente (regla P02-004).

## 4. Traducción a nuestras 4 líneas
| Línea | % | Registro de referencia | Ritmo | Look | Texto | Música |
|---|---|---|---|---|---|---|
| Dark Luxury | 35 % | Luxe.chronicles + 7Luxury | 1 plano/beat en la entrada, tomas lentas de detalle | noir: negros, luces prácticas, un acento de color | versalitas espaciadas, frase en 3 partes | dark deep house ~118, sub, piano con reverb |
| Luxury Experiences | 30 % | Jamesology Alpes + UGC courchevel | 0,5-0,7 s | alpino luminoso cálido | minúsculas con "…" | après-ski house 124, vocal chops |
| Dream Lifestyle | 20 % | Arvelor (POV Riva) + BillionaireMeex | 0,5-0,9 s | atardecer teal-naranja | versalitas, 3 golpes | melodic/afro house 120 |
| Winning Mentality | 15 % | Cryothum + Momentum | historia gráfica continua + palabra final | B/N + un acento dorado | UI con números + una palabra | cinematográfico: pulso, piano, golpes |
