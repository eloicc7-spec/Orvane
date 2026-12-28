# Project 02 · Lab V4 (28/12/2026) — 4 pilotos a partir de las grabaciones de referencia. 0 USD, nada publicado

## 1. Qué cambia respecto a V3
- **Dirección:** de "lujo luminoso de verano" a una marca con 4 líneas, cada una con su propio look, y no un único filtro para todo:
  - Dark Luxury 35 %
  - Luxury Experiences 30 %
  - Dream Lifestyle 20 %
  - Winning Mentality 15 %
- **Análisis de referencias:** las 2 grabaciones del dueño se midieron:
  - cortes, tempo, sonoridad y brillo;
  - 4 hojas de contacto y 5 tiras de detalle.
  - Ver `research/refs_v4_analysis.md` y `research/refs_v4_measures.txt`.
- **Editor nuevo `tools/edit4.py`:**
  - EDL a mano, plano a plano: in-point, beats, movimiento, encuadre, flash o punch en el corte;
  - cortes exactos al fotograma sobre la rejilla de la música;
  - 4 looks (noir, alpine, dream, mono) con igualación de exposición por plano, grano y viñeta;
  - 4 estilos de texto sacados de las referencias:
    - versalitas espaciadas tipo Arvelor;
    - minúsculas serif con "…" tipo UGC Courchevel;
    - palabra gigante tipo Momentum;
    - etiqueta dorada.
  - Sustituye la selección CLIP de V3: el modelo de Hugging Face devolvió 429 y, para este nivel de calidad, elegir cada plano a ojo es mejor.
- **Grafismo propio `tools/gfx4.py`:**
  - historias minimalistas blanco/negro con un acento dorado (despertador 05:00, contador DAY 1 → 365, escalera con caída "-2", foco en la cima);
  - dibujado en código, sin plantillas;
  - es la respuesta a la técnica de Cryothum, sin copiarla.
- **Música:**
  - `house3.py` con 2 estilos nuevos: **noir** (dark deep house a 116 BPM, pads filtrados, piano escaso, sub profundo) y **dream** (melodic/afro house a 120);
  - `tools/score4.py` nuevo: partitura cinematográfica a 90 BPM con motivo de piano original en re menor, tic-tac, latido, braams, riser, impacto y cola limpia para la palabra final;
  - percusión con muestras **CC0** reverificadas página a página.
- **Datos fuera del checkout de ViceCrypta:**
  - los medios están ahora en `/home/user/p02data`, antes en `/home/user/Vicecrypta-/projects/p02`, que las tareas programadas de ViceCrypta pueden tocar al hacer checkout;
  - `tools/refetch.py` reconstruye la caché local solo desde `licenses.tsv`, reverificando cada licencia.

## 2. Pilotos
Todos son originales: montaje, música y textos propios; metraje Mixkit con licencia Free verificada en su página.

| ID | Línea | Duración | Música | Look | Primer fotograma | Textos |
|---|---|---|---|---|---|---|
| P1_dark_luxury "After Hours" | Dark Luxury | 16,6 s | noir 116 BPM | negro profundo, luces prácticas, acento rojo/azul | destello de faro en garaje oscuro | THEY SAW THE CAR. / NOT THE NIGHTS / THAT PAID FOR IT. · AFTER HOURS |
| P2_luxury_experiences "Alpine Season" | Experiences | 17,1 s | après house 126 | alpino luminoso | snowboarder sobre un mar de nubes | first lift at nine… / the whole day up here… / dinner in monaco… / same time next week? |
| P3_dream_lifestyle "Offline" | Dream | 18,0 s | dream house 120 | teal-naranja | **POV: tu mano en el timón** | NO ALARM. / NO MEETINGS. / JUST THE SEA. · OFFLINE |
| P4_winning_mentality "Day One" | Winning | 24,7 s | partitura 90 BPM | mono + oro | despertador 05:00 en oro, sonando | NOBODY CLAPS FOR DAY ONE. / OR DAY FORTY-SEVEN. / YOU SHOW UP ANYWAY. / THEN ONE DAY / THEY CALL IT LUCK. / **EARNED.** |

- **Estructuras:**
  - P1: gancho → 3 líneas de frase → drop de 16 planos de 1 beat → cierre lento en el coche.
  - P2: un día de viaje (subida, cumbre, après, avión, cena en Mónaco, fiesta).
  - P3: un día offline (mar de día → atardecer → superyate iluminado de noche).
  - P4: historia en 5 actos (despertar · repetición sin público · caída "-2" · subida · palabra final).
- **POV real:**
  - P3 timón y ala de avión;
  - P2 cabina del teleférico y ventanilla del avión;
  - P1 conducción nocturna desde el asiento y manos con reloj.
- **Honestidad:**
  - "monaco" solo aparece sobre un plano que es el Casino de Monte-Carlo; así lo titula la propia fuente.
  - No se nombra ningún otro lugar.
  - Las marcas visibles (coches) son fondo, nunca un supuesto patrocinio (P02-004).

## 3. Licencias y límites encontrados
- Mixkit marcó como **Restricted** (solo uso personal) 54 de los ~127 clips candidatos comprobados, y quedaron fuera automáticamente. Entre ellos:
  - casi todos los yates navegando, helicópteros y jets privados;
  - "driving fast at night", máquina de contar dinero, chalets y telesillas.
- Mixkit aplicó rate limit (HTTP 429); se bajó el ritmo a 8 s entre peticiones.
- Pexels y Pixabay bloquean el acceso sin una clave de API de una cuenta del dueño. Coverr no está permitido en la red de este entorno.
  - Ver `research/sources_v4.md`: opciones gratuitas, de pago (no contratadas) y rodaje propio en POV.

## 4. Autocrítica (antes de medir en plataforma)
- **Lo mejor:**
  - P1 (coherencia noir, ritmo, frase en 3 golpes);
  - P4 (historia clara y original, cierre "EARNED." con impacto).
- **Lo más débil:** P2 y P3 dependen de stock genérico.
  - Hay mucha gente de fiesta "de catálogo" y algunos planos aéreos con el sujeto pequeño.
  - El salto real de exclusividad (Courchevel, superyates con gente, garajes privados) exige metraje con permiso o rodaje propio.
- **Música:** suficiente para pilotos, pero la percusión sale de previews MP3 de Freesound; pendiente subir a sintetizadores mejores (Surge XT).
- **Sin nombre de marca dentro de los vídeos:** el nombre sigue pendiente de decisión del dueño (ORVANE / HAUTVAL / Azurelle).
  - La firma común es: versalitas espaciadas, oro #D6B26A y cierre de serie (AFTER HOURS / OFFLINE).

## 5. Próximos pasos (decide el dueño)
1. Elegir el nombre y aprobar las 4 líneas.
2. Una clave gratuita de Pexels (sin coste) para metraje nocturno y de coches de más nivel.
3. Clips POV propios (móvil 4K/60).
4. Cuando haya cuentas: publicar los 4 pilotos como prueba A/B de líneas (no se publica nada todavía).
