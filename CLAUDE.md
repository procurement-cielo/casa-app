# Casa

Panel de pared para una tablet Android (Galaxy Tab S6): receta de café con diales y control de música WiiM.

- `web/`: la interfaz. **Lo que se publica aquí llega solo a la tablet**, sin reinstalar.
- `web/video.html`: el video musical. Corre en otra ventana nativa (`tvAbre`, `tvDi`, `tvFuera`; versión nativa 6; desde la 7, `tvClara`: ventana transparente y sin tacto, para el círculo del cuadro, `S.cir`), con otro origen y sin `Nat`: YouTube nunca debe cargarse en la página principal, porque ahí tendría el puente.
- Las notitas duran 24 horas (`viva`, `venceN`): se borran de la tablet, la nube y los celulares, y no van en la copia de seguridad.
- `celular/`: también aloja los tonos que mantienen despiertos los parlantes (`*.wav`). Página para mandar notas desde el celular y guardar ahí la copia de seguridad (GitHub Pages, rama `gh-pages`, la actualiza `pagina.sh`). Habla con la tablet por Firebase Realtime Database (proyecto casa-7c25c, de Stephan), cifrado de punta a punta; la llave va en el QR y nunca en GitHub. ntfy.sh no sirve: rechaza lo que se publica desde otras páginas.
- `celular-app/`: app Android del celular (id `casa.celular`): abre la página de `celular/` y le agrega widget, ventanita rápida y avisos cada 15 min. La arma `./construir-celular.sh`. En iPhone se usa la página.
- `android/`: el contenedor nativo (cámara, micrófono, vibración, red local, Bluetooth, actualizaciones). Cambiarlo sí exige reinstalar.
- `pruebas/`: pruebas con un WiiM simulado (Python + Playwright). `ritmo.py`: las líneas siguen el micrófono. `vinilo.py`: seguimiento del disco. `funciones.py`: temporizadores, recetas, maridaje, discos, diario, clima, notas y visitas. `fuentes.py`: cambios entre Spotify y vinilo. `spotify.py`: búsqueda en Spotify, despertar el WiiM, dos cuentas y letras (LRCLIB). `listas.py`: playlists por dentro, aleatorio y mezcla con nuevas. `reconecta.py`: el WiiM cambia de dirección o se apaga. `viaje.py`: transiciones. `musica2.py`: título largo, frase de la letra y parlantes despiertos. `sub.py`: subwoofer SVS por Bluetooth. `cafetera.py`: oír la Ninja y el molino, tiempos, aviso y calificación. `aprende.py`: "No era café", contraejemplos y duda con el ruido de la cafetera. `novedades.py`: videos, rutinas, café que aprende, subwoofer por modo, retomar Spotify, tecleo y revisión. `voz.py`: asistente y dictado con Gemini. `velas.py`: velas de Shabat (entrada, encendido de una hora, salida). `galeria.py`: notitas que se dibujan solas. `segundos.py`: dial de segundos y pesadas. `entrena.py`: entrenar los sonidos; avión, portón y otros no son el molino. `controles.py`: play, pausa y siguiente siempre a mano. `calibra.py`: asistente de volumen de los parlantes (`calibra`, `S.kan`). `tele.py`: modo video como tele vieja, sincronía y volver al video al escoger. `anio.py`: fecha fija de la tele con el año de la canción (`anioDe`, `casa1a`, MusicBrainz y Spotify). `alexa.py`: enlaces que disparan rutinas de Alexa (`avisaAlexa`, `casa1al`). `celular.py`: notas desde el celular. `modos.py`: modos (`MOD`, `S.rut`), sugerencia por hora y clima, sorpresa y apagado solo. `centro.py`: pantalla La casa (`hubL`, `rHub`): estados, atajos a las apps (`appAbre`, nativa 10), guía de rutinas y enlaces mandados desde el celular. Casa nunca abre la puerta ni quita la alarma. `puerta.py`: llavín EZVIZ y alarma Tapo (nativa 9, `Puerta.java`, `puertaLlega`, `S.pta`, `alLee`, `S.alm`): lee solo los avisos de esas dos apps en la tablet y nunca activa ni quita la alarma (el enchufe "Luz espejo" es su interruptor desde el 29 dic 2026: apagado = puesta); el registro (`casa1p`) nunca sale de ella.

Casa es primero un reproductor de música: play, pausa y siguiente tienen que estar a mano en toda pantalla, suene o no (`rBarM`, `barra`). El molino solo se reconoce si lo enseñaron (`S.mol2`). Los fines de semana, correr las pruebas con `python3 pruebas/entre_semana.py nombre`.

## Hacer un cambio
1. Editar `web/`.
2. `./publicar.sh "qué cambió"`: prueba, sube el número de versión, hace commit y push a `main`.
3. La tablet revisa cada 5 minutos, comprueba los archivos y aplica el cambio cuando nadie la está tocando. Si la versión nueva no arranca, vuelve a la anterior.

Para deshacer: `git revert` del commit y volver a publicar (el número de versión siempre sube).

## Privado, nunca aquí
La red Wi-Fi, los nombres, el id de la app y la llave de firma viven en `privado/`, fuera de GitHub. `./construir.sh` los necesita.
La llave es indispensable para instalar una versión nativa encima de la actual sin perder datos.
Hablar en español. No publicar nada de privado/. Si se agrega un método a Nat, comprobar en web/ que exista antes de usarlo.
