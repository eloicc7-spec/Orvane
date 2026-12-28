# P02 · V5: plan de los 3 pilotos definitivos y el material que falta (28/12/2026)

## Estado
- **Música V5** lista (tools/music5.py), con 3 pistas originales:
  - **noir** (dark melodic house, 120 BPM, fa menor);
  - **apres** (French/après house, 124 BPM, la mayor);
  - **dream** (afro/melodic house, 120 BPM, re dórico).
  - Synths Faust dentro de DawDreamer, reverb Dragonfly y batería sintetizada.
  - Mezcla por niveles de bus y EQ maestra calibrada con el balance de bandas medido en las referencias.
- **Pixabay** integrado (tools/pixabay.py), **a falta de la clave**: la API exige el parámetro `key` en la URL. Por eso no sirve un "network secret" (que se inyecta en cabeceras); va en la variable de entorno `PIXABAY_API_KEY`, que pone el dueño.
- **Metraje Mixkit:** queda una lista corta de planos que sí transmiten exclusividad (abajo). Lo demás se descarta.

## Mixkit que se conserva (nivel suficiente)
- **Noche y coches:**
  - m_49 (destello de faro en garaje);
  - m_99872, m_99866, m_100235 (moto con neón);
  - m_42039 (POV de conducción nocturna);
  - m_64 (tacómetro);
  - m_28888 (mano con reloj y traje);
  - m_3652 (calibre del reloj).
- **Alpes:**
  - m_3362 (cumbre sobre nubes);
  - m_3474 (POV del teleférico);
  - m_3347 (esquí al amanecer);
  - m_51549 (descorche);
  - m_1242 (chimenea);
  - m_46896 y m_51540 (fiesta elegante y bengalas);
  - m_2684 (ventanilla de avión).
- **Verano:**
  - m_2049 (POV en el timón);
  - m_4446 (superyate iluminado de noche);
  - m_40102 (ala al atardecer);
  - m_2676 (piscina infinita al atardecer);
  - m_44499 (palmera al ocaso);
  - m_4300 (Casino de Monte-Carlo de noche, lugar real).

**Se descarta por genérico o "de catálogo":** m_63 (MX-5), m_65, m_100419, m_44070, m_3649, m_49909, m_49739, m_18305, m_4641, m_4047, m_5377, m_50175, m_51478, m_44373 y m_4640.

## Lo que falta (búsquedas Pixabay preparadas, por orden de prioridad)
| Piloto | Material que falta | Consultas |
|---|---|---|
| Dark Luxury "After Hours" | superdeportivo de noche (rodando y parado), faros encendiéndose, escape o llamas, garaje privado, túnel con luces, volante/cambio/carbono, caravana de deportivos | `supercar night`, `lamborghini night`, `porsche night`, `ferrari night`, `car headlights night`, `sports car tunnel`, `car interior night`, `steering wheel night`, `exhaust`, `luxury garage`, `supercar garage`, `night drive city`, `rolex`, `luxury watch` |
| Après-Ski | esquí en polvo y POV, telesilla al sol, terraza con DJ, champán en la nieve, chalet con jacuzzi exterior, coche en la nieve, helicóptero en montaña | `courchevel`, `st moritz`, `ski resort alps`, `skiing powder`, `ski pov`, `apres ski`, `chalet`, `hot tub snow`, `champagne snow`, `dj party mountain`, `snowboard`, `helicopter mountains`, `car snow` |
| Dream "Offline" | superyate navegando, lancha en agua cristalina, costa amalfitana o Mónaco desde el mar, villa con piscina infinita, beach club, jet privado (interior/escalerilla), descapotable por la costa | `monaco`, `monte carlo`, `superyacht`, `yacht sea`, `speedboat`, `amalfi`, `positano`, `saint tropez`, `mykonos`, `ibiza sunset`, `beach club`, `villa pool`, `infinity pool`, `private jet`, `jet interior`, `helicopter coast`, `convertible coast` |

**Criterio de aceptación de cada plano:**
- ≥1920 px de ancho (4K preferido), o vertical nativo;
- nítido y sin marca de agua;
- movimiento natural (POV, cámara en mano, aéreo);
- se rechaza si es corporativo, si se trata de un barco pequeño, de una habitación normal o de un plano vacío.

**Lugares y marcas:**
- Un lugar se nombra solo si el metraje lo muestra de verdad (etiqueta + reconocimiento visual).
- Las marcas son fondo, nunca un patrocinio implícito.

## Montaje por piloto (medido en las referencias)
- **Dark Luxury:**
  - planos de 2-4 beats (1-2 s) en noche, con cámara lenta suave;
  - el drop hace 8 cortes de 1 beat sobre los mejores planos;
  - 22-24 s.
- **Après-Ski:**
  - cortes de 1 beat (0,48 s) desde el primer compás;
  - luminoso, con ambiente de nieve (esquís, viento) y de fiesta;
  - 17-19 s.
- **Dream:**
  - inmersivo: POV y planos de 2 beats, 1 beat en el drop;
  - de día a atardecer y a noche;
  - 20 s.
- **Primer fotograma = el momento**: sin negro, sin fundido de entrada y sin logo.

## Herramientas (investigadas; las de pago no se contratan)
- **Gratis y en uso:**
  - DawDreamer (GPL) + Faust para los synths;
  - Dragonfly Reverb (GPL);
  - ZynAddSubFX (GPL, instalado);
  - FFmpeg, librosa, pyloudnorm.
- **Gratis, aún no integrado:**
  - Surge XT (GPL; el host de las releases de GitHub está bloqueado desde aquí);
  - Vital (gratis, licencia propietaria);
  - Real-ESRGAN (escalado) y RIFE (interpolación para cámara lenta);
  - PySceneDetect;
  - CLIP o SigLIP para elegir planos por texto (Hugging Face devolvió 429 hoy).
- **De pago (solo propuesta):**
  - Envato Elements (~16,50 USD/mes anual; metraje + música + SFX);
  - Artgrid/Artlist (20-30 USD/mes; la mejor calidad nocturna y de coches);
  - Topaz Video AI (escalado e interpolación premium);
  - Splice (muestras de batería profesionales, ~13 USD/mes);
  - DaVinci Resolve Studio (pago único).
