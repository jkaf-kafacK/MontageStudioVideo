"""Traductions de l'interface et des messages (français, anglais, italien, espagnol).

Principe « gettext » : le texte français sert de clé. `_("Texte", x=1)` renvoie la traduction dans la langue
active (variable de contexte LANG), puis remplit les champs {x}. Un texte absent de la table reste en français.
"""
from __future__ import annotations

import contextvars

LANGS = {"fr": "Français", "en": "English", "it": "Italiano", "es": "Español"}
DEFAULT_LANG = "fr"
LANG: contextvars.ContextVar[str] = contextvars.ContextVar("lang", default=DEFAULT_LANG)

# (français, english, italiano, español)
_STRINGS: list[tuple[str, str, str, str]] = [
    # ---- en-tête, onglets, pied de page
    ("Montage vidéo local pour Shorts et vidéos YouTube, propulsé par FFmpeg.",
     "Local video editing for Shorts and YouTube videos, powered by FFmpeg.",
     "Montaggio video in locale per Shorts e video YouTube, basato su FFmpeg.",
     "Edición de vídeo local para Shorts y vídeos de YouTube, con FFmpeg."),
    ("100 % local", "100% local", "100% locale", "100 % local"),
    ("Langue de l'interface", "Interface language", "Lingua dell'interfaccia", "Idioma de la interfaz"),
    ("Sombre", "Dark", "Scuro", "Oscuro"),
    ("Passer au thème sombre", "Switch to dark theme", "Passa al tema scuro", "Cambiar al tema oscuro"),
    ("Passer au thème clair", "Switch to light theme", "Passa al tema chiaro", "Cambiar al tema claro"),
    ("Tout est traité sur ton ordinateur, rien n'est envoyé sur Internet.",
     "Everything is processed on your computer, nothing is sent to the Internet.",
     "Tutto viene elaborato sul tuo computer, niente viene inviato su Internet.",
     "Todo se procesa en tu ordenador, no se envía nada a Internet."),
    # ---- pied de page (liens) et page /a-propos
    ("Éditeur vidéo", "Video editor", "Editor video", "Editor de vídeo"),
    ("Miniatures YouTube", "YouTube thumbnails", "Miniature YouTube", "Miniaturas de YouTube"),
    ("Publier sur YouTube", "Publish on YouTube", "Pubblica su YouTube", "Publicar en YouTube"),
    ("Guide d'utilisation", "User guide", "Guida all'uso", "Guía de uso"),
    ("Signaler un problème", "Report a problem", "Segnala un problema", "Informar de un problema"),
    ("Nouveautés et téléchargements", "What's new and downloads", "Novità e download", "Novedades y descargas"),
    ("À propos", "About", "Informazioni", "Acerca de"),
    ("À propos de FilCutPush", "About FilCutPush", "Informazioni su FilCutPush", "Acerca de FilCutPush"),
    ("Confidentialité", "Privacy", "Privacy", "Privacidad"),
    ("Composants tiers", "Third-party components", "Componenti di terze parti", "Componentes de terceros"),
    ("Contact", "Contact", "Contatti", "Contacto"),
    ("Sur cette page", "On this page", "In questa pagina", "En esta página"),
    ("Version", "Version", "Versione", "Versión"),
    ("Édition", "Edition", "Edizione", "Edición"),
    ("Édition libre", "Free edition", "Edizione libera", "Edición libre"),
    ("Édition Pro", "Pro edition", "Edizione Pro", "Edición Pro"),
    ("FilCutPush fonctionne sur ton ordinateur : tes vidéos, images, sons et projets ne le quittent pas. "
     "Il n'y a ni compte, ni publicité, ni statistiques d'utilisation.",
     "FilCutPush runs on your computer: your videos, images, sounds and projects never leave it. "
     "There is no account, no advertising and no usage statistics.",
     "FilCutPush funziona sul tuo computer: video, immagini, suoni e progetti non lo lasciano mai. "
     "Nessun account, nessuna pubblicità, nessuna statistica di utilizzo.",
     "FilCutPush funciona en tu ordenador: tus vídeos, imágenes, sonidos y proyectos no salen de él. "
     "No hay cuenta, ni publicidad, ni estadísticas de uso."),
    ("Internet n'est utilisé que dans ces cas, quand tu les choisis :",
     "The Internet is used only in these cases, when you choose them:",
     "Internet viene usato solo in questi casi, quando li scegli tu:",
     "Internet solo se usa en estos casos, cuando tú los eliges:"),
    ("La voix ElevenLabs : le texte à lire est envoyé à ElevenLabs, avec ta clé API.",
     "ElevenLabs voice: the text to read is sent to ElevenLabs, with your API key.",
     "Voce ElevenLabs: il testo da leggere viene inviato a ElevenLabs, con la tua chiave API.",
     "Voz de ElevenLabs: el texto que se lee se envía a ElevenLabs, con tu clave API."),
    ("La publication sur YouTube : la vidéo et sa miniature sont envoyées sur ta chaîne, après ta connexion à Google.",
     "Publishing on YouTube: the video and its thumbnail are sent to your channel, after you sign in to Google.",
     "Pubblicazione su YouTube: il video e la sua miniatura vengono inviati al tuo canale, dopo l'accesso a Google.",
     "Publicación en YouTube: el vídeo y su miniatura se envían a tu canal, tras iniciar sesión en Google."),
    ("Le premier téléchargement d'une voix, d'un modèle Whisper ou d'un modèle d'IA.",
     "The first download of a voice, a Whisper model or an AI model.",
     "Il primo download di una voce, di un modello Whisper o di un modello di IA.",
     "La primera descarga de una voz, de un modelo Whisper o de un modelo de IA."),
    ("La recherche de mises à jour, si elle est configurée.",
     "Checking for updates, if it is configured.",
     "La ricerca di aggiornamenti, se è configurata.",
     "La búsqueda de actualizaciones, si está configurada."),
    ("FilCutPush Pro est fourni sous licence commerciale personnelle, liée à ta clé de licence.",
     "FilCutPush Pro is provided under a personal commercial licence, tied to your licence key.",
     "FilCutPush Pro è fornito con licenza commerciale personale, legata alla tua chiave di licenza.",
     "FilCutPush Pro se ofrece con una licencia comercial personal, vinculada a tu clave de licencia."),
    ("Gérer ma licence", "Manage my licence", "Gestisci la mia licenza", "Gestionar mi licencia"),
    ("FilCutPush (édition libre) est un logiciel libre, distribué sous licence GPL-3.0 ou ultérieure : tu peux "
     "l’utiliser, l’étudier, le modifier et le partager.",
     "FilCutPush (free edition) is free software, released under the GPL-3.0 or later: you can use, study, "
     "modify and share it.",
     "FilCutPush (edizione libera) è software libero, distribuito con licenza GPL-3.0 o successiva: puoi "
     "usarlo, studiarlo, modificarlo e condividerlo.",
     "FilCutPush (edición libre) es software libre, distribuido con licencia GPL-3.0 o posterior: puedes "
     "usarlo, estudiarlo, modificarlo y compartirlo."),
    ("Lire le texte de la licence", "Read the licence text", "Leggi il testo della licenza", "Leer el texto de la licencia"),
    ("Une question, une idée ou un bug ? Écris-nous sur GitHub, en expliquant ce que tu faisais.",
     "A question, an idea or a bug? Write to us on GitHub, explaining what you were doing.",
     "Una domanda, un'idea o un bug? Scrivici su GitHub, spiegando cosa stavi facendo.",
     "¿Una pregunta, una idea o un error? Escríbenos en GitHub, explicando lo que hacías."),
    ("Montage", "Editor", "Montaggio", "Edición"),
    ("Shorts en série", "Batch Shorts", "Shorts in serie", "Shorts en serie"),
    ("Aide", "Help", "Aiuto", "Ayuda"),

    # ---- sections
    ("Médiathèque", "Media library", "Libreria media", "Biblioteca de medios"),
    ("vidéos et images", "videos and images", "video e immagini", "vídeos e imágenes"),
    ("Inspecteur", "Inspector", "Ispettore", "Inspector"),
    ("choisis le début et la fin", "set the start and end", "scegli inizio e fine", "elige el inicio y el final"),
    ("Timeline", "Timeline", "Timeline", "Línea de tiempo"),
    ("les cellules sont modifiables", "cells are editable", "le celle sono modificabili",
     "las celdas son editables"),

    # ---- médiathèque, inspecteur, timeline
    ("Importer des fichiers", "Import files", "Importa file", "Importar archivos"),
    ("ou un dossier de ton PC", "or a folder on your PC", "o una cartella del tuo PC", "o una carpeta de tu PC"),
    ("Importer le dossier", "Import folder", "Importa cartella", "Importar carpeta"),
    ("Média", "Media", "Media", "Medio"),
    ("Image au curseur", "Frame at cursor", "Fotogramma al cursore", "Fotograma en el cursor"),
    ("Importe un média pour commencer.", "Import a media file to get started.", "Importa un file per iniziare.",
     "Importa un archivo para empezar."),
    ("Curseur (s)", "Cursor (s)", "Cursore (s)", "Cursor (s)"),
    ("Début", "Start", "Inizio", "Inicio"),
    ("Fin", "End", "Fine", "Fin"),
    ("Début = curseur", "Start = cursor", "Inizio = cursore", "Inicio = cursor"),
    ("Fin = curseur", "End = cursor", "Fine = cursore", "Fin = cursor"),
    ("Ajouter l'extrait à la timeline", "Add clip to timeline", "Aggiungi la clip alla timeline",
     "Añadir el fragmento a la línea de tiempo"),
    ("Ajouter toute la médiathèque", "Add entire library", "Aggiungi tutta la libreria", "Añadir toda la biblioteca"),
    ("Trier et renuméroter", "Sort and renumber", "Ordina e rinumera", "Ordenar y renumerar"),
    ("Retirer la dernière ligne", "Remove last row", "Rimuovi l'ultima riga", "Quitar la última fila"),
    ("Vider", "Clear", "Svuota", "Vaciar"),
    # colonnes de la timeline
    ("ordre", "order", "ordine", "orden"),
    ("fichier", "file", "file", "archivo"),
    ("début", "start", "inizio", "inicio"),
    ("fin", "end", "fine", "fin"),
    ("vitesse", "speed", "velocità", "velocidad"),
    ("volume", "volume", "volume", "volumen"),
    ("cadrage_x", "crop_x", "inquadratura_x", "encuadre_x"),
    ("durée_img", "img_duration", "durata_img", "duración_img"),

    # ---- format et rendu
    ("Nom du projet", "Project name", "Nome del progetto", "Nombre del proyecto"),
    ("Format et rendu", "Format and render", "Formato e rendering", "Formato y renderizado"),
    ("Format", "Format", "Formato", "Formato"),
    ("Cadrage", "Framing", "Inquadratura", "Encuadre"),
    ("flou = fond flouté, rogner = plein écran, bandes = barres noires",
     "blur = blurred background, crop = full screen, bars = black bars",
     "sfocato = sfondo sfocato, ritaglia = schermo intero, bande = barre nere",
     "desenfoque = fondo desenfocado, recortar = pantalla completa, bandas = barras negras"),
    ("flou", "blur", "sfocato", "desenfoque"),
    ("rogner", "crop", "ritaglia", "recortar"),
    ("bandes", "bars", "bande", "bandas"),
    ("Images/s", "Frames/s", "Fotogrammi/s", "Fotogramas/s"),
    ("Qualité export", "Export quality", "Qualità export", "Calidad de exportación"),
    ("aperçu", "preview", "anteprima", "vista previa"),
    ("standard", "standard", "standard", "estándar"),
    ("haute", "high", "alta", "alta"),
    ("Encodeur", "Encoder", "Encoder", "Codificador"),
    ("Transition", "Transition", "Transizione", "Transición"),
    ("aucune", "none", "nessuna", "ninguna"),
    ("fondu enchaîné", "crossfade", "dissolvenza incrociata", "fundido encadenado"),
    ("fondu au noir", "fade to black", "dissolvenza al nero", "fundido a negro"),
    ("dissolution", "dissolve", "dissolvenza", "disolución"),
    ("glissement gauche", "slide left", "scorrimento a sinistra", "deslizar a la izquierda"),
    ("glissement haut", "slide up", "scorrimento in alto", "deslizar hacia arriba"),
    ("balayage", "wipe", "tendina", "barrido"),
    ("zoom", "zoom", "zoom", "zoom"),
    ("cercle", "circle", "cerchio", "círculo"),
    ("Durée transition (s)", "Transition duration (s)", "Durata transizione (s)", "Duración de la transición (s)"),
    ("Ouverture au noir (s)", "Fade in from black (s)", "Apertura dal nero (s)", "Apertura desde negro (s)"),
    ("Fermeture au noir (s)", "Fade out to black (s)", "Chiusura al nero (s)", "Cierre a negro (s)"),

    # ---- audio
    ("Audio", "Audio", "Audio", "Audio"),
    ("Voix off", "Voice-over", "Voce fuori campo", "Voz en off"),
    ("Volume voix", "Voice volume", "Volume voce", "Volumen de voz"),
    ("Décalage voix (s)", "Voice offset (s)", "Ritardo voce (s)", "Desfase de voz (s)"),
    ("Musique de fond (bouclée)", "Background music (looped)", "Musica di sottofondo (in loop)",
     "Música de fondo (en bucle)"),
    ("Volume musique", "Music volume", "Volume musica", "Volumen de música"),
    ("Baisser la musique quand on parle", "Lower music during speech", "Abbassa la musica quando si parla",
     "Bajar la música cuando se habla"),
    ("Normaliser le volume (-14 LUFS, cible YouTube)", "Normalize loudness (-14 LUFS, YouTube target)",
     "Normalizza il volume (-14 LUFS, standard YouTube)", "Normalizar el volumen (-14 LUFS, objetivo de YouTube)"),
    # ---- Audio → Voix d'interprète (voix off traduite, voix d'origine baissée)
    ("Voix d'interprète", "Interpreter voice", "Voce dell'interprete", "Voz de intérprete"),
    ("Une voix off traduite, comme à la télévision : la voix d'origine reste audible, plus bas, et une voix de "
     "synthèse neutre lit la traduction phrase par phrase, au moment où elle est dite. Il faut la vidéo et ses "
     "sous-titres traduits (.srt) calés sur la voix, par exemple ceux du mode « traduction » de l'onglet Montage.",
     "A translated voice-over, like on TV: the original voice stays audible, lower, and a neutral synthetic voice "
     "reads the translation sentence by sentence, as it is spoken. You need the video and its translated subtitles "
     "(.srt) synced to the voice, for example those from the “translation” mode of the Editing tab.",
     "Una voce fuori campo tradotta, come in TV: la voce originale resta udibile, più bassa, e una voce sintetica "
     "neutra legge la traduzione frase per frase, nel momento in cui viene detta. Servono il video e i suoi "
     "sottotitoli tradotti (.srt) sincronizzati sulla voce, ad esempio quelli della modalità «traduzione» della "
     "scheda Montaggio.",
     "Una voz en off traducida, como en la televisión: la voz original sigue sonando, más baja, y una voz "
     "sintética neutra lee la traducción frase por frase, en el momento en que se dice. Hacen falta el vídeo y sus "
     "subtítulos traducidos (.srt) sincronizados con la voz, por ejemplo los del modo «traducción» de la pestaña "
     "Montaje."),
    ("Vidéos et sous-titres traduits", "Videos and translated subtitles", "Video e sottotitoli tradotti",
     "Vídeos y subtítulos traducidos"),
    ("chaque vidéo avec son .srt du même nom", "each video with its .srt of the same name",
     "ogni video con il suo .srt dallo stesso nome", "cada vídeo con su .srt del mismo nombre"),
    ("Voix de l'interprète", "Interpreter's voice", "Voce dell'interprete", "Voz del intérprete"),
    ("sur ton PC, gratuite", "on your PC, free", "sul tuo PC, gratuita", "en tu PC, gratis"),
    ("Vidéos et fichiers .srt", "Videos and .srt files", "Video e file .srt", "Vídeos y archivos .srt"),
    ("Voix locale (gratuite, sur ton PC)", "Local voice (free, on your PC)", "Voce locale (gratuita, sul tuo PC)",
     "Voz local (gratis, en tu PC)"),
    ("ElevenLabs (payant, une requête par phrase)", "ElevenLabs (paid, one request per sentence)",
     "ElevenLabs (a pagamento, una richiesta per frase)", "ElevenLabs (de pago, una petición por frase)"),
    ("vide = clé mémorisée dans l'onglet Voix off", "empty = key saved in the Voice-over tab",
     "vuoto = chiave salvata nella scheda Voce fuori campo", "vacío = clave guardada en la pestaña Voz en off"),
    ("Choisis une voix ElevenLabs.", "Choose an ElevenLabs voice.", "Scegli una voce ElevenLabs.",
     "Elige una voz de ElevenLabs."),
    ("Clique sur « Charger mes voix », puis choisis-en une.", "Click “Load my voices”, then choose one.",
     "Clicca su «Carica le mie voci», poi scegline una.", "Haz clic en «Cargar mis voces» y elige una."),
    ("Ou choisis le moteur ElevenLabs (seul moteur de l'édition Pro, sans module GPL).",
     "Or choose the ElevenLabs engine (the only engine in the Pro edition, with no GPL module).",
     "Oppure scegli il motore ElevenLabs (l'unico motore dell'edizione Pro, senza moduli GPL).",
     "O elige el motor ElevenLabs (el único motor de la edición Pro, sin módulos GPL)."),
    ("Décalage de l'interprète (s)", "Interpreter delay (s)", "Ritardo dell'interprete (s)",
     "Retraso del intérprete (s)"),
    ("temps entre le début de la phrase d'origine et sa traduction",
     "time between the start of the original sentence and its translation",
     "tempo tra l'inizio della frase originale e la sua traduzione",
     "tiempo entre el inicio de la frase original y su traducción"),
    ("Volume de la voix d'origine", "Original voice volume", "Volume della voce originale",
     "Volumen de la voz original"),
    ("pendant la traduction ; 0,2 ≈ −14 dB, 0 = coupée", "during the translation; 0.2 ≈ −14 dB, 0 = muted",
     "durante la traduzione; 0,2 ≈ −14 dB, 0 = muta", "durante la traducción; 0,2 ≈ −14 dB, 0 = silenciada"),
    ("Accélération maximale", "Maximum speed-up", "Accelerazione massima", "Aceleración máxima"),
    ("quand une phrase traduite est plus longue que l'originale",
     "when a translated sentence is longer than the original",
     "quando una frase tradotta è più lunga dell'originale",
     "cuando una frase traducida es más larga que la original"),
    ("Prononciation des noms", "Pronunciation of names", "Pronuncia dei nomi", "Pronunciación de los nombres"),
    ("une ligne « mot = prononciation » par nom mal lu", "one “word = pronunciation” line per misread name",
     "una riga «parola = pronuncia» per ogni nome letto male", "una línea «palabra = pronunciación» por nombre mal leído"),
    ("Créer la voix d'interprète", "Create the interpreter voice", "Crea la voce dell'interprete",
     "Crear la voz de intérprete"),
    ("Calcul sur ton PC : compte quelques minutes par minute de vidéo. La voix ne cherche pas à imiter la personne "
     "filmée ; signale-la dans la description (« voix d'interprète de synthèse »).",
     "Computed on your PC: allow a few minutes per minute of video. The voice does not try to imitate the person "
     "on screen; mention it in the description (“synthetic interpreter voice”).",
     "Calcolo sul tuo PC: conta qualche minuto per minuto di video. La voce non cerca di imitare la persona "
     "ripresa; segnalala nella descrizione («voce d'interprete sintetica»).",
     "Cálculo en tu PC: cuenta unos minutos por minuto de vídeo. La voz no intenta imitar a la persona filmada; "
     "indícalo en la descripción («voz de intérprete sintética»)."),
    ("{n} phrases, dont {f} accélérées", "{n} sentences, {f} of them sped up", "{n} frasi, di cui {f} accelerate",
     "{n} frases, {f} de ellas aceleradas"),
    ("{n} phrases débordent sur la suivante : raccourcis leur texte dans le .srt ou augmente l'accélération maximale",
     "{n} sentences run into the next one: shorten their text in the .srt or raise the maximum speed-up",
     "{n} frasi sconfinano nella successiva: accorcia il loro testo nel .srt o aumenta l'accelerazione massima",
     "{n} frases invaden la siguiente: acorta su texto en el .srt o aumenta la aceleración máxima"),
    ("Ajoute au moins une vidéo.", "Add at least one video.", "Aggiungi almeno un video.",
     "Añade al menos un vídeo."),
    ("Ajoute les sous-titres traduits (.srt) de la vidéo.", "Add the video's translated subtitles (.srt).",
     "Aggiungi i sottotitoli tradotti (.srt) del video.", "Añade los subtítulos traducidos (.srt) del vídeo."),
    ("Ils doivent être calés sur la voix d'origine, par exemple ceux du mode « traduction ».",
     "They must be synced to the original voice, for example those from the “translation” mode.",
     "Devono essere sincronizzati sulla voce originale, ad esempio quelli della modalità «traduzione».",
     "Deben estar sincronizados con la voz original, por ejemplo los del modo «traducción»."),
    ("Aucun .srt du même nom pour : {names}", "No .srt with the same name for: {names}",
     "Nessun .srt con lo stesso nome per: {names}", "Ningún .srt con el mismo nombre para: {names}"),
    ("Donne à chaque .srt le nom de sa vidéo (clip.mp4 → clip.srt).",
     "Give each .srt the name of its video (clip.mp4 → clip.srt).",
     "Dai a ogni .srt il nome del suo video (clip.mp4 → clip.srt).",
     "Da a cada .srt el nombre de su vídeo (clip.mp4 → clip.srt)."),
    ("Le fichier de sous-titres est vide : {name}", "The subtitle file is empty: {name}",
     "Il file dei sottotitoli è vuoto: {name}", "El archivo de subtítulos está vacío: {name}"),
    ("Cette vidéo n'a pas de son : {name}", "This video has no sound: {name}", "Questo video non ha audio: {name}",
     "Este vídeo no tiene sonido: {name}"),
    ("Phrase {i} sur {n}", "Sentence {i} of {n}", "Frase {i} di {n}", "Frase {i} de {n}"),
    ("Mixage et normalisation du son", "Mixing and normalizing the sound", "Mixaggio e normalizzazione dell'audio",
     "Mezcla y normalización del sonido"),
    # ---- son en deux passes et traduction calée sur la voix (FilCutPush Pro)
    ("Normaliser le volume", "Normalize loudness", "Normalizza il volume", "Normalizar el volumen"),
    ("une passe", "one pass", "un passaggio", "una pasada"),
    ("deux passes, sans pompage sur la voix", "two passes, no pumping on the voice",
     "due passaggi, senza pompaggio sulla voce", "dos pasadas, sin bombeo en la voz"),
    ("deux passes : mesuré, doucement compressé puis remis au niveau exact",
     "two passes: measured, gently compressed, then set to the exact level",
     "due passaggi: misurato, compresso dolcemente, poi portato al livello esatto",
     "dos pasadas: se mide, se comprime suavemente y se ajusta al nivel exacto"),
    ("-14 LUFS (YouTube, réseaux)", "-14 LUFS (YouTube, social media)", "-14 LUFS (YouTube, social)",
     "-14 LUFS (YouTube, redes)"),
    ("-16 LUFS (parole, podcast)", "-16 LUFS (speech, podcast)", "-16 LUFS (parlato, podcast)",
     "-16 LUFS (voz, pódcast)"),
    ("Niveau visé", "Target level", "Livello obiettivo", "Nivel objetivo"),
    ("🔊 Son muet : rien à normaliser", "🔊 Silent audio: nothing to normalize", "🔊 Audio muto: niente da normalizzare",
     "🔊 Sonido mudo: nada que normalizar"),
    ("🔊 Son normalisé en deux passes : {i:.1f} LUFS (cible {t:g}), crête {tp:.1f} dBTP",
     "🔊 Sound normalized in two passes: {i:.1f} LUFS (target {t:g}), peak {tp:.1f} dBTP",
     "🔊 Audio normalizzato in due passaggi: {i:.1f} LUFS (obiettivo {t:g}), picco {tp:.1f} dBTP",
     "🔊 Sonido normalizado en dos pasadas: {i:.1f} LUFS (objetivo {t:g}), pico {tp:.1f} dBTP"),
    ("traduction", "translation", "traduzione", "traducción"),
    ("Texte traduit (mode « traduction »)", "Translated text (“translation” mode)",
     "Testo tradotto (modalità «traduzione»)", "Texto traducido (modo «traducción»)"),
    ("Colle ici la traduction de ce que dit la voix : chaque phrase sera placée là où elle est dite (choisis la "
     "langue parlée plus bas). Un « | » force une coupure de sous-titre.",
     "Paste the translation of what the voice says: each sentence will be placed where it is said (choose the "
     "spoken language below). A “|” forces a subtitle break.",
     "Incolla la traduzione di ciò che dice la voce: ogni frase verrà posta dove viene detta (scegli la lingua "
     "parlata qui sotto). Un «|» forza un'interruzione del sottotitolo.",
     "Pega la traducción de lo que dice la voz: cada frase se colocará donde se dice (elige el idioma hablado "
     "más abajo). Un «|» fuerza un corte de subtítulo."),
    ("Colle d'abord le texte traduit.", "Paste the translated text first.", "Incolla prima il testo tradotto.",
     "Pega primero el texto traducido."),
    ("Calage de la traduction sur la voix", "Syncing the translation to the voice",
     "Sincronizzazione della traduzione sulla voce", "Sincronizando la traducción con la voz"),
    ("Aucune parole trouvée dans le son : vérifie la langue parlée choisie.",
     "No speech found in the audio: check the chosen spoken language.",
     "Nessun parlato trovato nell'audio: controlla la lingua parlata scelta.",
     "No se encontró voz en el sonido: comprueba el idioma hablado elegido."),
    ("⚠ Traduction : aucune parole trouvée dans le son, sous-titres ignorés",
     "⚠ Translation: no speech found in the audio, subtitles skipped",
     "⚠ Traduzione: nessun parlato trovato nell'audio, sottotitoli ignorati",
     "⚠ Traducción: no se encontró voz en el sonido, subtítulos omitidos"),
    ("🌐 Traduction calée sur la voix : {n} sous-titres", "🌐 Translation synced to the voice: {n} subtitles",
     "🌐 Traduzione sincronizzata sulla voce: {n} sottotitoli", "🌐 Traducción sincronizada con la voz: {n} subtítulos"),
    ("⚠ {n} sous-titres défilent vite (plus de 20 caractères par seconde) : raccourcis leur texte si besoin",
     "⚠ {n} subtitles go by fast (more than 20 characters per second): shorten their text if needed",
     "⚠ {n} sottotitoli scorrono veloci (più di 20 caratteri al secondo): accorcia il testo se serve",
     "⚠ {n} subtítulos pasan rápido (más de 20 caracteres por segundo): acorta su texto si hace falta"),
    ("⚠ Texte non placé, absent de la voix : {text}", "⚠ Text not placed, not found in the voice: {text}",
     "⚠ Testo non posizionato, assente dalla voce: {text}", "⚠ Texto no colocado, ausente de la voz: {text}"),
    ("Couper les silences automatiquement", "Cut silences automatically", "Taglia i silenzi automaticamente",
     "Cortar los silencios automáticamente"),
    ("Seuil de silence (dB)", "Silence threshold (dB)", "Soglia di silenzio (dB)", "Umbral de silencio (dB)"),
    ("Silence minimum (s)", "Minimum silence (s)", "Silenzio minimo (s)", "Silencio mínimo (s)"),

    # ---- images fixes
    ("Images fixes", "Still images", "Immagini fisse", "Imágenes fijas"),
    ("Durée par image (s)", "Duration per image (s)", "Durata per immagine (s)", "Duración por imagen (s)"),
    ("aucun", "none", "nessuno", "ninguno"),
    ("zoom avant", "zoom in", "zoom avanti", "acercar"),
    ("zoom arrière", "zoom out", "zoom indietro", "alejar"),
    ("Mouvement (effet Ken Burns)", "Motion (Ken Burns effect)", "Movimento (effetto Ken Burns)",
     "Movimiento (efecto Ken Burns)"),
    ("Répartir les images sur toute la durée de la voix off", "Spread images across the whole voice-over",
     "Distribuisci le immagini su tutta la durata della voce fuori campo",
     "Repartir las imágenes durante toda la voz en off"),

    # ---- titre
    ("Titre", "Title", "Titolo", "Título"),
    ("Texte du titre", "Title text", "Testo del titolo", "Texto del título"),
    ("Laisse vide pour aucun titre", "Leave empty for no title", "Lascia vuoto per nessun titolo",
     "Déjalo vacío para no poner título"),
    ("Apparaît à (s)", "Appears at (s)", "Appare a (s)", "Aparece en (s)"),
    ("Disparaît à (s)", "Disappears at (s)", "Scompare a (s)", "Desaparece en (s)"),
    ("Police", "Font", "Carattere", "Fuente"),
    ("Couleur", "Color", "Colore", "Color"),
    ("Taille", "Size", "Dimensione", "Tamaño"),
    ("Position verticale", "Vertical position", "Posizione verticale", "Posición vertical"),
    ("Fond derrière le titre", "Background behind title", "Sfondo dietro il titolo", "Fondo detrás del título"),

    # ---- sous-titres
    ("Sous-titres", "Subtitles", "Sottotitoli", "Subtítulos"),
    ("Source", "Source", "Origine", "Origen"),
    ("Script (mode « script »)", "Script (“script” mode)", "Script (modalità «script»)", "Guion (modo «script»)"),
    ("Colle ici le texte lu par la voix off.", "Paste the voice-over text here.",
     "Incolla qui il testo letto dalla voce fuori campo.", "Pega aquí el texto que lee la voz en off."),
    ("Fichier .srt (mode « srt »)", ".srt file (“srt” mode)", "File .srt (modalità «srt»)",
     "Archivo .srt (modo «srt»)"),
    ("Mots par sous-titre", "Words per subtitle", "Parole per sottotitolo", "Palabras por subtítulo"),
    ("Surligner le mot prononcé", "Highlight the spoken word", "Evidenzia la parola pronunciata",
     "Resaltar la palabra pronunciada"),
    ("Langue (Whisper)", "Language (Whisper)", "Lingua (Whisper)", "Idioma (Whisper)"),
    ("Modèle Whisper", "Whisper model", "Modello Whisper", "Modelo Whisper"),
    ("Texte", "Text", "Testo", "Texto"),
    ("Contour", "Outline", "Contorno", "Contorno"),
    ("Surlignage", "Highlight", "Evidenziazione", "Resaltado"),
    ("Épaisseur contour", "Outline width", "Spessore contorno", "Grosor del contorno"),
    ("couleur", "color", "colore", "color"),
    ("fond", "background", "sfondo", "fondo"),
    ("Style du surlignage", "Highlight style", "Stile evidenziazione", "Estilo de resaltado"),
    ("Bandeau", "Banner", "Fascia", "Franja"),
    ("Majuscules", "Uppercase", "Maiuscole", "Mayúsculas"),

    # ---- logo
    ("Logo / filigrane", "Logo / watermark", "Logo / filigrana", "Logo / marca de agua"),
    ("Logo (PNG transparent conseillé)", "Logo (transparent PNG recommended)", "Logo (consigliato PNG trasparente)",
     "Logo (se recomienda PNG transparente)"),
    ("Position", "Position", "Posizione", "Posición"),
    ("haut gauche", "top left", "in alto a sinistra", "arriba a la izquierda"),
    ("haut droite", "top right", "in alto a destra", "arriba a la derecha"),
    ("bas gauche", "bottom left", "in basso a sinistra", "abajo a la izquierda"),
    ("bas droite", "bottom right", "in basso a destra", "abajo a la derecha"),
    ("centre", "center", "centro", "centro"),
    ("Opacité", "Opacity", "Opacità", "Opacidad"),

    # ---- aperçu, rendu, projets
    ("Aperçu du texte (instantané)", "Text preview (instant)", "Anteprima del testo (istantanea)",
     "Vista previa del texto (instantánea)"),
    ("Aperçu du titre et des sous-titres", "Title and subtitle preview", "Anteprima di titolo e sottotitoli",
     "Vista previa del título y los subtítulos"),
    ("Aperçu rapide (demi-résolution)", "Quick preview (half resolution)", "Anteprima rapida (metà risoluzione)",
     "Vista previa rápida (media resolución)"),
    ("Exporter la vidéo", "Export video", "Esporta il video", "Exportar el vídeo"),
    ("Résultat", "Result", "Risultato", "Resultado"),
    ("Fichiers (vidéo + sous-titres .srt)", "Files (video + .srt subtitles)", "File (video + sottotitoli .srt)",
     "Archivos (vídeo + subtítulos .srt)"),
    ("Journal", "Log", "Registro", "Registro"),
    ("Projets et modèles", "Projects and templates", "Progetti e modelli", "Proyectos y plantillas"),
    ("Enregistrer le projet", "Save project", "Salva il progetto", "Guardar el proyecto"),
    ("Charger un projet (.json)", "Load a project (.json)", "Carica un progetto (.json)",
     "Cargar un proyecto (.json)"),
    ("Charger", "Load", "Carica", "Cargar"),
    ("Enregistrer les réglages comme modèle de série", "Save settings as batch template",
     "Salva le impostazioni come modello di serie", "Guardar los ajustes como plantilla de serie"),
    ("Modèle", "Template", "Modello", "Plantilla"),
    ("Appliquer ce modèle aux réglages", "Apply this template to settings", "Applica questo modello alle impostazioni",
     "Aplicar esta plantilla a los ajustes"),
    ("(réglages de l'onglet Montage)", "(settings from the Editor tab)", "(impostazioni della scheda Montaggio)",
     "(ajustes de la pestaña Edición)"),

    # ---- série
    ("Une ligne du tableau = une vidéo terminée. Le modèle fixe le style, le tableau fixe le contenu.",
     "One table row = one finished video. The template sets the style, the table sets the content.",
     "Una riga della tabella = un video finito. Il modello definisce lo stile, la tabella il contenuto.",
     "Una fila de la tabla = un vídeo terminado. La plantilla define el estilo, la tabla el contenido."),
    ("Actualiser la liste des modèles", "Refresh template list", "Aggiorna l'elenco dei modelli",
     "Actualizar la lista de plantillas"),
    ("Tableau CSV", "CSV table", "Tabella CSV", "Tabla CSV"),
    ("Dossier : une vidéo par fichier", "Folder: one video per file", "Cartella: un video per file",
     "Carpeta: un vídeo por archivo"),
    ("Dossier de base des chemins du CSV", "Base folder for CSV paths", "Cartella base dei percorsi del CSV",
     "Carpeta base de las rutas del CSV"),
    ("Dossier de vidéos (mode dossier)", "Video folder (folder mode)", "Cartella video (modalità cartella)",
     "Carpeta de vídeos (modo carpeta)"),
    ("Durée max par vidéo (s)", "Max duration per video (s)", "Durata massima per video (s)",
     "Duración máxima por vídeo (s)"),
    ("Titre = nom du fichier", "Title = file name", "Titolo = nome del file", "Título = nombre del archivo"),
    ("Nom du dossier de sortie", "Output folder name", "Nome della cartella di output",
     "Nombre de la carpeta de salida"),
    ("Qualité", "Quality", "Qualità", "Calidad"),
    ("Générer la série", "Generate batch", "Genera la serie", "Generar la serie"),
    ("Exemples de CSV", "CSV examples", "Esempi di CSV", "Ejemplos de CSV"),
    ("Vidéos produites", "Generated videos", "Video prodotti", "Vídeos generados"),
    ("Rapport", "Report", "Rapporto", "Informe"),

    # ---- outils rapides
    ("Miniature YouTube", "YouTube thumbnail", "Miniatura YouTube", "Miniatura de YouTube"),
    ("Vidéo ou image", "Video or image", "Video o immagine", "Vídeo o imagen"),
    ("Moment (s)", "Time (s)", "Istante (s)", "Momento (s)"),
    ("Il a disparu sans laisser de trace", "He vanished without a trace", "È sparito senza lasciare traccia",
     "Desapareció sin dejar rastro"),
    ("Créer la miniature", "Create thumbnail", "Crea la miniatura", "Crear la miniatura"),
    ("Miniature", "Thumbnail", "Miniatura", "Miniatura"),
    ("Télécharger", "Download", "Scarica", "Descargar"),
    ("Vidéo → Short 9:16 en un clic", "Video → 9:16 Short in one click", "Video → Short 9:16 in un clic",
     "Vídeo → Short 9:16 en un clic"),
    ("Vidéo", "Video", "Video", "Vídeo"),
    ("Durée max (s)", "Max duration (s)", "Durata massima (s)", "Duración máxima (s)"),
    ("Couper les silences", "Cut silences", "Taglia i silenzi", "Cortar los silencios"),
    ("Convertir", "Convert", "Converti", "Convertir"),
    ("Extraire l'audio en MP3", "Extract audio to MP3", "Estrai l'audio in MP3", "Extraer el audio en MP3"),
    ("Extraire", "Extract", "Estrai", "Extraer"),
    ("Transcrire en sous-titres .srt", "Transcribe to .srt subtitles", "Trascrivi in sottotitoli .srt",
     "Transcribir a subtítulos .srt"),
    ("Audio ou vidéo", "Audio or video", "Audio o video", "Audio o vídeo"),
    ("Langue", "Language", "Lingua", "Idioma"),
    ("Mots par ligne", "Words per line", "Parole per riga", "Palabras por línea"),
    ("Transcrire", "Transcribe", "Trascrivi", "Transcribir"),
    ("Fichier .srt", ".srt file", "File .srt", "Archivo .srt"),

    # ---- aide
    ("FFmpeg utilisé", "FFmpeg in use", "FFmpeg in uso", "FFmpeg en uso"),
    ("installé ✅", "installed ✅", "installato ✅", "instalado ✅"),
    ("non installé (optionnel)", "not installed (optional)", "non installato (opzionale)", "no instalado (opcional)"),

    # ---- messages de l'interface
    ("Dossier introuvable : {d}", "Folder not found: {d}", "Cartella non trovata: {d}", "Carpeta no encontrada: {d}"),
    ("Choisis un média.", "Choose a media file.", "Scegli un file.", "Elige un archivo."),
    ("Fichier audio ({dur:.1f} s) : utilise-le comme voix off ou musique.",
     "Audio file ({dur:.1f} s): use it as voice-over or music.",
     "File audio ({dur:.1f} s): usalo come voce fuori campo o musica.",
     "Archivo de audio ({dur:.1f} s): úsalo como voz en off o música."),
    ("avec son", "with sound", "con audio", "con sonido"),
    ("sans son", "no sound", "senza audio", "sin sonido"),
    ("image fixe", "still image", "immagine fissa", "imagen fija"),
    ("Choisis d'abord un média dans la médiathèque.", "First choose a media file from the library.",
     "Prima scegli un file dalla libreria.", "Primero elige un archivo de la biblioteca."),
    ("Un fichier audio va dans « Voix off » ou « Musique », pas dans la timeline.",
     "An audio file goes in “Voice-over” or “Music”, not in the timeline.",
     "Un file audio va in «Voce fuori campo» o «Musica», non nella timeline.",
     "Un archivo de audio va en «Voz en off» o «Música», no en la línea de tiempo."),
    ("La timeline est vide : ajoute au moins une vidéo ou une image.",
     "The timeline is empty: add at least one video or image.",
     "La timeline è vuota: aggiungi almeno un video o un'immagine.",
     "La línea de tiempo está vacía: añade al menos un vídeo o una imagen."),
    ("✅ {name} : {dur:.1f} s de vidéo, rendue en {sec:.0f} s",
     "✅ {name}: {dur:.1f} s of video, rendered in {sec:.0f} s",
     "✅ {name}: {dur:.1f} s di video, renderizzato in {sec:.0f} s",
     "✅ {name}: {dur:.1f} s de vídeo, renderizado en {sec:.0f} s"),
    ("Voici un exemple de sous-titres", "Here is a subtitle example", "Ecco un esempio di sottotitoli",
     "Este es un ejemplo de subtítulos"),
    ("Projet enregistré : projets/{name}", "Project saved: projets/{name}", "Progetto salvato: projets/{name}",
     "Proyecto guardado: projets/{name}"),
    ("Choisis un fichier de projet .json.", "Choose a .json project file.", "Scegli un file di progetto .json.",
     "Elige un archivo de proyecto .json."),
    ("Modèle enregistré : templates/{name}.json", "Template saved: templates/{name}.json",
     "Modello salvato: templates/{name}.json", "Plantilla guardada: templates/{name}.json"),
    ("Choisis un modèle enregistré.", "Choose a saved template.", "Scegli un modello salvato.",
     "Elige una plantilla guardada."),
    ("Les réglages actuels de l'onglet Montage serviront de modèle.",
     "The current settings of the Editor tab will be used as the template.",
     "Le impostazioni attuali della scheda Montaggio verranno usate come modello.",
     "Los ajustes actuales de la pestaña Edición se usarán como plantilla."),
    ("Modèle {name} ({fmt}).", "Template {name} ({fmt}).", "Modello {name} ({fmt}).", "Plantilla {name} ({fmt})."),
    ("Modèle illisible : {e}", "Unreadable template: {e}", "Modello illeggibile: {e}", "Plantilla ilegible: {e}"),
    ("Ajoute le fichier CSV de la série.", "Add the batch CSV file.", "Aggiungi il file CSV della serie.",
     "Añade el archivo CSV de la serie."),
    ("Aucune ligne à traiter.", "No rows to process.", "Nessuna riga da elaborare.", "No hay filas que procesar."),
    ("{ok}/{n} vidéos dans {out}", "{ok}/{n} videos in {out}", "{ok}/{n} video in {out}", "{ok}/{n} vídeos en {out}"),
    ("Ajoute une vidéo ou une image.", "Add a video or an image.", "Aggiungi un video o un'immagine.",
     "Añade un vídeo o una imagen."),
    ("Ajoute une vidéo.", "Add a video.", "Aggiungi un video.", "Añade un vídeo."),
    ("Whisper n'est pas installé. Lance : pip install faster-whisper",
     "Whisper is not installed. Run: pip install faster-whisper",
     "Whisper non è installato. Esegui: pip install faster-whisper",
     "Whisper no está instalado. Ejecuta: pip install faster-whisper"),
    ("Ajoute un fichier audio ou vidéo.", "Add an audio or video file.", "Aggiungi un file audio o video.",
     "Añade un archivo de audio o vídeo."),
    ("Transcription en cours (le premier lancement télécharge le modèle)",
     "Transcribing (the first run downloads the model)",
     "Trascrizione in corso (al primo avvio viene scaricato il modello)",
     "Transcribiendo (la primera vez se descarga el modelo)"),

    # ---- messages du moteur (core/)
    ("Analyse des médias", "Analyzing media", "Analisi dei file", "Analizando los archivos"),
    ("Préparation du segment {i}/{n}", "Preparing segment {i}/{n}", "Preparazione del segmento {i}/{n}",
     "Preparando el segmento {i}/{n}"),
    ("Assemblage", "Assembling", "Assemblaggio", "Montaje"),
    ("Rendu final", "Final render", "Rendering finale", "Renderizado final"),
    ("Terminé", "Done", "Fatto", "Terminado"),
    ("⚠ Segment ignoré (durée nulle) : {name}", "⚠ Segment skipped (zero length): {name}",
     "⚠ Segmento ignorato (durata nulla): {name}", "⚠ Segmento omitido (duración nula): {name}"),
    ("✂ {name} : {n} morceaux, {gain:.1f} s de silence retirés",
     "✂ {name}: {n} pieces, {gain:.1f} s of silence removed",
     "✂ {name}: {n} parti, {gain:.1f} s di silenzio rimossi",
     "✂ {name}: {n} fragmentos, {gain:.1f} s de silencio eliminados"),
    ("⚠ Fichier ignoré dans la timeline (audio ou inconnu) : {name}",
     "⚠ File skipped in the timeline (audio or unknown): {name}",
     "⚠ File ignorato nella timeline (audio o sconosciuto): {name}",
     "⚠ Archivo omitido en la línea de tiempo (audio o desconocido): {name}"),
    ("🖼 {n} images calées sur la voix off : {per:.2f} s chacune",
     "🖼 {n} images synced to the voice-over: {per:.2f} s each",
     "🖼 {n} immagini sincronizzate sulla voce fuori campo: {per:.2f} s ciascuna",
     "🖼 {n} imágenes ajustadas a la voz en off: {per:.2f} s cada una"),
    ("⚠ Whisper non installé (pip install faster-whisper) : sous-titres ignorés",
     "⚠ Whisper not installed (pip install faster-whisper): subtitles skipped",
     "⚠ Whisper non installato (pip install faster-whisper): sottotitoli ignorati",
     "⚠ Whisper no instalado (pip install faster-whisper): subtítulos omitidos"),
    ("⚠ Encodeur GPU indisponible, nouvel essai avec le CPU (x264)",
     "⚠ GPU encoder unavailable, retrying with the CPU (x264)",
     "⚠ Encoder GPU non disponibile, nuovo tentativo con la CPU (x264)",
     "⚠ Codificador GPU no disponible, reintentando con la CPU (x264)"),
    ("Média introuvable : {q}", "Media not found: {q}", "File non trovato: {q}", "Archivo no encontrado: {q}"),
    ("✅ {name}.mp4  ({dur:.1f} s, rendu en {sec:.0f} s)", "✅ {name}.mp4  ({dur:.1f} s, rendered in {sec:.0f} s)",
     "✅ {name}.mp4  ({dur:.1f} s, renderizzato in {sec:.0f} s)",
     "✅ {name}.mp4  ({dur:.1f} s, renderizado en {sec:.0f} s)"),
    ("FFmpeg introuvable. Lance : pip install imageio-ffmpeg", "FFmpeg not found. Run: pip install imageio-ffmpeg",
     "FFmpeg non trovato. Esegui: pip install imageio-ffmpeg",
     "FFmpeg no encontrado. Ejecuta: pip install imageio-ffmpeg"),
    ("Fichier introuvable : {path}", "File not found: {path}", "File non trovato: {path}",
     "Archivo no encontrado: {path}"),
    ("FFmpeg a échoué (code {code}) :\n{msg}", "FFmpeg failed (code {code}):\n{msg}",
     "FFmpeg non è riuscito (codice {code}):\n{msg}", "FFmpeg ha fallado (código {code}):\n{msg}"),
    # ---- voix off (ElevenLabs / Piper)
    ("Gratuit, local (Kokoro, Piper)", "Free, local (Kokoro, Piper)", "Gratuito, locale (Kokoro, Piper)",
     "Gratis, local (Kokoro, Piper)"),
    ("Siwis — femme, français · Kokoro ★", "Siwis — female, French · Kokoro ★", "Siwis — donna, francese · Kokoro ★",
     "Siwis — mujer, francés · Kokoro ★"),
    ("Sara — femme, italien · Kokoro ★", "Sara — female, Italian · Kokoro ★", "Sara — donna, italiano · Kokoro ★",
     "Sara — mujer, italiano · Kokoro ★"),
    ("Nicola — homme, italien · Kokoro ★", "Nicola — male, Italian · Kokoro ★", "Nicola — uomo, italiano · Kokoro ★",
     "Nicola — hombre, italiano · Kokoro ★"),
    ("Dora — femme, espagnol · Kokoro ★", "Dora — female, Spanish · Kokoro ★", "Dora — donna, spagnolo · Kokoro ★",
     "Dora — mujer, español · Kokoro ★"),
    ("Alex — homme, espagnol · Kokoro ★", "Alex — male, Spanish · Kokoro ★", "Alex — uomo, spagnolo · Kokoro ★",
     "Alex — hombre, español · Kokoro ★"),
    ("Heart — femme, anglais US · Kokoro ★", "Heart — female, US English · Kokoro ★",
     "Heart — donna, inglese US · Kokoro ★", "Heart — mujer, inglés EE. UU. · Kokoro ★"),
    ("Michael — homme, anglais US · Kokoro ★", "Michael — male, US English · Kokoro ★",
     "Michael — uomo, inglese US · Kokoro ★", "Michael — hombre, inglés EE. UU. · Kokoro ★"),
    ("Emma — femme, anglais UK · Kokoro ★", "Emma — female, UK English · Kokoro ★",
     "Emma — donna, inglese UK · Kokoro ★", "Emma — mujer, inglés británico · Kokoro ★"),
    ("George — homme, anglais UK · Kokoro ★", "George — male, UK English · Kokoro ★",
     "George — uomo, inglese UK · Kokoro ★", "George — hombre, inglés británico · Kokoro ★"),
    ("le premier usage télécharge les voix Kokoro (132 Mo)", "first use downloads the Kokoro voices (132 MB)",
     "il primo utilizzo scarica le voci Kokoro (132 MB)", "el primer uso descarga las voces Kokoro (132 MB)"),
    ("**Voix locales** : gratuites, hors ligne. Les voix **Kokoro ★** sont les plus naturelles (français, italien, "
     "espagnol, anglais) ; les voix **Piper** sont plus légères et plus rapides. Chaque voix est téléchargée au "
     "premier usage.",
     "**Local voices**: free, offline. **Kokoro ★** voices sound the most natural (French, Italian, Spanish, "
     "English); **Piper** voices are lighter and faster. Each voice is downloaded on first use.",
     "**Voci locali**: gratuite, offline. Le voci **Kokoro ★** sono le più naturali (francese, italiano, spagnolo, "
     "inglese); le voci **Piper** sono più leggere e veloci. Ogni voce viene scaricata al primo utilizzo.",
     "**Voces locales**: gratis, sin conexión. Las voces **Kokoro ★** son las más naturales (francés, italiano, "
     "español, inglés); las voces **Piper** son más ligeras y rápidas. Cada voz se descarga en el primer uso."),
    ("Ta version de sherpa-onnx est trop ancienne pour les voix Kokoro.",
     "Your sherpa-onnx version is too old for the Kokoro voices.",
     "La tua versione di sherpa-onnx è troppo vecchia per le voci Kokoro.",
     "Tu versión de sherpa-onnx es demasiado antigua para las voces Kokoro."),
    ("Mets à jour le moteur de voix : {cmd}", "Update the voice engine: {cmd}", "Aggiorna il motore vocale: {cmd}",
     "Actualiza el motor de voz: {cmd}"),
    ("Le fichier de voix téléchargé est abîmé ou modifié (empreinte différente). Réessaie ; si le problème "
     "continue, vérifie ta connexion.",
     "The downloaded voice file is damaged or modified (fingerprint mismatch). Try again; if the problem persists, "
     "check your connection.",
     "Il file della voce scaricato è danneggiato o modificato (impronta diversa). Riprova; se il problema continua, "
     "controlla la connessione.",
     "El archivo de voz descargado está dañado o modificado (huella distinta). Vuelve a intentarlo; si el problema "
     "continúa, revisa tu conexión."),
    ("ElevenLabs (API)", "ElevenLabs (API)", "ElevenLabs (API)", "ElevenLabs (API)"),
    ("Pierre — homme, français", "Pierre — male, French", "Pierre — uomo, francese", "Pierre — hombre, francés"),
    ("Tom — homme, français", "Tom — male, French", "Tom — uomo, francese", "Tom — hombre, francés"),
    ("Jessica — femme, français", "Jessica — female, French", "Jessica — donna, francese", "Jessica — mujer, francés"),
    ("Siwis — femme, français", "Siwis — female, French", "Siwis — donna, francese", "Siwis — mujer, francés"),
    ("LibriTTS — homme, anglais", "LibriTTS — male, English", "LibriTTS — uomo, inglese", "LibriTTS — hombre, inglés"),
    ("DaveFX — homme, espagnol", "DaveFX — male, Spanish", "DaveFX — uomo, spagnolo", "DaveFX — hombre, español"),
    ("Sharvard — homme, espagnol", "Sharvard — male, Spanish", "Sharvard — uomo, spagnolo", "Sharvard — hombre, español"),
    ("Sharvard — femme, espagnol", "Sharvard — female, Spanish", "Sharvard — donna, spagnolo", "Sharvard — mujer, español"),
    ("Choisis une voix ElevenLabs (bouton « Charger mes voix »).",
     "Choose an ElevenLabs voice (“Load my voices” button).",
     "Scegli una voce ElevenLabs (pulsante «Carica le mie voci»).",
     "Elige una voz de ElevenLabs (botón «Cargar mis voces»)."),
    ("{n} voix trouvées sur ton compte ElevenLabs.", "{n} voices found on your ElevenLabs account.",
     "{n} voci trovate sul tuo account ElevenLabs.", "{n} voces encontradas en tu cuenta de ElevenLabs."),
    ("Licence du modèle : {lic} (détails dans TIERS.md)", "Model licence: {lic} (details in TIERS.md)",
     "Licenza del modello: {lic} (dettagli in TIERS.md)", "Licencia del modelo: {lic} (detalles en TIERS.md)"),
    ("Écris le texte de la voix off.", "Write the voice-over text.", "Scrivi il testo della voce fuori campo.",
     "Escribe el texto de la voz en off."),
    ("Création de la voix ({n} scène(s))", "Creating the voice ({n} scene(s))", "Creazione della voce ({n} scena/e)",
     "Creando la voz ({n} escena(s))"),
    ("le premier usage télécharge la voix", "first use downloads the voice", "il primo utilizzo scarica la voce",
     "el primer uso descarga la voz"),
    ("✅ Voix créée : {dur:.1f} s, {n} scène(s)", "✅ Voice created: {dur:.1f} s, {n} scene(s)",
     "✅ Voce creata: {dur:.1f} s, {n} scena/e", "✅ Voz creada: {dur:.1f} s, {n} escena(s)"),
    ("   scène {i} : {dur:.2f} s", "   scene {i}: {dur:.2f} s", "   scena {i}: {dur:.2f} s", "   escena {i}: {dur:.2f} s"),
    ("Sous-titres : minutage exact (ElevenLabs)", "Subtitles: exact timing (ElevenLabs)",
     "Sottotitoli: tempi esatti (ElevenLabs)", "Subtítulos: tiempos exactos (ElevenLabs)"),
    ("Sous-titres : minutage estimé", "Subtitles: estimated timing", "Sottotitoli: tempi stimati",
     "Subtítulos: tiempos estimados"),
    ("Génère d'abord une voix.", "Generate a voice first.", "Genera prima una voce.", "Genera primero una voz."),
    ("Voix off et sous-titres envoyés dans l'onglet Montage.", "Voice-over and subtitles sent to the Editor tab.",
     "Voce fuori campo e sottotitoli inviati alla scheda Montaggio.",
     "Voz en off y subtítulos enviados a la pestaña Edición."),
    ("Ajoute la vidéo et la nouvelle voix (ou génère-en une au-dessus).",
     "Add the video and the new voice (or generate one above).",
     "Aggiungi il video e la nuova voce (o generane una qui sopra).",
     "Añade el vídeo y la nueva voz (o genera una arriba)."),
    ("Écris le texte, choisis une voix, génère. Sépare les scènes par une ligne `---` : une piste par scène + une piste "
     "complète + les sous-titres `.srt`.",
     "Write the text, choose a voice, generate. Separate scenes with a `---` line: one track per scene + a full track "
     "+ the `.srt` subtitles.",
     "Scrivi il testo, scegli una voce, genera. Separa le scene con una riga `---`: una traccia per scena + una "
     "traccia completa + i sottotitoli `.srt`.",
     "Escribe el texto, elige una voz y genera. Separa las escenas con una línea `---`: una pista por escena + una "
     "pista completa + los subtítulos `.srt`."),
    ("Texte de la voix off", "Voice-over text", "Testo della voce fuori campo", "Texto de la voz en off"),
    ("15 janvier 1919. Boston.\n---\nDans le quartier du North End, une cuve géante domine le port.",
     "January 15, 1919. Boston.\n---\nIn the North End, a giant tank towers over the harbour.",
     "15 gennaio 1919. Boston.\n---\nNel quartiere del North End, un enorme serbatoio domina il porto.",
     "15 de enero de 1919. Boston.\n---\nEn el barrio del North End, un tanque gigante domina el puerto."),
    ("Nom", "Name", "Nome", "Nombre"),
    ("Pause entre scènes (s)", "Pause between scenes (s)", "Pausa tra le scene (s)", "Pausa entre escenas (s)"),
    ("Générer la voix", "Generate the voice", "Genera la voce", "Generar la voz"),
    ("Écoute", "Listen", "Ascolto", "Escuchar"),
    ("Utiliser dans l'onglet Montage (voix + sous-titres)", "Use in the Editor tab (voice + subtitles)",
     "Usa nella scheda Montaggio (voce + sottotitoli)", "Usar en la pestaña Edición (voz + subtítulos)"),
    ("Fichiers (piste complète, .srt, une piste par scène)", "Files (full track, .srt, one track per scene)",
     "File (traccia completa, .srt, una traccia per scena)", "Archivos (pista completa, .srt, una pista por escena)"),
    ("Moteur", "Engine", "Motore", "Motor"),
    ("Vitesse", "Speed", "Velocità", "Velocidad"),
    ("**Piper** : gratuit, hors ligne. La voix est téléchargée au premier usage.",
     "**Piper**: free, offline. The voice is downloaded on first use.",
     "**Piper**: gratuito, offline. La voce viene scaricata al primo utilizzo.",
     "**Piper**: gratis, sin conexión. La voz se descarga en el primer uso."),
    ("Voix", "Voice", "Voce", "Voz"),
    ("Hauteur (demi-tons, négatif = plus grave)", "Pitch (semitones, negative = deeper)",
     "Tono (semitoni, negativo = più grave)", "Tono (semitonos, negativo = más grave)"),
    ("**ElevenLabs** : voix très naturelles et voix clonées. Payant, consomme tes crédits. "
     "Clé : elevenlabs.io → Profile → API Keys.",
     "**ElevenLabs**: very natural voices and cloned voices. Paid, uses your credits. "
     "Key: elevenlabs.io → Profile → API Keys.",
     "**ElevenLabs**: voci molto naturali e voci clonate. A pagamento, consuma i tuoi crediti. "
     "Chiave: elevenlabs.io → Profile → API Keys.",
     "**ElevenLabs**: voces muy naturales y voces clonadas. De pago, consume tus créditos. "
     "Clave: elevenlabs.io → Profile → API Keys."),
    ("Clé API", "API key", "Chiave API", "Clave API"),
    ("Mémoriser la clé sur ce PC (voix_config.json)", "Remember the key on this PC (voix_config.json)",
     "Memorizza la chiave su questo PC (voix_config.json)", "Recordar la clave en este PC (voix_config.json)"),
    ("Charger mes voix", "Load my voices", "Carica le mie voci", "Cargar mis voces"),
    ("Stabilité (bas = plus expressif)", "Stability (low = more expressive)", "Stabilità (basso = più espressivo)",
     "Estabilidad (bajo = más expresivo)"),
    ("Fidélité à la voix", "Voice similarity", "Fedeltà alla voce", "Fidelidad a la voz"),
    ("Style / exagération", "Style / exaggeration", "Stile / enfasi", "Estilo / exageración"),
    ("Remplacer la voix d'un clip existant", "Replace the voice of an existing clip",
     "Sostituisci la voce di una clip esistente", "Reemplazar la voz de un clip existente"),
    ("Pour une scène générée avec la mauvaise voix : la voix d'origine est retirée et la nouvelle est posée au moment "
     "choisi, au même volume qu'un clip de référence.",
     "For a scene generated with the wrong voice: the original voice is removed and the new one is placed at the "
     "chosen time, at the same volume as a reference clip.",
     "Per una scena generata con la voce sbagliata: la voce originale viene rimossa e la nuova viene inserita al "
     "momento scelto, allo stesso volume di una clip di riferimento.",
     "Para una escena generada con la voz equivocada: se quita la voz original y se coloca la nueva en el momento "
     "elegido, al mismo volumen que un clip de referencia."),
    ("Clip vidéo", "Video clip", "Clip video", "Clip de vídeo"),
    ("Nouvelle voix (vide = dernière voix générée)", "New voice (empty = last generated voice)",
     "Nuova voce (vuoto = ultima voce generata)", "Nueva voz (vacío = última voz generada)"),
    ("Clip de référence pour le volume (optionnel)", "Reference clip for volume (optional)",
     "Clip di riferimento per il volume (facoltativa)", "Clip de referencia para el volumen (opcional)"),
    ("Début de la voix (s)", "Voice start (s)", "Inizio della voce (s)", "Inicio de la voz (s)"),
    ("Garder le son d'origine (ambiance)", "Keep the original sound (ambience)", "Mantieni il suono originale (ambiente)",
     "Conservar el sonido original (ambiente)"),
    ("Remplacer", "Replace", "Sostituisci", "Reemplazar"),
    ("Créer la voix off à partir de la colonne « texte » (réglages de l'onglet Voix off)",
     "Create the voice-over from the “texte” column (Voice-over tab settings)",
     "Crea la voce fuori campo dalla colonna «texte» (impostazioni della scheda Voce fuori campo)",
     "Crear la voz en off a partir de la columna «texte» (ajustes de la pestaña Voz en off)"),
    ("création de la voix off", "creating the voice-over", "creazione della voce fuori campo", "creando la voz en off"),
    ("🎙 {name} : voix off générée ({dur:.1f} s)", "🎙 {name}: voice-over generated ({dur:.1f} s)",
     "🎙 {name}: voce fuori campo generata ({dur:.1f} s)", "🎙 {name}: voz en off generada ({dur:.1f} s)"),
    ("Clé API ElevenLabs manquante (onglet Voix off, ou variable ELEVENLABS_API_KEY).",
     "ElevenLabs API key missing (Voice-over tab, or ELEVENLABS_API_KEY variable).",
     "Chiave API ElevenLabs mancante (scheda Voce fuori campo, o variabile ELEVENLABS_API_KEY).",
     "Falta la clave API de ElevenLabs (pestaña Voz en off, o variable ELEVENLABS_API_KEY)."),
    ("clé API invalide", "invalid API key", "chiave API non valida", "clave API no válida"),
    ("crédits insuffisants", "insufficient credits", "crediti insufficienti", "créditos insuficientes"),
    ("trop de requêtes, réessaie dans un instant", "too many requests, try again in a moment",
     "troppe richieste, riprova tra poco", "demasiadas solicitudes, inténtalo de nuevo en un momento"),
    ("ElevenLabs a refusé la requête ({code}) : {detail}", "ElevenLabs refused the request ({code}): {detail}",
     "ElevenLabs ha rifiutato la richiesta ({code}): {detail}", "ElevenLabs rechazó la solicitud ({code}): {detail}"),
    ("Impossible de joindre ElevenLabs : {reason}", "Cannot reach ElevenLabs: {reason}",
     "Impossibile raggiungere ElevenLabs: {reason}", "No se puede conectar con ElevenLabs: {reason}"),
    ("Le texte est vide.", "The text is empty.", "Il testo è vuoto.", "El texto está vacío."),
    # ---- recadrage de l'image et sous-titres intégrés à la vidéo
    ("recadrage_%", "crop_%", "ritaglio_%", "recorte_%"),
    ("Recadrer l'image", "Crop the frame", "Ritaglia l'inquadratura", "Recortar el encuadre"),
    ("Retire des bords de l'image (en %). Le recadrage est enregistré avec l'extrait quand tu l'ajoutes à la "
     "timeline (colonne recadrage_% : gauche/haut/droite/bas, modifiable).",
     "Removes edges of the frame (in %). The crop is saved with the clip when you add it to the timeline "
     "(crop_% column: left/top/right/bottom, editable).",
     "Rimuove i bordi dell'immagine (in %). Il ritaglio viene salvato con la clip quando la aggiungi alla "
     "timeline (colonna ritaglio_%: sinistra/alto/destra/basso, modificabile).",
     "Quita bordes de la imagen (en %). El recorte se guarda con el fragmento al añadirlo a la línea de tiempo "
     "(columna recorte_%: izquierda/arriba/derecha/abajo, editable)."),
    ("Gauche (%)", "Left (%)", "Sinistra (%)", "Izquierda (%)"),
    ("Haut (%)", "Top (%)", "Alto (%)", "Arriba (%)"),
    ("Droite (%)", "Right (%)", "Destra (%)", "Derecha (%)"),
    ("Bas (%)", "Bottom (%)", "Basso (%)", "Abajo (%)"),
    ("Proportions", "Aspect ratio", "Proporzioni", "Proporciones"),
    ("libre", "free", "libero", "libre"),
    ("Réinitialiser", "Reset", "Reimposta", "Restablecer"),
    ("vidéo", "video track", "traccia del video", "pista del vídeo"),
    ("Langue (Whisper, piste de la vidéo)", "Language (Whisper, video track)", "Lingua (Whisper, traccia del video)",
     "Idioma (Whisper, pista del vídeo)"),
    ("sous-titres : {langs}", "subtitles: {langs}", "sottotitoli: {langs}", "subtítulos: {langs}"),
    ("Recadrage invalide : « {v} » (attendu : gauche/haut/droite/bas en %, ex. 10/0/10/0)",
     "Invalid crop: “{v}” (expected: left/top/right/bottom in %, e.g. 10/0/10/0)",
     "Ritaglio non valido: «{v}» (atteso: sinistra/alto/destra/basso in %, es. 10/0/10/0)",
     "Recorte no válido: «{v}» (se espera: izquierda/arriba/derecha/abajo en %, p. ej. 10/0/10/0)"),
    # ---- onglet Classement (app.py)
    ("Classement", "Ranking", "Classifica", "Clasificación"),
    ("Un Short « Top N » : un titre, une liste numérotée qui se remplit clip après clip, le clip en cours dans un cadre "
     "avec son rang. N'utilise que des clips dont tu as les droits ou l'autorisation, et crédite la source.",
     "A “Top N” Short: a title, a numbered list that fills up clip after clip, and the current clip in a frame with "
     "its rank. Only use clips you have the rights or permission to use, and credit the source.",
     "Uno Short «Top N»: un titolo, una lista numerata che si riempie clip dopo clip, la clip in corso in una cornice "
     "con la sua posizione. Usa solo clip di cui hai i diritti o l'autorizzazione, e cita la fonte.",
     "Un Short «Top N»: un título, una lista numerada que se llena clip tras clip y el clip actual en un marco con su "
     "puesto. Usa solo clips de los que tengas los derechos o la autorización, y cita la fuente."),
    ("Clips", "Clips", "Clip", "Clips"),
    ("Importer des clips (vidéos ou images)", "Import clips (videos or images)", "Importa clip (video o immagini)",
     "Importar clips (vídeos o imágenes)"),
    ("rang", "rank", "posizione", "puesto"),
    ("titre", "title", "titolo", "título"),
    ("crédit", "credit", "crediti", "crédito"),
    ("Le n° 1 est la première ligne. Début et fin (s) sont facultatifs ; clique sur une ligne pour la sélectionner.",
     "No. 1 is the first row. Start and end (s) are optional; click a row to select it.",
     "Il n. 1 è la prima riga. Inizio e fine (s) sono facoltativi; clicca una riga per selezionarla.",
     "El n.º 1 es la primera fila. Inicio y fin (s) son opcionales; haz clic en una fila para seleccionarla."),
    ("Rang sélectionné", "Selected rank", "Posizione selezionata", "Puesto seleccionado"),
    ("Monter", "Move up", "Sposta su", "Subir"),
    ("Descendre", "Move down", "Sposta giù", "Bajar"),
    ("Supprimer", "Delete", "Elimina", "Eliminar"),
    ("Mélanger", "Shuffle", "Mescola", "Mezclar"),
    ("Importe de 2 à 10 clips, puis donne un titre à chaque rang.", "Import 2 to 10 clips, then give each rank a title.",
     "Importa da 2 a 10 clip, poi dai un titolo a ogni posizione.",
     "Importa de 2 a 10 clips y luego da un título a cada puesto."),
    ("Rang affiché", "Rank shown", "Posizione mostrata", "Puesto mostrado"),
    ("Titre et style", "Title and style", "Titolo e stile", "Título y estilo"),
    ("Le top 5 des plus beaux buts", "Top 5 most beautiful goals", "I 5 gol più belli", "Los 5 goles más bonitos"),
    ("Entrée : passer à la ligne (titre sur deux lignes).", "Enter: new line (two-line title).",
     "Invio: va a capo (titolo su due righe).", "Intro: salto de línea (título en dos líneas)."),
    ("Mots à surligner", "Words to highlight", "Parole da evidenziare", "Palabras a resaltar"),
    ("Préréglage", "Preset", "Preimpostazione", "Preajuste"),
    ("Néon sombre", "Dark neon", "Neon scuro", "Neón oscuro"),
    ("Clair", "Light", "Chiaro", "Claro"),
    ("Brut rouge", "Raw red", "Rosso crudo", "Rojo crudo"),
    ("Podium", "Podium", "Podio", "Podio"),
    ("Surlignage 2", "Highlight 2", "Evidenziazione 2", "Resaltado 2"),
    ("Un mot surligné sur deux (même couleur : désactivé).", "Every other highlighted word (same colour: off).",
     "Una parola evidenziata su due (stesso colore: disattivato).",
     "Una de cada dos palabras resaltadas (mismo color: desactivado)."),
    ("Position du badge", "Badge position", "Posizione del badge", "Posición de la insignia"),
    ("Panneau derrière la liste", "Panel behind the list", "Pannello dietro la lista", "Panel detrás de la lista"),
    ("Quand la liste est posée sur la vidéo.", "When the list sits on top of the video.",
     "Quando la lista è sopra il video.", "Cuando la lista está sobre el vídeo."),
    ("Numéros colorés (or, argent, bronze)", "Coloured numbers (gold, silver, bronze)",
     "Numeri colorati (oro, argento, bronzo)", "Números de colores (oro, plata, bronce)"),
    ("Taille des libellés (× numéros)", "Label size (× numbers)", "Dimensione delle etichette (× numeri)",
     "Tamaño de las etiquetas (× números)"),
    ("Libellés en majuscules", "Labels in capitals", "Etichette in maiuscolo", "Etiquetas en mayúsculas"),
    ("Libellés en italique", "Labels in italics", "Etichette in corsivo", "Etiquetas en cursiva"),
    ("Mise en page", "Layout", "Impaginazione", "Diseño"),
    ("Ordre de passage", "Playing order", "Ordine di passaggio", "Orden de aparición"),
    ("décroissant : compte à rebours, le n° 1 passe en dernier", "descending: countdown, No. 1 comes last",
     "decrescente: conto alla rovescia, il n. 1 arriva per ultimo",
     "descendente: cuenta atrás, el n.º 1 sale el último"),
    ("Durée max par clip (s)", "Max length per clip (s)", "Durata massima per clip (s)", "Duración máx. por clip (s)"),
    ("Police, tailles et couleurs", "Font, sizes and colours", "Carattere, dimensioni e colori",
     "Fuente, tamaños y colores"),
    ("Taille du titre", "Title size", "Dimensione del titolo", "Tamaño del título"),
    ("Taille de la liste", "List size", "Dimensione della lista", "Tamaño de la lista"),
    ("Rangs à venir", "Upcoming ranks", "Posizioni in arrivo", "Puestos por venir"),
    ("Badge", "Badge", "Badge", "Insignia"),
    ("Épaisseur du contour", "Outline thickness", "Spessore del contorno", "Grosor del contorno"),
    ("Musique (facultatif)", "Music (optional)", "Musica (facoltativa)", "Música (opcional)"),
    ("Volume de la musique", "Music volume", "Volume della musica", "Volumen de la música"),
    ("Aperçu rapide (vidéo)", "Quick preview (video)", "Anteprima rapida (video)", "Vista previa rápida (vídeo)"),
    ("Exporter", "Export", "Esporta", "Exportar"),
    ("Enregistrer le classement", "Save ranking", "Salva la classifica", "Guardar la clasificación"),
    ("Charger un classement", "Load a ranking", "Carica una classifica", "Cargar una clasificación"),
    ("Classement enregistré (.json)", "Saved ranking (.json)", "Classifica salvata (.json)",
     "Clasificación guardada (.json)"),
    ("Un classement contient au plus {max} clips : les clips en trop sont ignorés.",
     "A ranking contains at most {max} clips: the extra clips are ignored.",
     "Una classifica contiene al massimo {max} clip: quelle in più vengono ignorate.",
     "Una clasificación contiene como máximo {max} clips: los que sobran se ignoran."),
    ("**{n} clips · {d:.1f} s au total**", "**{n} clips · {d:.1f} s in total**", "**{n} clip · {d:.1f} s in totale**",
     "**{n} clips · {d:.1f} s en total**"),
    ("Rendu du classement", "Rendering the ranking", "Rendering della classifica", "Renderizando la clasificación"),
    ("Classement créé : {name}", "Ranking created: {name}", "Classifica creata: {name}",
     "Clasificación creada: {name}"),
    ("Classement enregistré : {name}", "Ranking saved: {name}", "Classifica salvata: {name}",
     "Clasificación guardada: {name}"),
    ("Choisis un fichier de classement .json.", "Choose a ranking .json file.", "Scegli un file di classifica .json.",
     "Elige un archivo de clasificación .json."),
    # ---- mode Classement (core/ranking.py)
    ("décroissant", "descending", "decrescente", "descendente"),
    ("croissant", "ascending", "crescente", "ascendente"),
    ("liste à gauche", "list on the left", "lista a sinistra", "lista a la izquierda"),
    ("liste en haut", "list at the top", "lista in alto", "lista arriba"),
    ("plein écran", "full screen", "schermo intero", "pantalla completa"),
    ("bandeau", "banner", "banda", "banda superior"),
    ("coin du clip", "clip corner", "angolo della clip", "esquina del clip"),
    ("à côté du titre", "next to the title", "accanto al titolo", "junto al título"),
    ("Position du badge inconnue : « {v} » (choix : {choix}).", "Unknown badge position: “{v}” (choices: {choix}).",
     "Posizione del badge sconosciuta: «{v}» (scelte: {choix}).",
     "Posición de la insignia desconocida: «{v}» (opciones: {choix})."),
    ("Ordre inconnu : « {v} » (choix : {choix}).", "Unknown order: “{v}” (choices: {choix}).",
     "Ordine sconosciuto: «{v}» (scelte: {choix}).", "Orden desconocido: «{v}» (opciones: {choix})."),
    ("Mise en page inconnue : « {v} » (choix : {choix}).", "Unknown layout: “{v}” (choices: {choix}).",
     "Impaginazione sconosciuta: «{v}» (scelte: {choix}).", "Diseño desconocido: «{v}» (opciones: {choix})."),
    ("Un classement contient de {min} à {max} clips (ici : {n}).",
     "A ranking contains from {min} to {max} clips (here: {n}).",
     "Una classifica contiene da {min} a {max} clip (qui: {n}).",
     "Una clasificación contiene de {min} a {max} clips (aquí: {n})."),
    ("Rang {n} : fichier introuvable ({path}).", "Rank {n}: file not found ({path}).",
     "Posizione {n}: file non trovato ({path}).", "Puesto {n}: archivo no encontrado ({path})."),
    ("Rang {n} : « {name} » n'est ni une vidéo ni une image.", "Rank {n}: “{name}” is neither a video nor an image.",
     "Posizione {n}: «{name}» non è né un video né un'immagine.",
     "Puesto {n}: «{name}» no es ni un vídeo ni una imagen."),
    ("Rang {n} : extrait trop court ({d:.2f} s). Vérifie le début et la fin.",
     "Rank {n}: excerpt too short ({d:.2f} s). Check the start and end.",
     "Posizione {n}: estratto troppo corto ({d:.2f} s). Controlla inizio e fine.",
     "Puesto {n}: fragmento demasiado corto ({d:.2f} s). Revisa el inicio y el final."),
    ("Musique introuvable : {path}", "Music not found: {path}", "Musica non trovata: {path}",
     "Música no encontrada: {path}"),
    ("Préréglage inconnu : « {nom} » (choix : {choix}).", "Unknown preset: “{nom}” (choices: {choix}).",
     "Preimpostazione sconosciuta: «{nom}» (scelte: {choix}).", "Preajuste desconocido: «{nom}» (opciones: {choix})."),
    ("⚠ Durée totale : {d:.0f} s. Au-delà de 60 s, la vidéo risque de ne plus être considérée comme un Short.",
     "⚠ Total length: {d:.0f} s. Beyond 60 s, the video may no longer count as a Short.",
     "⚠ Durata totale: {d:.0f} s. Oltre 60 s, il video potrebbe non essere più considerato uno Short.",
     "⚠ Duración total: {d:.0f} s. Más allá de 60 s, el vídeo podría dejar de considerarse un Short."),
    ("Cadre invalide : « {v} » (attendu : x/y/largeur/hauteur en %, ex. 40/20/60/60)",
     "Invalid frame: “{v}” (expected: x/y/width/height in %, e.g. 40/20/60/60)",
     "Cornice non valida: «{v}» (atteso: x/y/larghezza/altezza in %, es. 40/20/60/60)",
     "Marco no válido: «{v}» (se espera: x/y/ancho/alto en %, p. ej. 40/20/60/60)"),
    ("⚠ Aucune piste de sous-titres dans {name}", "⚠ No subtitle track in {name}",
     "⚠ Nessuna traccia di sottotitoli in {name}", "⚠ No hay pista de subtítulos en {name}"),
    ("⚠ Sous-titres en image dans {name} : non pris en charge, utilise Whisper",
     "⚠ Image-based subtitles in {name}: not supported, use Whisper",
     "⚠ Sottotitoli in formato immagine in {name}: non supportati, usa Whisper",
     "⚠ Subtítulos en imagen en {name}: no compatibles, usa Whisper"),
    ("💬 {n} sous-titres repris de {name} (piste {lang})", "💬 {n} subtitles taken from {name} ({lang} track)",
     "💬 {n} sottotitoli presi da {name} (traccia {lang})", "💬 {n} subtítulos tomados de {name} (pista {lang})"),
    # ---- convertisseur de temps, effacement de logo, logo FilCutPush
    ("Convertisseur de temps", "Time converter", "Convertitore di tempo", "Conversor de tiempo"),
    ("Durée à convertir", "Duration to convert", "Durata da convertire", "Duración a convertir"),
    ("Secondes", "Seconds", "Secondi", "Segundos"),
    ("Minutes", "Minutes", "Minuti", "Minutos"),
    ("Heures", "Hours", "Ore", "Horas"),
    ("→ Début", "→ Start", "→ Inizio", "→ Inicio"),
    ("→ Fin", "→ End", "→ Fine", "→ Fin"),
    ("Format non reconnu. Exemples : 90 · 1:30 · 1:02:03 · 1h 2m 3s · 2,5 min",
     "Unrecognized format. Examples: 90 · 1:30 · 1:02:03 · 1h 2m 3s · 2.5 min",
     "Formato non riconosciuto. Esempi: 90 · 1:30 · 1:02:03 · 1h 2m 3s · 2,5 min",
     "Formato no reconocido. Ejemplos: 90 · 1:30 · 1:02:03 · 1h 2m 3s · 2,5 min"),
    ("Effacer un logo", "Remove a logo", "Rimuovi un logo", "Quitar un logo"),
    ("logo, filigrane, texte", "logo, watermark, text", "logo, filigrana, testo", "logo, marca de agua, texto"),
    ("Utilise cet outil uniquement sur des vidéos dont tu détiens les droits (par exemple pour retirer ton ancien logo).",
     "Only use this tool on videos you own the rights to (for example to remove your old logo).",
     "Usa questo strumento solo su video di cui possiedi i diritti (per esempio per togliere il tuo vecchio logo).",
     "Usa esta herramienta solo con vídeos de los que tengas los derechos (por ejemplo, para quitar tu antiguo logo)."),
    ("Zone rapide", "Quick area", "Zona rapida", "Zona rápida"),
    ("Méthode", "Method", "Metodo", "Método"),
    ("effacer", "erase", "cancella", "borrar"),
    ("flouter", "blur", "sfoca", "desenfocar"),
    ("Largeur (%)", "Width (%)", "Larghezza (%)", "Ancho (%)"),
    ("Hauteur (%)", "Height (%)", "Altezza (%)", "Alto (%)"),
    ("Aperçu", "Preview", "Anteprima", "Vista previa"),
    ("Zone choisie", "Selected area", "Zona scelta", "Zona elegida"),
    ("Après effacement", "After removal", "Dopo la rimozione", "Tras borrar"),
    ("Effacer sur toute la vidéo", "Remove from the whole video", "Rimuovi da tutto il video",
     "Quitar de todo el vídeo"),
    ("Logo FilCutPush", "FilCutPush logo", "Logo FilCutPush", "Logo FilCutPush"),
    ("ajouter ou enlever ton logo", "add or remove your logo", "aggiungi o togli il tuo logo",
     "añade o quita tu logo"),
    ("Action", "Action", "Azione", "Acción"),
    ("ajouter", "add", "aggiungi", "añadir"),
    ("enlever", "remove", "togli", "quitar"),
    ("Modèle de logo", "Logo style", "Tipo di logo", "Tipo de logo"),
    ("icône", "icon", "icona", "icono"),
    ("logo complet", "full logo", "logo completo", "logo completo"),
    ("Méthode (pour enlever)", "Method (to remove)", "Metodo (per togliere)", "Método (para quitar)"),
    ("Appliquer", "Apply", "Applica", "Aplicar"),
    ("Traitement de la vidéo", "Processing the video", "Elaborazione del video", "Procesando el vídeo"),
    ("Ce fichier n'est pas une vidéo : {name}", "This file is not a video: {name}", "Questo file non è un video: {name}",
     "Este archivo no es un vídeo: {name}"),
    ("✅ Logo FilCutPush ajouté : sa position est mémorisée dans la vidéo pour pouvoir l'enlever plus tard.",
     "✅ FilCutPush logo added: its position is stored in the video so it can be removed later.",
     "✅ Logo FilCutPush aggiunto: la sua posizione è memorizzata nel video per poterlo togliere in seguito.",
     "✅ Logo FilCutPush añadido: su posición se guarda en el vídeo para poder quitarlo más tarde."),
    ("✅ Logo FilCutPush enlevé (position exacte retrouvée dans la vidéo).",
     "✅ FilCutPush logo removed (exact position found in the video).",
     "✅ Logo FilCutPush tolto (posizione esatta ritrovata nel video).",
     "✅ Logo FilCutPush quitado (posición exacta encontrada en el vídeo)."),
    ("✅ Logo enlevé à la position choisie (cette vidéo ne contenait pas la position mémorisée : "
     "vérifie que position et taille correspondent).",
     "✅ Logo removed at the chosen position (this video had no stored position: check that position and size match).",
     "✅ Logo tolto nella posizione scelta (questo video non conteneva la posizione memorizzata: "
     "controlla che posizione e dimensione corrispondano).",
     "✅ Logo quitado en la posición elegida (este vídeo no tenía la posición guardada: "
     "comprueba que la posición y el tamaño coinciden)."),

    # ---- calques (incrustations, textes animés) et mouvement des images
    ("Calques", "Layers", "Livelli", "Capas"),
    ("incrustations et textes animés", "overlays and animated text", "sovrapposizioni e testi animati",
     "superposiciones y textos animados"),
    ("Par-dessus le montage, sous le titre et les sous-titres. Les heures sont celles de la vidéo finale ; "
     "« disparaît à » vide ou 0 = jusqu'à la fin.",
     "On top of the edit, below the title and subtitles. Times refer to the final video; "
     "empty or 0 “disappears at” = until the end.",
     "Sopra il montaggio, sotto il titolo e i sottotitoli. I tempi sono quelli del video finale; "
     "« scompare a » vuoto o 0 = fino alla fine.",
     "Encima del montaje, debajo del título y los subtítulos. Los tiempos son los del vídeo final; "
     "«desaparece en» vacío o 0 = hasta el final."),
    ("Image ou vidéo incrustée", "Image or video overlay", "Immagine o video sovrapposto",
     "Imagen o vídeo superpuesto"),
    ("Texte animé", "Animated text", "Testo animato", "Texto animado"),
    ("capture d'écran, sticker, photo ou vidéo (picture-in-picture, sans son)",
     "screenshot, sticker, photo or video (picture-in-picture, muted)",
     "screenshot, sticker, foto o video (picture-in-picture, senza audio)",
     "captura de pantalla, sticker, foto o vídeo (picture-in-picture, sin sonido)"),
    ("Entrée animée", "Entrance animation", "Entrata animata", "Entrada animada"),
    ("Position rapide", "Quick position", "Posizione rapida", "Posición rápida"),
    ("Centre X (%)", "Center X (%)", "Centro X (%)", "Centro X (%)"),
    ("Centre Y (%)", "Center Y (%)", "Centro Y (%)", "Centro Y (%)"),
    ("Ajouter l'incrustation", "Add overlay", "Aggiungi la sovrapposizione", "Añadir la superposición"),
    ("Ajouter le texte", "Add text", "Aggiungi il testo", "Añadir el texto"),
    ("Fond derrière le texte", "Background behind text", "Sfondo dietro il testo", "Fondo detrás del texto"),
    ("Abonne-toi !", "Subscribe!", "Iscriviti!", "¡Suscríbete!"),
    ("Une incrustation doit être une image ou une vidéo.", "An overlay must be an image or a video.",
     "Una sovrapposizione deve essere un'immagine o un video.", "Una superposición debe ser una imagen o un vídeo."),
    ("Écris le texte à afficher.", "Type the text to display.", "Scrivi il testo da mostrare.",
     "Escribe el texto que se mostrará."),
    ("⚠ Calque ignoré (hors de la vidéo ou durée nulle) : {name}",
     "⚠ Layer skipped (outside the video or zero duration): {name}",
     "⚠ Livello ignorato (fuori dal video o durata nulla): {name}",
     "⚠ Capa ignorada (fuera del vídeo o duración nula): {name}"),
    ("⚠ Calque ignoré (ni image ni vidéo) : {name}", "⚠ Layer skipped (neither image nor video): {name}",
     "⚠ Livello ignorato (né immagine né video): {name}", "⚠ Capa ignorada (ni imagen ni vídeo): {name}"),
    ("Aperçu du texte et des calques (instantané)", "Text and layers preview (instant)",
     "Anteprima di testi e livelli (istantanea)", "Vista previa de textos y capas (instantánea)"),
    ("Aperçu du titre, des sous-titres et des calques", "Title, subtitles and layers preview",
     "Anteprima di titolo, sottotitoli e livelli", "Vista previa del título, los subtítulos y las capas"),
    ("pour une seule image : colonne « mouvement » de la timeline",
     "for a single image: “motion” column of the timeline",
     "per una sola immagine: colonna « movimento » della timeline",
     "para una sola imagen: columna «movimiento» de la línea de tiempo"),
    ("Calque ajouté : visible de {s} s à {e} s.", "Layer added: visible from {s} s to {e} s.",
     "Livello aggiunto: visibile da {s} s a {e} s.", "Capa añadida: visible de {s} s a {e} s."),
    ("Calque ajouté : visible de {s} s jusqu'à la fin.", "Layer added: visible from {s} s until the end.",
     "Livello aggiunto: visibile da {s} s fino alla fine.", "Capa añadida: visible desde {s} s hasta el final."),
    ("Les champs servent à ajouter un nouveau calque. Pour changer un calque déjà ajouté (heures, position, "
     "couleur…), modifie sa ligne dans le tableau.",
     "The fields add a new layer. To change a layer already added (times, position, color…), edit its row in the "
     "table.",
     "I campi servono ad aggiungere un nuovo livello. Per cambiare un livello già aggiunto (tempi, posizione, "
     "colore…), modifica la sua riga nella tabella.",
     "Los campos sirven para añadir una capa nueva. Para cambiar una capa ya añadida (tiempos, posición, "
     "color…), modifica su fila en la tabla."),
    ("Couleur du texte", "Text color", "Colore del testo", "Color del texto"),
    ("clique sur le carré de couleur", "click the color square", "clicca sul quadrato colorato",
     "haz clic en el cuadrado de color"),
    ("Moment de l'aperçu (s)", "Preview time (s)", "Momento dell'anteprima (s)", "Momento de la vista previa (s)"),
    # ---- scènes animées (core/scenes.py)
    ("Scènes animées", "Animated scenes", "Scene animate", "Escenas animadas"),
    ("Des scènes animées prêtes à l'emploi : remplis les textes, regarde l'aperçu, crée la vidéo puis ajoute-la à "
     "la timeline. Mets un mot entre *étoiles* pour le colorer.",
     "Ready-made animated scenes: fill in the texts, check the preview, create the video, then add it to the "
     "timeline. Put a word between *asterisks* to color it.",
     "Scene animate pronte all'uso: compila i testi, guarda l'anteprima, crea il video e poi aggiungilo alla "
     "timeline. Metti una parola tra *asterischi* per colorarla.",
     "Escenas animadas listas para usar: rellena los textos, mira la vista previa, crea el vídeo y añádelo a la "
     "línea de tiempo. Pon una palabra entre *asteriscos* para colorearla."),
    ("Scène", "Scene", "Scena", "Escena"),
    ("Textes et média", "Texts and media", "Testi e media", "Textos y medio"),
    ("Aperçu et création", "Preview and creation", "Anteprima e creazione", "Vista previa y creación"),
    ("Type de scène", "Scene type", "Tipo di scena", "Tipo de escena"),
    ("carte titre", "title card", "scheda titolo", "tarjeta de título"),
    ("téléphone", "phone", "telefono", "teléfono"),
    ("écran final", "end screen", "schermata finale", "pantalla final"),
    ("Logo ou image qui arrive avec un rebond, étiquette, grand titre et trait de couleur. Idéal pour ouvrir une "
     "vidéo.",
     "Logo or image that bounces in, label, big title and a color line. Ideal to open a video.",
     "Logo o immagine che entra con un rimbalzo, etichetta, titolo grande e una linea colorata. Ideale per aprire "
     "un video.",
     "Logo o imagen que entra con un rebote, etiqueta, título grande y una línea de color. Ideal para abrir un vídeo."),
    ("Ta vidéo ou ton image dans un téléphone, avec un titre. Idéal pour montrer un extrait ou une appli.",
     "Your video or image inside a phone, with a title. Ideal to show a clip or an app.",
     "Il tuo video o la tua immagine dentro un telefono, con un titolo. Ideale per mostrare un estratto o un'app.",
     "Tu vídeo o tu imagen dentro de un teléfono, con un título. Ideal para mostrar un fragmento o una app."),
    ("Appel à l'action : titre, bouton qui se fait cliquer (« S'abonner » → « Abonné ») et badge « Lien en bio ».",
     "Call to action: title, a button that gets clicked (“Subscribe” → “Subscribed”) and a “Link in bio” badge.",
     "Invito all'azione: titolo, pulsante che viene cliccato (« Iscriviti » → « Iscritto ») e badge « Link in bio ».",
     "Llamada a la acción: título, botón que se pulsa («Suscribirse» → «Suscrito») y distintivo «Link en la bio»."),
    ("Durée (s)", "Duration (s)", "Durata (s)", "Duración (s)"),
    ("Étiquette (petit texte au-dessus du titre)", "Label (small text above the title)",
     "Etichetta (piccolo testo sopra il titolo)", "Etiqueta (texto pequeño encima del título)"),
    ("Épisode 1", "Episode 1", "Episodio 1", "Episodio 1"),
    ("Le *titre* de ta vidéo", "Your video *title*", "Il *titolo* del tuo video", "El *título* de tu vídeo"),
    ("Sous-titre", "Subtitle", "Sottotitolo", "Subtítulo"),
    ("Une phrase qui donne envie de regarder", "A line that makes people want to watch",
     "Una frase che fa venire voglia di guardare", "Una frase que dé ganas de mirar"),
    ("Logo, image ou vidéo", "Logo, image or video", "Logo, immagine o video", "Logo, imagen o vídeo"),
    ("Carte titre et écran final : ton logo ou une image. Téléphone : la vidéo ou l'image affichée dans l'écran. "
     "Avant / après : l'image « avant ».",
     "Title card and end screen: your logo or an image. Phone: the video or image shown on the screen. "
     "Before / after: the “before” image.",
     "Scheda titolo e schermata finale: il tuo logo o un'immagine. Telefono: il video o l'immagine mostrati "
     "sullo schermo. Prima / dopo: l'immagine « prima ».",
     "Tarjeta de título y pantalla final: tu logo o una imagen. Teléfono: el vídeo o la imagen que se ve en la "
     "pantalla. Antes / después: la imagen «antes»."),
    ("liste", "list", "elenco", "lista"),
    ("chiffres clés", "key figures", "numeri chiave", "cifras clave"),
    ("avant / après", "before / after", "prima / dopo", "antes / después"),
    ("question choc", "hook question", "domanda shock", "pregunta impactante"),
    ("Titre puis une liste de points qui apparaissent un à un avec une coche.",
     "A title, then a list of points that appear one by one with a check mark.",
     "Un titolo, poi un elenco di punti che appaiono uno alla volta con una spunta.",
     "Un título y luego una lista de puntos que aparecen uno a uno con una marca."),
    ("Tuiles « grand chiffre + légende » ; les nombres défilent jusqu'à leur valeur.",
     "“Big number + caption” tiles; the numbers count up to their value.",
     "Riquadri « numero grande + didascalia »; i numeri scorrono fino al loro valore.",
     "Recuadros «cifra grande + leyenda»; los números van contando hasta su valor."),
    ("Deux images ou vidéos : la seconde remplace la première par un balayage.",
     "Two images or videos: the second one replaces the first with a wipe.",
     "Due immagini o video: il secondo sostituisce il primo con una tendina.",
     "Dos imágenes o vídeos: la segunda sustituye a la primera con un barrido."),
    ("Une grande question qui tombe mot par mot, puis une phrase (« Dis-le en commentaire »).",
     "A big question that drops in word by word, then a line (“Tell me in the comments”).",
     "Una grande domanda che cade parola per parola, poi una frase (« Dimmelo nei commenti »).",
     "Una gran pregunta que cae palabra por palabra y luego una frase («Dímelo en los comentarios»)."),
    ("Premier point\nDeuxième point\nTroisième point", "First point\nSecond point\nThird point",
     "Primo punto\nSecondo punto\nTerzo punto", "Primer punto\nSegundo punto\nTercer punto"),
    ("120 000 | vues\n98 % | de satisfaction\n3 | minutes", "120,000 | views\n98% | satisfaction\n3 | minutes",
     "120.000 | visualizzazioni\n98% | di soddisfazione\n3 | minuti", "120.000 | visitas\n98 % | de satisfacción\n3 | minutos"),
    ("Avant\nAprès", "Before\nAfter", "Prima\nDopo", "Antes\nDespués"),
    ("un point par ligne", "one point per line", "un punto per riga", "un punto por línea"),
    ("« chiffre | légende », un par ligne : les nombres défilent jusqu'à leur valeur",
     "“number | caption”, one per line: the numbers count up to their value",
     "« numero | didascalia », uno per riga: i numeri scorrono fino al loro valore",
     "«cifra | leyenda», una por línea: los números van contando hasta su valor"),
    ("ligne 1 : étiquette de l'image « avant », ligne 2 : de l'image « après »",
     "line 1: label of the “before” image, line 2: of the “after” image",
     "riga 1: etichetta dell'immagine « prima », riga 2: dell'immagine « dopo »",
     "línea 1: etiqueta de la imagen «antes», línea 2: de la imagen «después»"),
    ("Lignes", "Lines", "Righe", "Líneas"),
    ("Image ou vidéo « après »", "“After” image or video", "Immagine o video « dopo »", "Imagen o vídeo «después»"),
    ("Intro et fin automatiques", "Automatic intro and ending", "Intro e finale automatici",
     "Intro y final automáticos"),
    ("Ou bien ajoute cette scène à chaque rendu du projet (et de la série), au format du projet :",
     "Or add this scene to every render of the project (and of the batch), in the project format:",
     "Oppure aggiungi questa scena a ogni render del progetto (e della serie), nel formato del progetto:",
     "O añade esta escena a cada renderizado del proyecto (y de la serie), en el formato del proyecto:"),
    ("Utiliser comme intro du projet", "Use as project intro", "Usa come intro del progetto",
     "Usar como intro del proyecto"),
    ("Utiliser comme fin du projet", "Use as project ending", "Usa come finale del progetto",
     "Usar como final del proyecto"),
    ("Intro du projet : {kind}", "Project intro: {kind}", "Intro del progetto: {kind}", "Intro del proyecto: {kind}"),
    ("Fin du projet : {kind}", "Project ending: {kind}", "Finale del progetto: {kind}", "Final del proyecto: {kind}"),
    ("Intro", "Intro", "Intro", "Intro"),
    ("Intro et fin (scènes animées)", "Intro and ending (animated scenes)", "Intro e finale (scene animate)",
     "Intro y final (escenas animadas)"),
    ("Choisis-les dans l'onglet « Scènes animées » (boutons « Utiliser comme intro / fin du projet ») : elles sont "
     "ajoutées à chaque rendu, au format du projet, et passent aussi dans les modèles de série.",
     "Pick them in the “Animated scenes” tab (“Use as project intro / ending” buttons): they are added to every "
     "render, in the project format, and are also saved in batch templates.",
     "Sceglile nella scheda « Scene animate » (pulsanti « Usa come intro / finale del progetto »): vengono "
     "aggiunte a ogni render, nel formato del progetto, e finiscono anche nei modelli di serie.",
     "Elígelas en la pestaña «Escenas animadas» (botones «Usar como intro / final del proyecto»): se añaden a "
     "cada renderizado, en el formato del proyecto, y también se guardan en las plantillas de serie."),
    ("Retirer l'intro", "Remove intro", "Togli l'intro", "Quitar la intro"),
    ("Retirer la fin", "Remove ending", "Togli il finale", "Quitar el final"),
    ("Scène animée : {kind}", "Animated scene: {kind}", "Scena animata: {kind}", "Escena animada: {kind}"),
    ("🎬 {what} : {kind} ({dur:g} s)", "🎬 {what}: {kind} ({dur:g} s)", "🎬 {what}: {kind} ({dur:g} s)",
     "🎬 {what}: {kind} ({dur:g} s)"),
    # ---- ma voix : clonage local (core/voice.py, voice_clone_worker.py)
    ("Ma voix (clonage local)", "My voice (local cloning)", "La mia voce (clonazione locale)",
     "Mi voz (clonación local)"),
    ("**Ma voix** : ta propre voix, recréée sur ton PC à partir d'un enregistrement de 10 à 60 s. Rien n'est envoyé "
     "sur Internet. Ne clone que ta voix, ou celle d'une personne qui t'a donné son accord.",
     "**My voice**: your own voice, recreated on your PC from a 10–60 s recording. Nothing is sent to the Internet. "
     "Only clone your own voice, or that of someone who gave you their consent.",
     "**La mia voce**: la tua voce, ricreata sul tuo PC da una registrazione di 10–60 s. Niente viene inviato su "
     "Internet. Clona solo la tua voce, o quella di una persona che ti ha dato il suo consenso.",
     "**Mi voz**: tu propia voz, recreada en tu PC a partir de una grabación de 10 a 60 s. No se envía nada a "
     "Internet. Clona solo tu voz, o la de una persona que te haya dado su consentimiento."),
    ("Mes voix", "My voices", "Le mie voci", "Mis voces"),
    ("Ma voix", "My voice", "La mia voce", "Mi voz"),
    ("Expressivité", "Expressiveness", "Espressività", "Expresividad"),
    ("Sous-titres .srt et texte .txt", "Subtitles .srt and text .txt", "Sottotitoli .srt e testo .txt",
     "Subtítulos .srt y texto .txt"),
    # ---- voix plus naturelles (pauses, prononciation, son studio, prises vérifiées)
    ("Style de lecture", "Reading style", "Stile di lettura", "Estilo de lectura"),
    ("Narration calme", "Calm narration", "Narrazione calma", "Narración tranquila"),
    ("Conversation", "Conversation", "Conversazione", "Conversación"),
    ("Promo énergique", "Energetic promo", "Promo energica", "Promo enérgica"),
    ("Documentaire passionné", "Passionate documentary", "Documentario appassionato", "Documental apasionado"),
    # ---- logo FilCutPush animé (Montage → Logo / filigrane)
    ("Logo FilCutPush animé", "Animated FilCutPush logo", "Logo FilCutPush animato", "Logo FilCutPush animado"),
    ("se dessine au début de la vidéo, puis reste affiché", "draws itself at the start of the video, then stays on screen",
     "si disegna all'inizio del video, poi resta visibile", "se dibuja al principio del vídeo y luego se queda en pantalla"),
    ("Utiliser le logo animé", "Use the animated logo", "Usa il logo animato", "Usar el logo animado"),
    ("Création du logo animé (une seule fois)", "Creating the animated logo (only once)",
     "Creazione del logo animato (una sola volta)", "Creando el logo animado (una sola vez)"),
    ("Logo FilCutPush animé ajouté : il se dessine au début de la vidéo, puis reste affiché.",
     "Animated FilCutPush logo added: it draws itself at the start of the video, then stays on screen.",
     "Logo FilCutPush animato aggiunto: si disegna all'inizio del video, poi resta visibile.",
     "Logo FilCutPush animado añadido: se dibuja al principio del vídeo y luego se queda en pantalla."),
    # ---- ton de la narration et musique de fond (onglet Voix off)
    ("Ton", "Tone", "Tono", "Tono"),
    ("Neutre", "Neutral", "Neutro", "Neutro"),
    ("Grave, documentaire, passionné", "Deep, documentary, passionate", "Profondo, documentaristico, appassionato",
     "Grave, documental, apasionado"),
    ("remplit la vitesse, les réglages de la voix et la musique ; « grave » donne aussi plus de corps à la voix",
     "fills in the speed, the voice settings and the music; “deep” also gives the voice more body",
     "imposta la velocità, le regolazioni della voce e la musica; « profondo » dà anche più corpo alla voce",
     "rellena la velocidad, los ajustes de la voz y la música; «grave» también da más cuerpo a la voz"),
    ("Musique de fond", "Background music", "Musica di sottofondo", "Música de fondo"),
    ("générée sur ton PC, libre de droits ; donne une piste « avec musique » en plus de la voix seule",
     "generated on your PC, royalty-free; gives a track “with music” as well as the voice alone",
     "generata sul tuo PC, senza diritti; dà una traccia « con musica » oltre alla sola voce",
     "generada en tu PC, libre de derechos; da una pista «con música» además de la voz sola"),
    ("Volume de la musique (dB sous la voix)", "Music volume (dB below the voice)", "Volume della musica (dB sotto la voce)",
     "Volumen de la música (dB bajo la voz)"),
    ("−24 dB : bien audible, la voix reste devant", "−24 dB: clearly audible, the voice stays in front",
     "−24 dB: ben udibile, la voce resta davanti", "−24 dB: bien audible, la voz sigue delante"),
    ("🎵 Musique « {mood} » à {db:.0f} dB sous la voix : {file}", "🎵 Music “{mood}” at {db:.0f} dB below the voice: {file}",
     "🎵 Musica « {mood} » a {db:.0f} dB sotto la voce: {file}", "🎵 Música «{mood}» a {db:.0f} dB bajo la voz: {file}"),
    ("Personnalisé", "Custom", "Personalizzato", "Personalizado"),
    ("Prises par phrase", "Takes per sentence", "Riprese per frase", "Tomas por frase"),
    ("2 ou 3 : chaque phrase est vérifiée (transcription) et refaite si un mot manque ; le premier usage télécharge "
     "le vérificateur (≈ 1 Go)",
     "2 or 3: each sentence is checked (transcription) and redone if a word is missing; first use downloads the "
     "checker (≈ 1 GB)",
     "2 o 3: ogni frase viene verificata (trascrizione) e rifatta se manca una parola; al primo uso scarica il "
     "verificatore (≈ 1 GB)",
     "2 o 3: cada frase se verifica (transcripción) y se rehace si falta una palabra; el primer uso descarga el "
     "verificador (≈ 1 GB)"),
    ("Son studio", "Studio sound", "Suono da studio", "Sonido de estudio"),
    ("égaliseur, « s » adoucis, compression et très légère ambiance de pièce : la voix sonne moins « synthèse »",
     "equalizer, softened \"s\" sounds, compression and a very light room tone: the voice sounds less synthetic",
     "equalizzatore, « s » addolcite, compressione e leggerissimo effetto stanza: la voce suona meno sintetica",
     "ecualizador, « s » suavizadas, compresión y un ligerísimo ambiente de sala: la voz suena menos sintética"),
    ("Pauses et prononciation", "Pauses and pronunciation", "Pause e pronuncia", "Pausas y pronunciación"),
    ("**Pauses** : chaque phrase est lue séparément, avec une pause plus longue après un point, un point "
     "d'exclamation, des points de suspension ou une ligne vide. Pour une pause précise, écris `[pause 1s]` ou "
     "`[pause 500ms]`.\n\n**Prononciation** (Piper et Ma voix) : nombres, heures, prix, pourcentages et sigles sont "
     "lus en toutes lettres. Si un mot est mal prononcé, ajoute une ligne `mot = prononciation` ci-dessous.",
     "**Pauses**: each sentence is read separately, with a longer pause after a full stop, an exclamation mark, an "
     "ellipsis or a blank line. For an exact pause, write `[pause 1s]` or `[pause 500ms]`.\n\n**Pronunciation** "
     "(Piper and My voice): numbers, times, prices, percentages and acronyms are read out in full. If a word is "
     "mispronounced, add a line `word = pronunciation` below.",
     "**Pause**: ogni frase viene letta separatamente, con una pausa più lunga dopo un punto, un punto esclamativo, "
     "dei puntini di sospensione o una riga vuota. Per una pausa precisa, scrivi `[pause 1s]` o `[pause 500ms]`.\n\n"
     "**Pronuncia** (Piper e La mia voce): numeri, orari, prezzi, percentuali e sigle vengono letti per esteso. Se "
     "una parola è pronunciata male, aggiungi una riga `parola = pronuncia` qui sotto.",
     "**Pausas**: cada frase se lee por separado, con una pausa más larga tras un punto, un signo de exclamación, "
     "puntos suspensivos o una línea vacía. Para una pausa exacta, escribe `[pause 1s]` o `[pause 500ms]`.\n\n"
     "**Pronunciación** (Piper y Mi voz): números, horas, precios, porcentajes y siglas se leen en letras. Si una "
     "palabra se pronuncia mal, añade una línea `palabra = pronunciación` abajo."),
    ("Dictionnaire de prononciation", "Pronunciation dictionary", "Dizionario di pronuncia",
     "Diccionario de pronunciación"),
    ("FilCutPush = fil-keutt-pouch\nYouTube = you-tioube", "FilCutPush = fill-cut-push\nGIF = jif", "FilCutPush = fil-kat-pusc\nYouTube = iutiub",
     "FilCutPush = fil-kat-push\nYouTube = yutub"),
    ("Vérification : {summary}", "Check: {summary}", "Verifica: {summary}", "Verificación: {summary}"),
    ("{n} phrase(s), {redone} refaite(s) après vérification, {doubtful} douteuse(s) (à réécouter)",
     "{n} sentence(s), {redone} redone after checking, {doubtful} doubtful (listen again)",
     "{n} frase/i, {redone} rifatta/e dopo la verifica, {doubtful} dubbia/e (da riascoltare)",
     "{n} frase(s), {redone} rehecha(s) tras la verificación, {doubtful} dudosa(s) (volver a escuchar)"),
    ("0,5 = naturel ; plus haut = plus d'émotion (et plus rapide)", "0.5 = natural; higher = more emotion (and faster)",
     "0,5 = naturale; più alto = più emozione (e più veloce)", "0,5 = natural; más alto = más emoción (y más rápido)"),
    ("Rythme", "Pace", "Ritmo", "Ritmo"),
    ("plus bas = plus posé, conseillé si la voix parle trop vite", "lower = calmer, useful if the voice speaks too fast",
     "più basso = più pacato, utile se la voce parla troppo veloce",
     "más bajo = más pausado, útil si la voz habla demasiado rápido"),
    ("Créer une nouvelle voix", "Create a new voice", "Crea una nuova voce", "Crear una voz nueva"),
    ("Enregistrement de la voix (WAV ou MP3, 10 à 60 s)", "Voice recording (WAV or MP3, 10 to 60 s)",
     "Registrazione della voce (WAV o MP3, da 10 a 60 s)", "Grabación de la voz (WAV o MP3, de 10 a 60 s)"),
    ("Nom de la voix", "Voice name", "Nome della voce", "Nombre de la voz"),
    ("C'est ma voix, ou j'ai l'accord de la personne enregistrée", "It's my voice, or I have the recorded person's consent",
     "È la mia voce, o ho il consenso della persona registrata", "Es mi voz, o tengo el consentimiento de la persona grabada"),
    ("Créer la voix", "Create the voice", "Crea la voce", "Crear la voz"),
    ("Voix « {name} » créée.", "Voice “{name}” created.", "Voce « {name} » creata.", "Voz «{name}» creada."),
    ("Coche la case : on ne clone que sa propre voix, ou celle d'une personne qui a donné son accord.",
     "Tick the box: only clone your own voice, or that of someone who gave their consent.",
     "Spunta la casella: si clona solo la propria voce, o quella di una persona che ha dato il consenso.",
     "Marca la casilla: solo se clona la propia voz, o la de una persona que haya dado su consentimiento."),
    ("Crée d'abord ta voix (« Créer une nouvelle voix »), puis choisis-la dans la liste.",
     "First create your voice (“Create a new voice”), then pick it in the list.",
     "Crea prima la tua voce (« Crea una nuova voce »), poi sceglila nell'elenco.",
     "Crea primero tu voz («Crear una voz nueva») y luego elígela en la lista."),
    ("Donne un nom à la voix.", "Give the voice a name.", "Dai un nome alla voce.", "Ponle un nombre a la voz."),
    ("Ajoute un enregistrement audio de ta voix (WAV ou MP3, 10 à 60 s).",
     "Add an audio recording of your voice (WAV or MP3, 10 to 60 s).",
     "Aggiungi una registrazione audio della tua voce (WAV o MP3, da 10 a 60 s).",
     "Añade una grabación de audio de tu voz (WAV o MP3, de 10 a 60 s)."),
    ("L'enregistrement est trop court : il faut au moins 10 secondes de voix.",
     "The recording is too short: at least 10 seconds of voice are needed.",
     "La registrazione è troppo corta: servono almeno 10 secondi di voce.",
     "La grabación es demasiado corta: hacen falta al menos 10 segundos de voz."),
    ("Le clonage de voix n'est pas encore installé : clique sur « Installer le clonage de voix » (environ 5 Go à "
     "télécharger, une seule fois).",
     "Voice cloning is not installed yet: click “Install voice cloning” (about 5 GB to download, only once).",
     "La clonazione della voce non è ancora installata: clicca su « Installa la clonazione della voce » (circa 5 GB "
     "da scaricare, una sola volta).",
     "La clonación de voz todavía no está instalada: haz clic en «Instalar la clonación de voz» (unos 5 GB que "
     "descargar, una sola vez)."),
    ("Installer le clonage de voix (≈ 5 Go, une seule fois)", "Install voice cloning (≈ 5 GB, only once)",
     "Installa la clonazione della voce (≈ 5 GB, una sola volta)", "Instalar la clonación de voz (≈ 5 GB, una sola vez)"),
    ("Installation du clonage de voix (plusieurs minutes)", "Installing voice cloning (several minutes)",
     "Installazione della clonazione della voce (alcuni minuti)", "Instalando la clonación de voz (varios minutos)"),
    ("Installation du clonage impossible : {err}", "Voice cloning could not be installed: {err}",
     "Impossibile installare la clonazione: {err}", "No se ha podido instalar la clonación: {err}"),
    ("Clonage de voix installé.", "Voice cloning installed.", "Clonazione della voce installata.",
     "Clonación de voz instalada."),
    ("La voix clonée n'a pas pu être générée : {err}", "The cloned voice could not be generated: {err}",
     "Non è stato possibile generare la voce clonata: {err}", "No se ha podido generar la voz clonada: {err}"),
    ("Voix introuvable : {name}", "Voice not found: {name}", "Voce non trovata: {name}", "Voz no encontrada: {name}"),
    ("le premier usage télécharge le modèle (environ 3 Go)", "first use downloads the model (about 3 GB)",
     "il primo utilizzo scarica il modello (circa 3 GB)", "el primer uso descarga el modelo (unos 3 GB)"),
    # ---- musique générée (core/music.py)
    ("calme", "calm", "calma", "tranquila"),
    ("inspirant", "inspiring", "ispirante", "inspiradora"),
    ("énergique", "energetic", "energica", "enérgica"),
    ("suspense", "suspense", "suspense", "suspense"),
    ("révélation douce", "soft reveal", "rivelazione morbida", "revelación suave"),
    ("rotation", "spin", "rotazione", "giro"),
    ("flash", "flash", "flash", "flash"),
    ("aléatoire", "random", "casuale", "aleatorio"),
    ("épique et mystérieuse", "epic and mysterious", "epica e misteriosa", "épica y misteriosa"),
    ("Seuls les fichiers de la médiathèque peuvent être supprimés.", "Only files in the media library can be deleted.",
     "Solo i file della libreria multimediale possono essere eliminati.", "Solo se pueden eliminar los archivos de la mediateca."),
    # ---- Créer → Bande défilante (core/regles_montage.py)
    ("Bande défilante", "Scrolling strip", "Striscia scorrevole", "Tira desplazable"),
    ("Images", "Images", "Immagini", "Imágenes"),
    ("Fond vidéo : moment pris (s)",
     "Video background: frame taken at (s)",
     "Sfondo video: fotogramma preso a (s)",
     "Fondo de vídeo: fotograma tomado en (s)"),
    ("Fond vidéo : part du haut gardée",
     "Video background: top part kept",
     "Sfondo video: parte alta tenuta",
     "Fondo de vídeo: parte superior conservada"),
    ("0,9 : coupe une barre de lecteur en bas",
     "0.9: cuts off a player bar at the bottom",
     "0,9: taglia una barra del lettore in basso",
     "0,9: corta una barra de reproductor abajo"),
    ("1re carte à (s)", "1st card at (s)", "1ª scheda a (s)", "1.ª ficha en (s)"),
    ("avant : le fond seul", "before: the background alone", "prima: solo lo sfondo", "antes: solo el fondo"),
    ("Une carte toutes les (s)", "One card every (s)", "Una scheda ogni (s)", "Una ficha cada (s)"),
    ("Durée d'une apparition (s)",
     "Length of one appearance (s)",
     "Durata di una comparsa (s)",
     "Duración de una aparición (s)"),
    ("Bandeau du milieu : haut", "Middle band: top", "Fascia centrale: alto", "Banda central: arriba"),
    ("part de la hauteur de la carte : il arrive en premier",
     "share of the card height: it comes in first",
     "parte dell'altezza della scheda: arriva per prima",
     "parte de la altura de la ficha: llega primero"),
    ("Bandeau du milieu : bas", "Middle band: bottom", "Fascia centrale: basso", "Banda central: abajo"),
    ("Glissement du bandeau", "Band slide", "Scorrimento della fascia", "Deslizamiento de la banda"),
    ("Flou de mouvement (px)", "Motion blur (px)", "Sfocatura di movimento (px)", "Desenfoque de movimiento (px)"),
    ("1re carte = panneau d'introduction",
     "1st card = intro panel",
     "1ª scheda = pannello introduttivo",
     "1.ª ficha = panel de introducción"),
    ("Pause avant le défilement (s)",
     "Pause before scrolling (s)",
     "Pausa prima dello scorrimento (s)",
     "Pausa antes del desplazamiento (s)"),
    ("Vitesse (px/s)", "Speed (px/s)", "Velocità (px/s)", "Velocidad (px/s)"),
    ("98 : lisible ; 200 : rapide",
     "98: readable; 200: fast",
     "98: leggibile; 200: veloce",
     "98: legible; 200: rápido"),
    ("Mise en route (s)", "Start-up (s)", "Avvio (s)", "Arranque (s)"),
    ("Ralenti à la fin (s)", "Slow-down at the end (s)", "Rallentamento alla fine (s)", "Frenado al final (s)"),
    ("Arrêt sur la dernière carte (s)",
     "Hold on the last card (s)",
     "Fermo sull'ultima scheda (s)",
     "Pausa en la última ficha (s)"),
    ("Fondu au noir (s)", "Fade to black (s)", "Dissolvenza al nero (s)", "Fundido a negro (s)"),
    ("0,08 : grossit de 8 %",
     "0.08: grows by 8%",
     "0,08: ingrandisce dell'8%",
     "0,08: crece un 8 %"),
    ("1re carte : entrée en zoom",
     "1st card: zoom entrance",
     "1ª scheda: entrata con zoom",
     "1.ª ficha: entrada con zoom"),
    ("Aléatoire",
     "Random",
     "Casuale",
     "Aleatorio"),
    ("Aléatoire : tiré parmi les effets cochés",
     "Random: picked among the ticked effects",
     "Casuale: scelto tra gli effetti spuntati",
     "Aleatorio: elegido entre los efectos marcados"),
    ("Aperçu : petite taille, 15 images/s, pour vérifier les réglages vite.",
     "Preview: small size, 15 frames/s, to check the settings quickly.",
     "Anteprima: formato piccolo, 15 fotogrammi/s, per controllare le impostazioni in fretta.",
     "Vista previa: tamaño pequeño, 15 imágenes/s, para comprobar los ajustes rápido."),
    ("Aperçu rapide",
     "Quick preview",
     "Anteprima rapida",
     "Vista previa rápida"),
    ("Assombrir le fond",
     "Darken the background",
     "Scurisci lo sfondo",
     "Oscurecer el fondo"),
    ("Avance du son (s)",
     "Sound lead (s)",
     "Anticipo del suono (s)",
     "Adelanto del sonido (s)"),
    ("Bandeau du haut (année) : hauteur",
     "Top band (year): height",
     "Fascia in alto (anno): altezza",
     "Banda superior (año): altura"),
    ("Bandeau du haut : durée (s)",
     "Top band: duration (s)",
     "Fascia in alto: durata (s)",
     "Banda superior: duración (s)"),
    ("Bandeau du haut : départ (s)",
     "Top band: start (s)",
     "Fascia in alto: partenza (s)",
     "Banda superior: inicio (s)"),
    ("Bandeau du milieu : durée (s)",
     "Middle band: duration (s)",
     "Fascia centrale: durata (s)",
     "Banda central: duración (s)"),
    ("Bas de la carte : durée (s)",
     "Card bottom: duration (s)",
     "Fondo della scheda: durata (s)",
     "Parte inferior de la ficha: duración (s)"),
    ("Bas de la carte : départ (s)",
     "Card bottom: start (s)",
     "Fondo della scheda: partenza (s)",
     "Parte inferior de la ficha: inicio (s)"),
    ("Bas de la carte : à partir de",
     "Card bottom: from",
     "Fondo della scheda: a partire da",
     "Parte inferior de la ficha: a partir de"),
    ("Bord adouci",
     "Soft edge",
     "Bordo sfumato",
     "Borde suavizado"),
    ("Couleur du fond",
     "Background colour",
     "Colore dello sfondo",
     "Color del fondo"),
    ("Durée de l'effet (s)",
     "Effect duration (s)",
     "Durata dell'effetto (s)",
     "Duración del efecto (s)"),
    ("Durée du zoom (s)",
     "Zoom duration (s)",
     "Durata dello zoom (s)",
     "Duración del zoom (s)"),
    ("Découpe des cartes",
     "Card cuts",
     "Taglio delle schede",
     "Corte de las fichas"),
    ("Découpe des cartes : « auto » ou des nombres séparés par des virgules.",
     "Card cuts: “auto” or numbers separated by commas.",
     "Taglio delle schede: «auto» o numeri separati da virgole.",
     "Corte de las fichas: «auto» o números separados por comas."),
    ("Départ dans la musique (s)",
     "Start within the music (s)",
     "Punto di partenza nella musica (s)",
     "Inicio dentro de la música (s)"),
    ("Dévoilement du haut : durée (s)",
     "Top reveal: duration (s)",
     "Rivelazione in alto: durata (s)",
     "Revelado superior: duración (s)"),
    ("Dévoilement du haut : départ (s)",
     "Top reveal: start (s)",
     "Rivelazione in alto: partenza (s)",
     "Revelado superior: inicio (s)"),
    ("Effet des cartes",
     "Card effect",
     "Effetto delle schede",
     "Efecto de las fichas"),
    ("Effets tirés au hasard",
     "Effects picked at random",
     "Effetti scelti a caso",
     "Efectos elegidos al azar"),
    ("Flash",
     "Flash",
     "Flash",
     "Destello"),
    ("Flou du fond (px)",
     "Background blur (px)",
     "Sfocatura dello sfondo (px)",
     "Desenfoque del fondo (px)"),
    ("Fond (image ou vidéo)",
     "Background (image or video)",
     "Sfondo (immagine o video)",
     "Fondo (imagen o vídeo)"),
    ("Fondu de la cascade (s)",
     "Cascade fade (s)",
     "Dissolvenza della cascata (s)",
     "Fundido de la cascada (s)"),
    ("Fondu de sortie de la musique (s)",
     "Music fade-out (s)",
     "Dissolvenza in uscita della musica (s)",
     "Fundido de salida de la música (s)"),
    ("Rejouer la musique en boucle",
     "Loop the music",
     "Ripeti la musica in loop",
     "Repetir la música en bucle"),
    ("si elle est plus courte que la vidéo : raccord calé sur les temps forts, sans coupure",
     "if it is shorter than the video: seamless join, matched to the downbeats",
     "se è più corta del video: raccordo sui tempi forti, senza stacchi",
     "si es más corta que el vídeo: empalme en los tiempos fuertes, sin cortes"),
    ("Fondu depuis le noir au début (s)",
     "Fade from black at the start (s)",
     "Dissolvenza dal nero all'inizio (s)",
     "Fundido desde negro al inicio (s)"),
    ("Fondu entre les fonds (s)",
     "Fade between backgrounds (s)",
     "Dissolvenza tra gli sfondi (s)",
     "Fundido entre los fondos (s)"),
    ("Force de l'effet",
     "Effect strength",
     "Intensità dell'effetto",
     "Intensidad del efecto"),
    ("Glissement",
     "Slide",
     "Scorrimento",
     "Deslizamiento"),
    ("La musique commence à (s)",
     "Music starts at (s)",
     "La musica inizia a (s)",
     "La música empieza en (s)"),
    ("La vidéo de fond joue",
     "The background video plays",
     "Il video di sfondo viene riprodotto",
     "El vídeo de fondo se reproduce"),
    ("Le bandeau arrive par",
     "The band comes in from",
     "La fascia arriva da",
     "La banda entra por"),
    ("Montée de la musique (s)",
     "Music fade-in (s)",
     "Entrata graduale della musica (s)",
     "Entrada progresiva de la música (s)"),
    ("Panneau d'introduction : bandeau du haut",
     "Intro panel: top band",
     "Pannello introduttivo: fascia in alto",
     "Panel de introducción: banda superior"),
    ("Panneau d'introduction : bas à partir de",
     "Intro panel: bottom from",
     "Pannello introduttivo: fondo da",
     "Panel de introducción: parte inferior desde"),
    ("Rebond",
     "Bounce",
     "Rimbalzo",
     "Rebote"),
    ("Rotation",
     "Spin",
     "Rotazione",
     "Rotación"),
    ("Second fond (image ou vidéo)",
     "Second background (image or video)",
     "Secondo sfondo (immagine o video)",
     "Segundo fondo (imagen o vídeo)"),
    ("Second fond à partir de (s)",
     "Second background from (s)",
     "Secondo sfondo a partire da (s)",
     "Segundo fondo a partir de (s)"),
    ("Son à chaque carte",
     "Sound on each card",
     "Suono a ogni scheda",
     "Sonido en cada ficha"),
    ("Taille au départ",
     "Starting size",
     "Dimensione iniziale",
     "Tamaño inicial"),
    ("Tirage n°",
     "Draw no.",
     "Estrazione n.",
     "Sorteo n.º"),
    ("Vidéo de fond en boucle",
     "Loop the background video",
     "Video di sfondo in loop",
     "Vídeo de fondo en bucle"),
    ("Zoom",
     "Zoom",
     "Zoom",
     "Zoom"),
    ("Zoom lent du fond",
     "Slow background zoom",
     "Zoom lento dello sfondo",
     "Zoom lento del fondo"),
    ("après le début de la carte",
     "after the card starts",
     "dopo l'inizio della scheda",
     "después del inicio de la ficha"),
    ("arrive en grand puis se pose à sa place",
     "comes in large, then settles in its place",
     "arriva in grande poi si posa al suo posto",
     "entra en grande y luego se coloca en su sitio"),
    ("auto, ou les x des coupures en px : 560, 1080, 1597",
     "auto, or the x of the cuts in px: 560, 1080, 1597",
     "auto, o le x dei tagli in px: 560, 1080, 1597",
     "auto, o las x de los cortes en px: 560, 1080, 1597"),
    ("change le hasard ; le même numéro redonne les mêmes effets",
     "changes the randomness; the same number gives the same effects again",
     "cambia il caso; lo stesso numero ridà gli stessi effetti",
     "cambia el azar; el mismo número vuelve a dar los mismos efectos"),
    ("il part un peu avant la carte",
     "it starts slightly before the card",
     "parte poco prima della scheda",
     "empieza un poco antes de la ficha"),
    ("la droite",
     "the right",
     "destra",
     "la derecha"),
    ("la gauche",
     "the left",
     "sinistra",
     "la izquierda"),
    ("ou départ de la vidéo qui joue",
     "or start of the playing video",
     "o inizio del video riprodotto",
     "o inicio del vídeo que se reproduce"),
    ("part de la largeur de la carte",
     "share of the card width",
     "parte della larghezza della scheda",
     "parte del ancho de la ficha"),
    ("sans image ni vidéo de fond",
     "without a background image or video",
     "senza immagine né video di sfondo",
     "sin imagen ni vídeo de fondo"),
    ("sinon : une seule image de la vidéo",
     "otherwise: a single frame of the video",
     "altrimenti: un solo fotogramma del video",
     "si no: una sola imagen del vídeo"),
    ("Élément du bas {n} : bas",
     "Bottom item {n}: bottom",
     "Elemento in basso {n}: fondo",
     "Elemento inferior {n}: abajo"),
    ("Élément du bas {n} : départ (s)",
     "Bottom item {n}: start (s)",
     "Elemento in basso {n}: partenza (s)",
     "Elemento inferior {n}: inicio (s)"),
    ("Élément du bas {n} : haut",
     "Bottom item {n}: top",
     "Elemento in basso {n}: cima",
     "Elemento inferior {n}: arriba"),
    ("par numéro dans le nom (l'année)",
     "by number in the name (the year)",
     "per numero nel nome (l'anno)",
     "por número en el nombre (el año)"),
    ("par nom",
     "by name",
     "per nome",
     "por nombre"),
    ("dans l'ordre choisi",
     "in the chosen order",
     "nell'ordine scelto",
     "en el orden elegido"),
    ("Ordre des cartes",
     "Card order",
     "Ordine delle schede",
     "Orden de las fichas"),
    ("Espace entre les cartes (px)",
     "Space between cards (px)",
     "Spazio tra le schede (px)",
     "Espacio entre las fichas (px)"),
    ("Couleur de l'espace",
     "Space colour",
     "Colore dello spazio",
     "Color del espacio"),
    ("Ajoute la bande (une longue image faite de cartes côte à côte) ou les cartes séparées.",
     "Add the strip (a long image made of cards side by side) or the separate cards.",
     "Aggiungi la striscia (un'immagine lunga fatta di schede affiancate) o le schede separate.",
     "Añade la tira (una imagen larga hecha de fichas una al lado de otra) o las fichas separadas."),
    ("Après une correction dans l'éditeur (💾 Enregistrer), clique ↻ puis recrée la vidéo : elle prend toujours la dernière version des cartes.",
     "After a fix in the editor (💾 Save), click ↻ then create the video again: it always uses the latest version of the cards.",
     "Dopo una correzione nell'editor (💾 Salva), clicca ↻ e ricrea il video: usa sempre l'ultima versione delle schede.",
     "Tras una corrección en el editor (💾 Guardar), haz clic en ↻ y vuelve a crear el vídeo: siempre usa la última versión de las fichas."),
    ("carte du {date}",
     "card from {date}",
     "scheda del {date}",
     "ficha del {date}"),
    ("carte en pleine taille : FilCutPush Pro",
     "full-size card: FilCutPush Pro",
     "scheda a grandezza piena: FilCutPush Pro",
     "ficha a tamaño completo: FilCutPush Pro"),
    ("clique 💾 Enregistrer dans l'éditeur",
     "click 💾 Save in the editor",
     "clicca 💾 Salva nell'editor",
     "haz clic en 💾 Guardar en el editor"),
    ("Modifier", "Edit", "Modifica", "Editar"),
    ("Actualiser les zones",
     "Refresh the zones",
     "Aggiorna le zone",
     "Actualizar las zonas"),
    ("Ajoute des cartes (onglet ① Cartes) pour voir leurs zones et le minutage.",
     "Add cards (tab ① Cards) to see their zones and the timing.",
     "Aggiungi delle schede (scheda ① Schede) per vedere le zone e i tempi.",
     "Añade fichas (pestaña ① Fichas) para ver sus zonas y los tiempos."),
    ("Apparition",
     "Appearance",
     "Comparsa",
     "Aparición"),
    ("Assemblage (A et B)",
     "Assembly (A and B)",
     "Montaggio (A e B)",
     "Montaje (A y B)"),
    ("Bandeau du haut (année)",
     "Top band (year)",
     "Fascia in alto (anno)",
     "Banda superior (año)"),
    ("Bandeau du haut (année) : il descend en dernier",
     "Top band (year): it drops in last",
     "Fascia in alto (anno): scende per ultima",
     "Banda superior (año): baja la última"),
    ("Bandeau du milieu",
     "Middle band",
     "Fascia centrale",
     "Banda central"),
    ("Bandeau du milieu : il arrive en premier",
     "Middle band: it comes in first",
     "Fascia centrale: arriva per prima",
     "Banda central: entra la primera"),
    ("Bas : éléments en cascade, l'un après l'autre",
     "Bottom: items in a cascade, one after the other",
     "In basso: elementi a cascata, uno dopo l'altro",
     "Abajo: elementos en cascada, uno tras otro"),
    ("Bas de la carte",
     "Card bottom",
     "Fondo della scheda",
     "Parte inferior de la ficha"),
    ("Cartes",
     "Cards",
     "Schede",
     "Fichas"),
    ("Cartes de l'éditeur de miniatures (modifiables)",
     "Cards from the thumbnail editor (editable)",
     "Schede dell'editor di miniature (modificabili)",
     "Fichas del editor de miniaturas (editables)"),
    ("Changer de fond pendant la vidéo",
     "Change background during the video",
     "Cambiare sfondo durante il video",
     "Cambiar de fondo durante el vídeo"),
    ("Chaque zone apparaît à son tour (1, 2, 3…) ; le temps est compté depuis le début de la carte.",
     "Each zone appears in turn (1, 2, 3…); the time is counted from the start of the card.",
     "Ogni zona compare a turno (1, 2, 3…); il tempo è contato dall'inizio della scheda.",
     "Cada zona aparece por turno (1, 2, 3…); el tiempo se cuenta desde el inicio de la ficha."),
    ("Le schéma « Zones sur la 1re carte » (à droite) montre chaque zone et l'ordre où elle apparaît ; il se met à jour quand tu relâches un curseur. Les hauteurs vont de 0 (haut de la carte) à 1 (bas).",
     "The “Zones on the 1st card” diagram (on the right) shows each zone and the order in which it appears; it updates when you release a slider. Heights go from 0 (top of the card) to 1 (bottom).",
     "Lo schema «Zone sulla 1ª scheda» (a destra) mostra ogni zona e l'ordine in cui compare; si aggiorna quando rilasci un cursore. Le altezze vanno da 0 (cima della scheda) a 1 (fondo).",
     "El esquema «Zonas en la 1.ª ficha» (a la derecha) muestra cada zona y el orden en que aparece; se actualiza al soltar un control deslizante. Las alturas van de 0 (arriba de la ficha) a 1 (abajo)."),
    ("Choisis les cartes : A, B ou C.",
     "Choose the cards: A, B or C.",
     "Scegli le schede: A, B o C.",
     "Elige las fichas: A, B o C."),
    ("Des cartes (palmarès, classement, chronologie) apparaissent une à une sur un fond, puis défilent jusqu'à la dernière. **① Choisis les cartes**, règle le reste si besoin (les valeurs par défaut sont celles d'une vidéo de stats sportives), puis **👁 Aperçu** et **🎬 Créer la vidéo** à droite.",
     "Cards (honours, rankings, timeline) appear one by one on a background, then scroll to the last one. **① Choose the cards**, adjust the rest if needed (the defaults come from a sports stats video), then **👁 Preview** and **🎬 Create the video** on the right.",
     "Delle schede (albo d'oro, classifica, cronologia) compaiono una alla volta su uno sfondo, poi scorrono fino all'ultima. **① Scegli le schede**, regola il resto se serve (i valori predefiniti sono quelli di un video di statistiche sportive), poi **👁 Anteprima** e **🎬 Crea il video** a destra.",
     "Unas fichas (palmarés, clasificación, cronología) aparecen una a una sobre un fondo y luego se desplazan hasta la última. **① Elige las fichas**, ajusta el resto si hace falta (los valores por defecto son los de un vídeo de estadísticas deportivas) y luego **👁 Vista previa** y **🎬 Crear el vídeo** a la derecha."),
    ("Défilement",
     "Scrolling",
     "Scorrimento",
     "Desplazamiento"),
    ("Effets",
     "Effects",
     "Effetti",
     "Efectos"),
    ("Enregistre les projets marqués ⚠ dans l'éditeur (✏️ Modifier, puis 💾).",
     "Save the projects marked ⚠ in the editor (✏️ Edit, then 💾).",
     "Salva i progetti segnati ⚠ nell'editor (✏️ Modifica, poi 💾).",
     "Guarda los proyectos marcados ⚠ en el editor (✏️ Editar y luego 💾)."),
    ("Enregistre tes règles sous le nom ci-dessus pour refaire le même montage avec d'autres cartes.",
     "Save your rules under the name above to make the same edit again with other cards.",
     "Salva le tue regole con il nome qui sopra per rifare lo stesso montaggio con altre schede.",
     "Guarda tus reglas con el nombre de arriba para repetir el mismo montaje con otras fichas."),
    ("Entrée de la 1re carte",
     "Entrance of the 1st card",
     "Entrata della 1ª scheda",
     "Entrada de la 1.ª ficha"),
    ("Format de la vidéo",
     "Video format",
     "Formato del video",
     "Formato del vídeo"),
    ("Haut : dévoilé vers le haut depuis le bandeau",
     "Top: revealed upwards from the band",
     "In alto: rivelato verso l'alto dalla fascia",
     "Arriba: revelado hacia arriba desde la banda"),
    ("Haut, dévoilé vers le haut",
     "Top, revealed upwards",
     "In alto, rivelato verso l'alto",
     "Arriba, revelado hacia arriba"),
    ("Images séparées (une image par carte)",
     "Separate images (one image per card)",
     "Immagini separate (un'immagine per scheda)",
     "Imágenes separadas (una imagen por ficha)"),
    ("La 1re carte est un panneau d'introduction : ses zones du haut et du bas sont celles du « Panneau d'introduction ».",
     "The 1st card is an intro panel: its top and bottom zones are those of the “Intro panel”.",
     "La 1ª scheda è un pannello introduttivo: le sue zone in alto e in basso sono quelle del «Pannello introduttivo».",
     "La 1.ª ficha es un panel de introducción: sus zonas superior e inferior son las del «Panel de introducción»."),
    ("La longue image (C) n'est pas utilisée quand des cartes sont choisies.",
     "The long image (C) is not used when cards are chosen.",
     "L'immagine lunga (C) non viene usata quando sono scelte delle schede.",
     "La imagen larga (C) no se usa cuando se eligen fichas."),
    ("La vidéo utilisera la longue image.",
     "The video will use the long image.",
     "Il video userà l'immagine lunga.",
     "El vídeo usará la imagen larga."),
    ("La vidéo utilisera {n} cartes : {detail}.",
     "The video will use {n} cards: {detail}.",
     "Il video userà {n} schede: {detail}.",
     "El vídeo usará {n} fichas: {detail}."),
    ("Mouvement des cartes en plus de la cascade",
     "Card movement on top of the cascade",
     "Movimento delle schede oltre alla cascata",
     "Movimiento de las fichas además de la cascada"),
    ("Panneau d'introduction (si la 1re carte en est un)",
     "Intro panel (if the 1st card is one)",
     "Pannello introduttivo (se la 1ª scheda lo è)",
     "Panel de introducción (si la 1.ª ficha lo es)"),
    ("Si le fond est une vidéo",
     "If the background is a video",
     "Se lo sfondo è un video",
     "Si el fondo es un vídeo"),
    ("Une longue image déjà assemblée (cartes côte à côte)",
     "One long image already assembled (cards side by side)",
     "Un'immagine lunga già montata (schede affiancate)",
     "Una imagen larga ya montada (fichas una al lado de otra)"),
    ("Zones sur la 1re carte",
     "Zones on the 1st card",
     "Zone sulla 1ª scheda",
     "Zonas en la 1.ª ficha"),
    ("après la dernière carte apparue",
     "after the last card has appeared",
     "dopo l'ultima scheda comparsa",
     "después de la última ficha aparecida"),
    ("une carte de titre, découpée autrement (onglet ③)",
     "a title card, cut differently (tab ③)",
     "una scheda titolo, tagliata diversamente (scheda ③)",
     "una ficha de título, cortada de otra forma (pestaña ③)"),
    ("{n} cartes · fond seul jusqu'à {t0} s · {k} cartes apparaissent de {t0} à {t1} s · défilement de {t2} à {t3} s · fin de la vidéo à {t4} s",
     "{n} cards · background alone until {t0} s · {k} cards appear from {t0} to {t1} s · scrolling from {t2} to {t3} s · video ends at {t4} s",
     "{n} schede · solo sfondo fino a {t0} s · {k} schede compaiono da {t0} a {t1} s · scorrimento da {t2} a {t3} s · fine del video a {t4} s",
     "{n} fichas · solo el fondo hasta {t0} s · {k} fichas aparecen de {t0} a {t1} s · desplazamiento de {t2} a {t3} s · fin del vídeo a {t4} s"),
    ("{n} image(s) séparée(s)",
     "{n} separate image(s)",
     "{n} immagine/i separata/e",
     "{n} imagen(es) separada(s)"),
    ("{n} projet(s) de l'éditeur, {ok} prêt(s)",
     "{n} editor project(s), {ok} ready",
     "{n} progetto/i dell'editor, {ok} pronto/i",
     "{n} proyecto(s) del editor, {ok} listo(s)"),
    ("Élément du bas {n}",
     "Bottom item {n}",
     "Elemento in basso {n}",
     "Elemento inferior {n}"),
    ("✓ carte prête · ⚠ à enregistrer une fois dans l'éditeur",
     "✓ card ready · ⚠ save it once in the editor",
     "✓ scheda pronta · ⚠ da salvare una volta nell'editor",
     "✓ ficha lista · ⚠ guárdala una vez en el editor"),
    ("Règles", "Rules", "Regole", "Reglas"),
    ("à garder pour plus tard", "to keep for later", "da tenere per dopo", "para guardar para más tarde"),
    ("Fichier de règles", "Rules file", "File di regole", "Archivo de reglas"),
    ("Charger ces règles", "Load these rules", "Carica queste regole", "Cargar estas reglas"),
    ("ligue_des_champions", "champions_league", "champions_league", "champions_league"),
    ("Enregistrer les règles", "Save the rules", "Salva le regole", "Guardar las reglas"),
    ("Fichier de règles (JSON)", "Rules file (JSON)", "File di regole (JSON)", "Archivo de reglas (JSON)"),
    ("Choisis un fichier de règles.",
     "Choose a rules file.",
     "Scegli un file di regole.",
     "Elige un archivo de reglas."),
    ("Règles chargées : {name}", "Rules loaded: {name}", "Regole caricate: {name}", "Reglas cargadas: {name}"),
    ("Mes règles", "My rules", "Le mie regole", "Mis reglas"),
    ("Règles enregistrées : {file}", "Rules saved: {file}", "Regole salvate: {file}", "Reglas guardadas: {file}"),
    ("Faire défiler une bande de cartes",
     "Scroll a strip of cards",
     "Far scorrere una striscia di schede",
     "Desplazar una tira de fichas"),
    ("Les cartes apparaissent l'une après l'autre, puis la bande défile.",
     "The cards appear one after another, then the strip scrolls.",
     "Le schede appaiono una dopo l'altra, poi la striscia scorre.",
     "Las fichas aparecen una tras otra y luego la tira se desplaza."),
    ("Musique générée (libre de droits)", "Generated music (royalty-free)", "Musica generata (senza diritti)",
     "Música generada (libre de derechos)"),
    ("utilisée s'il n'y a pas de fichier de musique ; composée à la durée exacte de la vidéo",
     "used when there is no music file; composed to the exact length of the video",
     "usata se non c'è un file di musica; composta alla durata esatta del video",
     "se usa si no hay archivo de música; compuesta a la duración exacta del vídeo"),
    ("Écouter 12 s", "Listen 12 s", "Ascolta 12 s", "Escuchar 12 s"),
    ("Extrait", "Sample", "Estratto", "Fragmento"),
    ("Choisis une ambiance de musique.", "Choose a music mood.", "Scegli un'atmosfera musicale.",
     "Elige un ambiente musical."),
    ("🎵 Musique générée : {mood}, {dur:.0f} s", "🎵 Generated music: {mood}, {dur:.0f} s",
     "🎵 Musica generata: {mood}, {dur:.0f} s", "🎵 Música generada: {mood}, {dur:.0f} s"),
    ("Texte du bouton", "Button text", "Testo del pulsante", "Texto del botón"),
    ("S'abonner", "Subscribe", "Iscriviti", "Suscribirse"),
    ("Texte après le clic (vide = pas de clic)", "Text after the click (empty = no click)",
     "Testo dopo il clic (vuoto = nessun clic)", "Texto después del clic (vacío = sin clic)"),
    ("Abonné", "Subscribed", "Iscritto", "Suscrito"),
    ("Badge en bas", "Bottom badge", "Badge in basso", "Distintivo abajo"),
    ("Lien en bio", "Link in bio", "Link in bio", "Link en la bio"),
    ("Like, abonne-toi, commente, partage (animé)", "Like, subscribe, comment, share (animated)",
     "Like, iscriviti, commenta, condividi (animato)", "Like, suscríbete, comenta, comparte (animado)"),
    ("LIKE", "LIKE", "LIKE", "LIKE"),
    ("ABONNE-TOI", "SUBSCRIBE", "ISCRIVITI", "SUSCRÍBETE"),
    ("COMMENTE", "COMMENT", "COMMENTA", "COMENTA"),
    ("PARTAGE", "SHARE", "CONDIVIDI", "COMPARTE"),
    ('Coche au moins une vidéo.', 'Tick at least one video.', 'Seleziona almeno un video.', 'Marca al menos un vídeo.'),
    ('Calque vidéo {name} : placé en plein cadre, à repositionner.', 'Video layer {name}: placed full frame, reposition it.', 'Livello video {name}: messo a tutto schermo, da riposizionare.', 'Capa de vídeo {name}: colocada a pantalla completa, recolócala.'),
    ('{name} : animation et images clés non exportées (calque fixe à sa position).', '{name}: animation and keyframes not exported (still layer at its position).', '{name}: animazione e keyframe non esportati (livello fisso nella sua posizione).', '{name}: animación y fotogramas clave no exportados (capa fija en su posición).'),
    ("Lecture à l'envers non exportée : les clips concernés sont posés à l'endroit.", 'Reverse playback not exported: those clips are placed playing forwards.', "Riproduzione al contrario non esportata: le clip interessate sono messe nel verso normale.", 'Reproducción al revés no exportada: esos clips se colocan al derecho.'),
    ('Rotation et miroir des clips non exportés : à refaire dans le logiciel.', 'Clip rotation and mirroring not exported: redo them in the editing software.', 'Rotazione e specchio delle clip non esportati: da rifare nel programma.', 'Rotación y espejo de los clips no exportados: hay que rehacerlos en el programa.'),
    ("⏪ {name} : lu à l'envers", '⏪ {name}: played in reverse', '⏪ {name}: riprodotto al contrario', '⏪ {name}: reproducido al revés'),
    ("Écoute de {name} ({i}/{n})", "Listening to {name} ({i}/{n})", "Ascolto di {name} ({i}/{n})", "Escuchando {name} ({i}/{n})"),
    ("Rien à écouter : ajoute un clip avec du son, une voix off ou un enregistrement au micro.",
     "Nothing to listen to: add a clip with sound, a voiceover or a microphone recording.",
     "Niente da ascoltare: aggiungi una clip con audio, una voce fuori campo o una registrazione al microfono.",
     "Nada que escuchar: añade un clip con sonido, una voz en off o una grabación de micrófono."),
    ("💬 {n} sous-titres trouvés", "💬 {n} subtitles found", "💬 {n} sottotitoli trovati", "💬 {n} subtítulos encontrados"),
    ("🎙 Voix enregistrées : {n}", "🎙 Recorded voices: {n}", "🎙 Voci registrate: {n}", "🎙 Voces grabadas: {n}"),
    ("Enregistrement illisible : {err}", "Unreadable recording: {err}", "Registrazione illeggibile: {err}", "Grabación ilegible: {err}"),
    # ---- bibliothèque de l'éditeur, modes de fusion, réglages couleur
    ("◐ Calque {name} : fusion « {mode} »", "◐ Layer {name}: “{mode}” blend", "◐ Livello {name}: fusione «{mode}»", "◐ Capa {name}: fusión «{mode}»"),
    ("🎛 Réglages couleur de toute la vidéo", "🎛 Colour adjustments on the whole video", "🎛 Regolazioni colore su tutto il video", "🎛 Ajustes de color en todo el vídeo"),
    ("🎛 Réglages couleur : {n} clip(s)", "🎛 Colour adjustments: {n} clip(s)", "🎛 Regolazioni colore: {n} clip", "🎛 Ajustes de color: {n} clip(s)"),
    ("Réglages couleur (luminosité, contraste…) non exportés : à refaire dans l'étalonnage.",
     "Colour adjustments (brightness, contrast…) not exported: redo them while grading.",
     "Regolazioni colore (luminosità, contrasto…) non esportate: rifalle nella correzione colore.",
     "Ajustes de color (brillo, contraste…) no exportados: rehazlos en la corrección de color."),
    ("Modes de fusion des calques non exportés : à choisir de nouveau dans le logiciel.",
     "Layer blend modes not exported: choose them again in the software.",
     "Metodi di fusione dei livelli non esportati: sceglili di nuovo nel programma.",
     "Modos de fusión de las capas no exportados: elígelos de nuevo en el programa."),
    ("Son inconnu : {name}", "Unknown sound: {name}", "Suono sconosciuto: {name}", "Sonido desconocido: {name}"),
    ("Ambiance inconnue : {name}", "Unknown mood: {name}", "Atmosfera sconosciuta: {name}", "Ambiente desconocido: {name}"),
    ("Durée invalide.", "Invalid duration.", "Durata non valida.", "Duración no válida."),
    ("Musique {mood} {n} s", "Music {mood} {n} s", "Musica {mood} {n} s", "Música {mood} {n} s"),
    ("classique", "classic", "classico", "clásico"),
    ("titre choc", "punchy title", "titolo d'impatto", "título impactante"),
    ("sous-titre réseaux", "social caption", "sottotitolo social", "subtítulo redes"),
    ("bandeau noir", "black banner", "banda nera", "banda negra"),
    ("bandeau jaune", "yellow banner", "banda gialla", "banda amarilla"),
    ("alerte info", "news alert", "allerta notizie", "alerta noticias"),
    ("néon", "neon", "neon", "neón"),
    ("bande dessinée", "comic", "fumetto", "cómic"),
    ("manuscrit", "handwritten", "scritto a mano", "manuscrito"),
    ("marqueur", "marker", "pennarello", "rotulador"),
    ("élégant", "elegant", "elegante", "elegante"),
    ("rétro jeu vidéo", "retro video game", "videogioco retrò", "videojuego retro"),
    ("gothique", "gothic", "gotico", "gótico"),
    ("minimal", "minimal", "minimal", "minimalista"),
    ("normal", "normal", "normale", "normal"),
    ("écran", "screen", "scolora", "trama"),
    ("produit", "multiply", "moltiplica", "multiplicar"),
    ("incrustation", "overlay", "sovrapponi", "superponer"),
    ("lumière tamisée", "soft light", "luce soffusa", "luz suave"),
    ("addition", "add", "aggiungi", "añadir"),
    ("éclaircir", "lighten", "schiarisci", "aclarar"),
    ("obscurcir", "darken", "scurisci", "oscurecer"),
    ("différence", "difference", "differenza", "diferencia"),
    ("Sous-titres dans {srt} : importe ce fichier dans le logiciel (style à refaire).",
     "Subtitles in {srt}: import this file into the software (style to redo).",
     "Sottotitoli in {srt}: importa questo file nel software (stile da rifare).",
     "Subtítulos en {srt}: importa este archivo en el programa (estilo por rehacer)."),
    ('Vitesse des clips non exportée : chaque clip garde sa durée, à vitesse normale.', 'Clip speed not exported: each clip keeps its length, at normal speed.', 'Velocità delle clip non esportata: ogni clip mantiene la sua durata, a velocità normale.', 'Velocidad de los clips no exportada: cada clip conserva su duración, a velocidad normal.'),
    ("Filtre couleur (LUT) non exporté : applique-le dans l'étalonnage.", 'Colour filter (LUT) not exported: apply it while grading.', 'Filtro colore (LUT) non esportato: applicalo nella correzione colore.', 'Filtro de color (LUT) no exportado: aplícalo en la corrección de color.'),
    ('Sous-titres non exportés : exporte la vidéo depuis FilCutPush pour les avoir, ou ajoute-les dans le logiciel.', 'Subtitles not exported: export the video from FilCutPush to get them, or add them in the editing program.', 'Sottotitoli non esportati: esporta il video da FilCutPush per averli, o aggiungili nel programma.', 'Subtítulos no exportados: exporta el vídeo desde FilCutPush para tenerlos, o añádelos en el programa.'),
    ('Cadrage, zooms et images clés des clips non exportés : les clips sont posés tels quels.', 'Clip framing, zooms and keyframes not exported: clips are placed as they are.', 'Inquadratura, zoom e keyframe delle clip non esportati: le clip sono messe così come sono.', 'Encuadre, zooms y fotogramas clave de los clips no exportados: los clips se colocan tal cual.'),
    ('Montage exporté par FilCutPush pour Premiere Pro et DaVinci Resolve.', 'Edit exported by FilCutPush for Premiere Pro and DaVinci Resolve.', 'Montaggio esportato da FilCutPush per Premiere Pro e DaVinci Resolve.', 'Montaje exportado por FilCutPush para Premiere Pro y DaVinci Resolve.'),
    ('Premiere Pro : Fichier > Importer, choisis {xml}.', 'Premiere Pro: File > Import, choose {xml}.', 'Premiere Pro: File > Importa, scegli {xml}.', 'Premiere Pro: Archivo > Importar, elige {xml}.'),
    ('DaVinci Resolve : Fichier > Importer > Timeline, choisis {xml} (ou {otio}).', 'DaVinci Resolve: File > Import > Timeline, choose {xml} (or {otio}).', 'DaVinci Resolve: File > Importa > Timeline, scegli {xml} (o {otio}).', 'DaVinci Resolve: Archivo > Importar > Línea de tiempo, elige {xml} (o {otio}).'),
    ("Les médias restent à leur place : ne les déplace pas avant l'import.", 'The media stay where they are: do not move them before importing.', "I media restano al loro posto: non spostarli prima dell'importazione.", 'Los medios se quedan en su sitio: no los muevas antes de importar.'),
    ('À refaire dans le logiciel :', 'To redo in the editing program:', 'Da rifare nel programma:', 'Por rehacer en el programa:'),
    ("4K", "4K", "4K", "4K"),
    ('Export en 4K.', '4K export.', 'Esportazione in 4K.', 'Exportación en 4K.'),
    ("Plusieurs vidéos d'un coup : les mêmes réglages appliqués à toutes.", 'Several videos at once: the same settings applied to all of them.', 'Più video in una volta: le stesse impostazioni applicate a tutti.', 'Varios vídeos a la vez: los mismos ajustes aplicados a todos.'),
    ('Export vers Premiere Pro et DaVinci Resolve, pour finir le montage dans ces logiciels.', 'Export to Premiere Pro and DaVinci Resolve, to finish the edit in those programs.', 'Esportazione verso Premiere Pro e DaVinci Resolve, per finire il montaggio in quei programmi.', 'Exportación a Premiere Pro y DaVinci Resolve, para terminar la edición en esos programas.'),
    ('Clé de licence personnelle, vérifiée sans connexion Internet.', 'Personal licence key, checked without an Internet connection.', 'Chiave di licenza personale, verificata senza connessione a Internet.', 'Clave de licencia personal, verificada sin conexión a Internet.'),
    ("Retirer la licence de cet ordinateur ? Les extras Pro seront verrouillés jusqu'à la prochaine activation.", 'Remove the licence from this computer? Pro extras will be locked until the next activation.', 'Rimuovere la licenza da questo computer? Gli extra Pro saranno bloccati fino alla prossima attivazione.', '¿Quitar la licencia de este ordenador? Los extras Pro quedarán bloqueados hasta la próxima activación.'),
    ('permanente', 'permanent', 'permanente', 'permanente'),
    ("jusqu'au {date}", 'until {date}', 'fino al {date}', 'hasta el {date}'),
    ('Licence active : {nom}', 'Active licence: {nom}', 'Licenza attiva: {nom}', 'Licencia activa: {nom}'),
    # écran d'attente et question de la page Pro (editeur/attente.js)
    ("Démarrage de FilCutPush Pro…", "Starting FilCutPush Pro…", "Avvio di FilCutPush Pro…", "Iniciando FilCutPush Pro…"),
    ("Activation de la licence…", "Activating the licence…", "Attivazione della licenza…", "Activando la licencia…"),
    ("Vérification de la clé", "Checking the key", "Verifica della chiave", "Comprobando la clave"),
    ("Retirer la licence ?", "Remove the licence?", "Rimuovere la licenza?", "¿Quitar la licencia?"),
    ("Retirer", "Remove", "Rimuovi", "Quitar"),
    ("Garder la licence", "Keep the licence", "Mantieni la licenza", "Mantener la licencia"),
    ("Mise à jour de FilCutPush…", "Updating FilCutPush…", "Aggiornamento di FilCutPush…", "Actualizando FilCutPush…"),
    ('Retirer la licence de cet ordinateur', 'Remove the licence from this computer', 'Rimuovi la licenza da questo computer', 'Quitar la licencia de este ordenador'),
    ('Aucune licence active : les extras Pro (4K, série, Premiere / Resolve, miniatures) sont verrouillés.', 'No active licence: Pro extras (4K, batch, Premiere / Resolve, thumbnails) are locked.', 'Nessuna licenza attiva: gli extra Pro (4K, serie, Premiere / Resolve, miniature) sono bloccati.', 'Ninguna licencia activa: los extras Pro (4K, serie, Premiere / Resolve, miniaturas) están bloqueados.'),
    ('Miniatures YouTube de tendance : podcast face-à-face, réaction, avant / après, top, tuto, alerte ; visages cadrés tout seuls, 3 variantes pour les tests A/B.', 'Trending YouTube thumbnails: face-to-face podcast, reaction, before / after, top, tutorial, alert; faces framed automatically, 3 variants for A/B tests.', 'Miniature YouTube di tendenza: podcast faccia a faccia, reazione, prima / dopo, top, tutorial, allerta; volti inquadrati da soli, 3 varianti per i test A/B.', 'Miniaturas de YouTube de tendencia: pódcast cara a cara, reacción, antes / después, top, tutorial, alerta; caras encuadradas solas, 3 variantes para pruebas A/B.'),
    ('Long → Shorts', 'Long → Shorts', 'Lungo → Shorts', 'Largo → Shorts'),
    ('Une vidéo longue (podcast, interview, live) devient plusieurs Shorts : FilCutPush écoute tout, choisit les passages qui accrochent, puis les recadre en 9:16 avec des sous-titres animés.', 'A long video (podcast, interview, live) becomes several Shorts: FilCutPush listens to everything, picks the catchiest parts, then reframes them in 9:16 with animated subtitles.', 'Un video lungo (podcast, intervista, live) diventa più Shorts: FilCutPush ascolta tutto, sceglie i passaggi che catturano, poi li reinquadra in 9:16 con sottotitoli animati.', 'Un vídeo largo (pódcast, entrevista, directo) se convierte en varios Shorts: FilCutPush lo escucha todo, elige los pasajes que enganchan y los reencuadra en 9:16 con subtítulos animados.'),
    ('Trouver les meilleurs moments', 'Find the best moments', 'Trova i momenti migliori', 'Encontrar los mejores momentos'),
    ('Créer les Shorts', 'Create the Shorts', 'Crea gli Shorts', 'Crear los Shorts'),
    ('Moments trouvés', 'Moments found', 'Momenti trovati', 'Momentos encontrados'),
    ('Vidéo longue', 'Long video', 'Video lungo', 'Vídeo largo'),
    ('Premier Short', 'First Short', 'Primo Short', 'Primer Short'),
    ('Tous les Shorts', 'All the Shorts', 'Tutti gli Shorts', 'Todos los Shorts'),
    ('Nombre de Shorts', 'Number of Shorts', 'Numero di Shorts', 'Número de Shorts'),
    ('Durée de chaque Short', 'Length of each Short', 'Durata di ogni Short', 'Duración de cada Short'),
    ('Langue parlée', 'Spoken language', 'Lingua parlata', 'Idioma hablado'),
    ('Mots-clés (facultatif)', 'Keywords (optional)', 'Parole chiave (facoltativo)', 'Palabras clave (opcional)'),
    ('argent, conseil, erreur', 'money, advice, mistake', 'soldi, consiglio, errore', 'dinero, consejo, error'),
    ('Les passages qui en parlent passent devant.', 'Parts that talk about them come first.', 'I passaggi che ne parlano passano davanti.', 'Los pasajes que hablan de ellas van primero.'),
    ("Titre d'accroche (3 premières secondes)", 'Hook title (first 3 seconds)', "Titolo d'aggancio (primi 3 secondi)", 'Título gancho (3 primeros segundos)'),
    ('Créer les Shorts cochés', 'Create the ticked Shorts', 'Crea gli Shorts selezionati', 'Crear los Shorts marcados'),
    ('{n} moments trouvés : décoche ceux que tu ne veux pas, corrige les titres si besoin, puis crée les Shorts.', "{n} moments found: untick the ones you don't want, fix the titles if needed, then create the Shorts.", '{n} momenti trovati: deseleziona quelli che non vuoi, correggi i titoli se serve, poi crea gli Shorts.', '{n} momentos encontrados: desmarca los que no quieras, corrige los títulos si hace falta y crea los Shorts.'),
    ("Cherche d'abord les meilleurs moments (étape 1).", 'First find the best moments (step 1).', 'Prima trova i momenti migliori (passo 1).', 'Primero busca los mejores momentos (paso 1).'),
    ('{n} Shorts créés.', '{n} Shorts created.', '{n} Shorts creati.', '{n} Shorts creados.'),
    ('1 Short créé.', '1 Short created.', '1 Short creato.', '1 Short creado.'),
    ('Aucun moment coché.', 'No moment ticked.', 'Nessun momento selezionato.', 'Ningún momento marcado.'),
    ('Coche au moins une ligne dans la colonne « Garder ».', 'Tick at least one row in the “Keep” column.', 'Seleziona almeno una riga nella colonna «Tieni».', 'Marca al menos una fila en la columna «Conservar».'),
    ('Garder', 'Keep', 'Tieni', 'Conservar'),
    ('Note', 'Score', 'Punteggio', 'Puntuación'),
    ('Pourquoi', 'Why', 'Perché', 'Por qué'),
    ('français', 'French', 'francese', 'francés'),
    ('anglais', 'English', 'inglese', 'inglés'),
    ('italien', 'Italian', 'italiano', 'italiano'),
    ('espagnol', 'Spanish', 'spagnolo', 'español'),
    ('court (15-30 s)', 'short (15-30 s)', 'breve (15-30 s)', 'corto (15-30 s)'),
    ('moyen (30-45 s)', 'medium (30-45 s)', 'medio (30-45 s)', 'medio (30-45 s)'),
    ('long (45-60 s)', 'long (45-60 s)', 'lungo (45-60 s)', 'largo (45-60 s)'),
    ('très long (60-90 s)', 'very long (60-90 s)', 'molto lungo (60-90 s)', 'muy largo (60-90 s)'),
    ('passage régulier', 'steady passage', 'passaggio regolare', 'pasaje regular'),
    ('Transcription de la vidéo (la première fois seulement)', 'Transcribing the video (first time only)', 'Trascrizione del video (solo la prima volta)', 'Transcribiendo el vídeo (solo la primera vez)'),
    ('Transcription de la vidéo', 'Transcribing the video', 'Trascrizione del video', 'Transcribiendo el vídeo'),
    ('Recherche des meilleurs moments', 'Looking for the best moments', 'Ricerca dei momenti migliori', 'Buscando los mejores momentos'),
    ("La transcription a besoin de Whisper. Dans le dossier de l'application, lance : {cmd}", 'Transcription needs Whisper. In the application folder, run: {cmd}', "La trascrizione ha bisogno di Whisper. Nella cartella dell'applicazione, esegui: {cmd}", 'La transcripción necesita Whisper. En la carpeta de la aplicación, ejecuta: {cmd}'),
    ('voix énergique', 'energetic voice', 'voce energica', 'voz enérgica'),
    ('ton vivant', 'lively tone', 'tono vivace', 'tono vivo'),
    ('rythme rapide', 'fast pace', 'ritmo veloce', 'ritmo rápido'),
    ('mots-clés : {k}', 'keywords: {k}', 'parole chiave: {k}', 'palabras clave: {k}'),
    ('finit sur une phrase complète', 'ends on a full sentence', 'finisce con una frase completa', 'termina con una frase completa'),
    ('accroche forte', 'strong hook', 'aggancio forte', 'gancho fuerte'),
    ('bonne accroche', 'good hook', 'buon aggancio', 'buen gancho'),
    ("Cette vidéo n'a pas de son : il faut une voix pour trouver les meilleurs moments.", 'This video has no sound: a voice is needed to find the best moments.', 'Questo video non ha audio: serve una voce per trovare i momenti migliori.', 'Este vídeo no tiene sonido: hace falta una voz para encontrar los mejores momentos.'),
    ('Presque aucune parole reconnue : vérifie la langue choisie.', 'Almost no speech recognised: check the chosen language.', 'Quasi nessuna parola riconosciuta: controlla la lingua scelta.', 'Casi no se reconoce ninguna palabra: comprueba el idioma elegido.'),
    ('Choisis au moins un moment.', 'Choose at least one moment.', 'Scegli almeno un momento.', 'Elige al menos un momento.'),
    ('Short {i} sur {n}', 'Short {i} of {n}', 'Short {i} di {n}', 'Short {i} de {n}'),
    ("La création automatique de Shorts à partir d'une vidéo longue", 'Automatic creation of Shorts from a long video', 'La creazione automatica di Shorts da un video lungo', 'La creación automática de Shorts a partir de un vídeo largo'),
    ("Fiche de mise à jour non signée par l'éditeur de FilCutPush : ignorée.", 'Update file not signed by the FilCutPush publisher: ignored.', "Scheda di aggiornamento non firmata dall'editore di FilCutPush: ignorata.", 'Ficha de actualización no firmada por el editor de FilCutPush: ignorada.'),
    ('Cette mise à jour est destinée à une autre édition de FilCutPush.', 'This update is for another edition of FilCutPush.', "Questo aggiornamento è per un'altra edizione di FilCutPush.", 'Esta actualización es para otra edición de FilCutPush.'),
    ('Fiche de mise à jour incomplète (adresse ou empreinte).', 'Incomplete update file (address or fingerprint).', 'Scheda di aggiornamento incompleta (indirizzo o impronta).', 'Ficha de actualización incompleta (dirección o huella).'),
    ('Impossible de vérifier les mises à jour (connexion ?) : {err}', 'Cannot check for updates (connection?): {err}', 'Impossibile verificare gli aggiornamenti (connessione?): {err}', 'No se pueden comprobar las actualizaciones (¿conexión?): {err}'),
    ('Les mises à jour ne sont pas configurées.', 'Updates are not configured.', 'Gli aggiornamenti non sono configurati.', 'Las actualizaciones no están configuradas.'),
    ('FilCutPush est déjà à jour.', 'FilCutPush is already up to date.', 'FilCutPush è già aggiornato.', 'FilCutPush ya está actualizado.'),
    ("L'installateur téléchargé ne correspond pas à la fiche signée : il a été effacé.", 'The downloaded installer does not match the signed file: it was deleted.', 'Il programma di installazione scaricato non corrisponde alla scheda firmata: è stato eliminato.', 'El instalador descargado no coincide con la ficha firmada: se ha borrado.'),
    ('Installation automatique disponible sous Windows seulement : ouvre {path}', 'Automatic installation is only available on Windows: open {path}', 'Installazione automatica disponibile solo su Windows: apri {path}', 'Instalación automática disponible solo en Windows: abre {path}'),
    ('Fiche de mise à jour illisible.', 'Unreadable update file.', 'Scheda di aggiornamento illeggibile.', 'Ficha de actualización ilegible.'),
    ('Installateur trop gros : téléchargement arrêté.', 'Installer too large: download stopped.', 'Programma di installazione troppo grande: download interrotto.', 'Instalador demasiado grande: descarga detenida.'),
    ('Mises à jour', 'Updates', 'Aggiornamenti', 'Actualizaciones'),
    ('Version installée : {v}', 'Installed version: {v}', 'Versione installata: {v}', 'Versión instalada: {v}'),
    ('Vérifier maintenant', 'Check now', 'Verifica ora', 'Comprobar ahora'),
    ('Télécharger et installer', 'Download and install', 'Scarica e installa', 'Descargar e instalar'),
    ('Les mises à jour ne sont pas configurées sur cet ordinateur.', 'Updates are not configured on this computer.', 'Gli aggiornamenti non sono configurati su questo computer.', 'Las actualizaciones no están configuradas en este ordenador.'),
    ('FilCutPush est à jour.', 'FilCutPush is up to date.', 'FilCutPush è aggiornato.', 'FilCutPush está actualizado.'),
    ('Nouvelle version disponible : {v}', 'New version available: {v}', 'Nuova versione disponibile: {v}', 'Nueva versión disponible: {v}'),
    ('Vérification…', 'Checking…', 'Verifica…', 'Comprobando…'),
    ("Téléchargement et vérification de l'installateur…", 'Downloading and checking the installer…', 'Download e verifica del programma di installazione…', 'Descargando y comprobando el instalador…'),
    ("L'installateur s'ouvre : suis ses étapes (il demandera de fermer FilCutPush).", 'The installer is opening: follow its steps (it will ask you to close FilCutPush).', 'Il programma di installazione si apre: segui i passaggi (chiederà di chiudere FilCutPush).', 'El instalador se abre: sigue sus pasos (pedirá cerrar FilCutPush).'),
    ("Le suivi d'objet a besoin d'OpenCV. Dans le dossier de l'application, lance : {cmd}", 'Object tracking needs OpenCV. In the application folder, run: {cmd}', "Il tracciamento degli oggetti ha bisogno di OpenCV. Nella cartella dell'applicazione, esegui: {cmd}", 'El seguimiento de objetos necesita OpenCV. En la carpeta de la aplicación, ejecuta: {cmd}'),
    ("Le suivi d'objet marche sur une vidéo.", 'Object tracking works on a video.', 'Il tracciamento funziona su un video.', 'El seguimiento funciona con un vídeo.'),
    ('Passage trop court pour suivre un objet.', 'Section too short to track an object.', 'Passaggio troppo breve per tracciare un oggetto.', 'Fragmento demasiado corto para seguir un objeto.'),
    ("Cadre invalide : trace un rectangle autour de l'objet.", 'Invalid box: draw a rectangle around the object.', "Riquadro non valido: traccia un rettangolo attorno all'oggetto.", 'Recuadro no válido: dibuja un rectángulo alrededor del objeto.'),
    ('Vidéo illisible à cet endroit.', 'Unreadable video at this point.', 'Video illeggibile in questo punto.', 'Vídeo ilegible en este punto.'),
    ('Courbe de vitesse illisible : « {p} ». Écris par exemple : 0:1 ; 0.5:0.3 ; 1:1', 'Unreadable speed curve: “{p}”. Write for example: 0:1 ; 0.5:0.3 ; 1:1', 'Curva di velocità illeggibile: «{p}». Scrivi per esempio: 0:1 ; 0.5:0.3 ; 1:1', 'Curva de velocidad ilegible: «{p}». Escribe por ejemplo: 0:1 ; 0.5:0.3 ; 1:1'),
    ('PLAN {n}', 'SHOT {n}', 'INQUADRATURA {n}', 'PLANO {n}'),
    ('Double-clic sur un média, ou glisse-le ici', 'Double-click a media file, or drag it here', 'Doppio clic su un file, o trascinalo qui', 'Doble clic en un archivo, o arrástralo aquí'),
    ('Modèle introuvable : {name}', 'Template not found: {name}', 'Modello non trovato: {name}', 'Plantilla no encontrada: {name}'),
    ('⚠ Courbe de vitesse : cadrage « rogner » au lieu de « suivre le visage » pour ce clip', '⚠ Speed curve: “crop” framing instead of “follow the face” for this clip', '⚠ Curva di velocità: inquadratura «ritaglia» invece di «segui il volto» per questa clip', '⚠ Curva de velocidad: encuadre «recortar» en lugar de «seguir la cara» para este clip'),
    ('Le créateur de miniatures Pro (modèles de tendance)', 'The Pro thumbnail maker (trending templates)', 'Il creatore di miniature Pro (modelli di tendenza)', 'El creador de miniaturas Pro (plantillas de tendencia)'),
    ('⭐ Miniatures Pro : modèles de tendance', '⭐ Pro thumbnails: trending templates', '⭐ Miniature Pro: modelli di tendenza', '⭐ Miniaturas Pro: plantillas de tendencia'),
    ('Podcast face-à-face, réaction, avant / après, top, tuto, alerte : visages cadrés tout seuls, aperçu en direct, 3 variantes pour les tests A/B.', 'Face-to-face podcast, reaction, before / after, top, tutorial, alert: faces framed automatically, live preview, 3 variants for A/B tests.', 'Podcast faccia a faccia, reazione, prima / dopo, top, tutorial, allerta: volti inquadrati da soli, anteprima dal vivo, 3 varianti per i test A/B.', 'Pódcast cara a cara, reacción, antes / después, top, tutorial, alerta: caras encuadradas solas, vista previa en directo, 3 variantes para pruebas A/B.'),
    ('Licence enregistrée refusée : {erreur}', 'Saved licence rejected: {erreur}', 'Licenza salvata rifiutata: {erreur}', 'Licencia guardada rechazada: {erreur}'),
    ('Licence', 'Licence', 'Licenza', 'Licencia'),
    ('Clé de licence (reçue à l’achat)', 'Licence key (received on purchase)', "Chiave di licenza (ricevuta all'acquisto)", 'Clave de licencia (recibida al comprar)'),
    ('Activer', 'Activate', 'Attiva', 'Activar'),
    ("La licence s'active dans FilCutPush Pro.", 'The licence is activated in FilCutPush Pro.', 'La licenza si attiva in FilCutPush Pro.', 'La licencia se activa en FilCutPush Pro.'),
    ('État de la licence, activation d’une clé', 'Licence status, key activation', 'Stato della licenza, attivazione di una chiave', 'Estado de la licencia, activación de una clave'),
    ('Licence Pro', 'Pro licence', 'Licenza Pro', 'Licencia Pro'),
    ("L'export en 4K", '4K export', "L'esportazione in 4K", 'La exportación en 4K'),
    ("Le calage d'une traduction sur la voix", "Syncing a translation to the voice",
     "La sincronizzazione di una traduzione sulla voce", "La sincronización de una traducción con la voz"),
    ("La normalisation du son en deux passes", "Two-pass sound normalization",
     "La normalizzazione dell'audio in due passaggi", "La normalización del sonido en dos pasadas"),
    ("L'export en série (plusieurs vidéos d'un coup)", 'Batch export (several videos at once)', "L'esportazione in serie (più video in una volta)", 'La exportación en serie (varios vídeos a la vez)'),
    ("L'export vers Premiere Pro et DaVinci Resolve", 'Export to Premiere Pro and DaVinci Resolve', "L'esportazione verso Premiere Pro e DaVinci Resolve", 'La exportación a Premiere Pro y DaVinci Resolve'),
    ('Cette fonction', 'This feature', 'Questa funzione', 'Esta función'),
    ('{what} fait partie de FilCutPush Pro.', '{what} is part of FilCutPush Pro.', '{what} fa parte di FilCutPush Pro.', '{what} forma parte de FilCutPush Pro.'),
    ('Bouton « 🔒 Éditeur · Pro » en haut de FilCutPush.', '“🔒 Editor · Pro” button at the top of FilCutPush.', 'Pulsante « 🔒 Editor · Pro » in alto in FilCutPush.', 'Botón « 🔒 Editor · Pro » arriba en FilCutPush.'),
    ('{what} demande une licence FilCutPush Pro active.', '{what} requires an active FilCutPush Pro licence.', '{what} richiede una licenza FilCutPush Pro attiva.', '{what} requiere una licencia FilCutPush Pro activa.'),
    ('Colle ta clé de licence dans la page Pro (bouton « 🔒 Éditeur · Pro » en haut de FilCutPush).', 'Paste your licence key in the Pro page (“🔒 Editor · Pro” button at the top of FilCutPush).', 'Incolla la tua chiave di licenza nella pagina Pro (pulsante « 🔒 Editor · Pro » in alto in FilCutPush).', 'Pega tu clave de licencia en la página Pro (botón « 🔒 Editor · Pro » arriba en FilCutPush).'),
    ("Ce n'est pas une clé FilCutPush Pro (elle commence par « MSV-PRO- »).", 'This is not an FilCutPush Pro key (it starts with “MSV-PRO-”).', 'Non è una chiave FilCutPush Pro (inizia con « MSV-PRO- »).', 'No es una clave FilCutPush Pro (empieza por « MSV-PRO- »).'),
    ('Clé incomplète ou mal copiée : recopie-la en entier.', 'Incomplete or badly copied key: copy it again in full.', 'Chiave incompleta o copiata male: ricopiala per intero.', 'Clave incompleta o mal copiada: cópiala de nuevo entera.'),
    ('Clé non valide : recopie-la en entier, sans rien changer.', 'Invalid key: copy it again in full, without changing anything.', 'Chiave non valida: ricopiala per intero, senza cambiare nulla.', 'Clave no válida: cópiala de nuevo entera, sin cambiar nada.'),
    ("Cette clé n'est pas une licence FilCutPush Pro.", 'This key is not an FilCutPush Pro licence.', 'Questa chiave non è una licenza FilCutPush Pro.', 'Esta clave no es una licencia FilCutPush Pro.'),
    ('Cette licence a expiré le {date}.', 'This licence expired on {date}.', 'Questa licenza è scaduta il {date}.', 'Esta licencia caducó el {date}.'),
    ("Animation Like · Abonne-toi", "Like · Subscribe animation", "Animazione Like · Iscriviti", "Animación Like · Suscríbete"),
    ('Passer à Pro', 'Go Pro', 'Passa a Pro', 'Pasar a Pro'),
    ("Découvrir FilCutPush Pro, l'édition professionnelle", 'Discover FilCutPush Pro, the professional edition', "Scopri FilCutPush Pro, l'edizione professionale", 'Descubre FilCutPush Pro, la edición profesional'),
    ('Retour à FilCutPush', 'Back to FilCutPush', 'Torna a FilCutPush', 'Volver a FilCutPush'),
    ("L'éditeur vidéo (timeline, calques, effets, images clés)", 'The video editor (timeline, layers, effects, keyframes)', "L'editor video (timeline, livelli, effetti, fotogrammi chiave)", 'El editor de vídeo (línea de tiempo, capas, efectos, fotogramas clave)'),
    ('Activer ma licence', 'Activate my licence', 'Attiva la mia licenza', 'Activar mi licencia'),
    ('Découvrir FilCutPush Pro', 'Discover FilCutPush Pro', 'Scopri FilCutPush Pro', 'Descubrir FilCutPush Pro'),
    ('Éditeur FilCutPush', 'FilCutPush Editor', 'Editor FilCutPush', 'Editor FilCutPush'),
    ("L'édition professionnelle de FilCutPush.", 'The professional edition of FilCutPush.', "L'edizione professionale di FilCutPush.", 'La edición profesional de FilCutPush.'),
    ('Ce que Pro apporte', 'What Pro adds', 'Cosa aggiunge Pro', 'Lo que aporta Pro'),
    ('Bientôt', 'Coming soon', 'Prossimamente', 'Próximamente'),
    ('Aucun composant GPL : pensée pour un usage professionnel et commercial.', 'No GPL component: designed for professional and commercial use.', 'Nessun componente GPL: pensata per un uso professionale e commerciale.', 'Ningún componente GPL: pensada para un uso profesional y comercial.'),
    ('Vidéo encodée par la carte graphique (NVIDIA, Intel, AMD) ou par Windows.', 'Video encoded by the graphics card (NVIDIA, Intel, AMD) or by Windows.', 'Video codificato dalla scheda grafica (NVIDIA, Intel, AMD) o da Windows.', 'Vídeo codificado por la tarjeta gráfica (NVIDIA, Intel, AMD) o por Windows.'),
    ("Application de bureau : l'éditeur dans sa propre fenêtre, sans navigateur.", 'Desktop app: the editor in its own window, no browser needed.', "App desktop: l'editor nella sua finestra, senza browser.", 'Aplicación de escritorio: el editor en su propia ventana, sin navegador.'),
    ("L'éditeur vidéo avec timeline : calques, effets, images clés, courbes de vitesse, suivi d'objet, modèles de montage.", 'The video editor with a timeline: layers, effects, keyframes, speed curves, object tracking, editing templates.', "L'editor video con timeline: livelli, effetti, keyframe, curve di velocità, tracciamento degli oggetti, modelli di montaggio.", 'El editor de vídeo con línea de tiempo: capas, efectos, fotogramas clave, curvas de velocidad, seguimiento de objetos, plantillas de edición.'),
    ("Les outils de montage de l'édition libre : sous-titres animés, recadrage sur le visage, filtres LUT.", 'The editing tools of the free edition: animated subtitles, face reframing, LUT filters.', "Gli strumenti di montaggio dell'edizione libera: sottotitoli animati, inquadratura sul volto, filtri LUT.", 'Las herramientas de edición de la edición libre: subtítulos animados, encuadre en la cara, filtros LUT.'),
    ('Export en 4K', '4K export', 'Esportazione in 4K', 'Exportación en 4K'),
    ('Export vers Premiere Pro et DaVinci Resolve', 'Export to Premiere Pro and DaVinci Resolve', 'Esportazione verso Premiere Pro e DaVinci Resolve', 'Exportación a Premiere Pro y DaVinci Resolve'),
    ("Plusieurs vidéos d'un coup", 'Several videos at once', 'Più video in una volta', 'Varios vídeos a la vez'),
    ('Clé de licence', 'Licence key', 'Chiave di licenza', 'Clave de licencia'),
    ('Démarrer FilCutPush Pro', 'Start FilCutPush Pro', 'Avvia FilCutPush Pro', 'Iniciar FilCutPush Pro'),
    ('Ouvrir FilCutPush Pro', 'Open FilCutPush Pro', 'Apri FilCutPush Pro', 'Abrir FilCutPush Pro'),
    ("FilCutPush Pro démarre… La première fois, l'installation prend quelques minutes : laisse sa fenêtre noire ouverte.", 'FilCutPush Pro is starting… The first time, installation takes a few minutes: keep its black window open.', "FilCutPush Pro si avvia… La prima volta l'installazione richiede qualche minuto: lascia aperta la sua finestra nera.", 'FilCutPush Pro se está iniciando… La primera vez, la instalación tarda unos minutos: deja abierta su ventana negra.'),
    ('FilCutPush Pro met du temps à démarrer. Regarde sa fenêtre noire pour voir où il en est.', 'FilCutPush Pro is taking a while to start. Check its black window to see how it is going.', "FilCutPush Pro ci mette un po' ad avviarsi. Guarda la sua finestra nera per vedere a che punto è.", 'FilCutPush Pro tarda en iniciarse. Mira su ventana negra para ver cómo va.'),
    ('Impossible de démarrer FilCutPush Pro.', 'FilCutPush Pro could not be started.', 'Impossibile avviare FilCutPush Pro.', 'No se pudo iniciar FilCutPush Pro.'),
    ('FilCutPush Pro n’est pas installé sur cet ordinateur.', 'FilCutPush Pro is not installed on this computer.', 'FilCutPush Pro non è installato su questo computer.', 'FilCutPush Pro no está instalado en este ordenador.'),
    ('Obtenir FilCutPush Pro', 'Get FilCutPush Pro', 'Ottieni FilCutPush Pro', 'Obtener FilCutPush Pro'),
    ('La vente de FilCutPush Pro ouvrira bientôt.', 'FilCutPush Pro will be on sale soon.', 'FilCutPush Pro sarà presto in vendita.', 'FilCutPush Pro estará pronto a la venta.'),
    ("Ce fichier n'est pas une image animée.", "This file is not an animated image.",
     "Questo file non è un'immagine animata.", "Este archivo no es una imagen animada."),
    ("Fond", "Background", "Sfondo", "Fondo"),
    ("Lumières du fond", "Background lights", "Luci dello sfondo", "Luces del fondo"),
    ("Accent (*mots*, bouton)", "Accent (*words*, button)", "Accento (*parole*, pulsante)",
     "Acento (*palabras*, botón)"),
    ("Actualiser l'aperçu", "Refresh preview", "Aggiorna l'anteprima", "Actualizar la vista previa"),
    ("Créer la scène (vidéo)", "Create the scene (video)", "Crea la scena (video)", "Crear la escena (vídeo)"),
    ("Ajouter à la timeline", "Add to timeline", "Aggiungi alla timeline", "Añadir a la línea de tiempo"),
    ("Création de la scène", "Creating the scene", "Creazione della scena", "Creando la escena"),
    ("Scène créée : {name}", "Scene created: {name}", "Scena creata: {name}", "Escena creada: {name}"),
    ("Scène ajoutée à la fin de la timeline (onglet Montage).", "Scene added at the end of the timeline (Editor tab).",
     "Scena aggiunta alla fine della timeline (scheda Montaggio).",
     "Escena añadida al final de la línea de tiempo (pestaña Edición)."),
    ("Crée d'abord la scène (bouton « Créer la scène »).", "Create the scene first (“Create the scene” button).",
     "Crea prima la scena (pulsante « Crea la scena »).", "Crea primero la escena (botón «Crear la escena»)."),
    # ---- messages d'erreur : problème + que faire (core/errors.py)
    ("Un problème est survenu", "Something went wrong", "Si è verificato un problema", "Se ha producido un problema"),
    ("Que faire : ", "What to do: ", "Cosa fare: ", "Qué hacer: "),
    ("Détail technique : ", "Technical detail: ", "Dettaglio tecnico: ", "Detalle técnico: "),
    ("Journal complet : {path}", "Full log: {path}", "Registro completo: {path}", "Registro completo: {path}"),
    ("Le fichier de projet n'est pas un JSON valide (ligne {l}, colonne {c}).",
     "The project file is not valid JSON (line {l}, column {c}).",
     "Il file di progetto non è un JSON valido (riga {l}, colonna {c}).",
     "El archivo de proyecto no es un JSON válido (línea {l}, columna {c})."),
    ("Charge un projet enregistré par FilCutPush, ou corrige le fichier dans un éditeur de texte (virgule ou guillemet "
     "manquant à l'endroit indiqué).",
     "Load a project saved by FilCutPush, or fix the file in a text editor (missing comma or quote at the position shown).",
     "Carica un progetto salvato da FilCutPush, oppure correggi il file in un editor di testo (virgola o virgolette "
     "mancanti nel punto indicato).",
     "Carga un proyecto guardado por FilCutPush, o corrige el archivo en un editor de texto (falta una coma o unas "
     "comillas en el lugar indicado)."),
    ("Le fichier (CSV ou texte) n'est pas lisible.", "The file (CSV or text) cannot be read.",
     "Il file (CSV o testo) non è leggibile.", "El archivo (CSV o texto) no se puede leer."),
    ("Enregistre-le en « CSV UTF-8 » (Excel : Fichier → Enregistrer sous → CSV UTF-8), avec « ; » ou « , » comme "
     "séparateur et une ligne d'en-tête (voir les exemples de CSV).",
     "Save it as “CSV UTF-8” (Excel: File → Save As → CSV UTF-8), with “;” or “,” as separator and a header row "
     "(see the CSV examples).",
     "Salvalo come « CSV UTF-8 » (Excel: File → Salva con nome → CSV UTF-8), con « ; » o « , » come separatore e "
     "una riga di intestazione (vedi gli esempi di CSV).",
     "Guárdalo como «CSV UTF-8» (Excel: Archivo → Guardar como → CSV UTF-8), con «;» o «,» como separador y una "
     "fila de encabezado (mira los ejemplos de CSV)."),
    ("Un fichier vidéo ou audio est abîmé ou incomplet.", "A video or audio file is damaged or incomplete.",
     "Un file video o audio è danneggiato o incompleto.", "Un archivo de vídeo o audio está dañado o incompleto."),
    ("S'il est encore en cours de téléchargement ou de copie, attends la fin. Sinon, ouvre-le dans un lecteur vidéo "
     "pour vérifier, puis re-télécharge-le ou réexporte-le en MP4 (H.264).",
     "If it is still downloading or copying, wait until it finishes. Otherwise, open it in a video player to check, "
     "then download it again or re-export it as MP4 (H.264).",
     "Se è ancora in download o in copia, aspetta che finisca. Altrimenti aprilo in un lettore video per "
     "controllarlo, poi scaricalo di nuovo o riesportalo in MP4 (H.264).",
     "Si todavía se está descargando o copiando, espera a que termine. Si no, ábrelo en un reproductor para "
     "comprobarlo y vuelve a descargarlo o a exportarlo en MP4 (H.264)."),
    ("FFmpeg ne trouve pas un des fichiers du projet.", "FFmpeg cannot find one of the project files.",
     "FFmpeg non trova uno dei file del progetto.", "FFmpeg no encuentra uno de los archivos del proyecto."),
    ("Vérifie qu'aucun fichier n'a été déplacé ou renommé : réimporte-le dans la médiathèque et remplace-le dans la "
     "timeline, la voix off, la musique ou les calques.",
     "Check that no file was moved or renamed: import it again into the library and replace it in the timeline, "
     "voice-over, music or layers.",
     "Controlla che nessun file sia stato spostato o rinominato: reimportalo nella libreria e sostituiscilo nella "
     "timeline, nella voce fuori campo, nella musica o nei livelli.",
     "Comprueba que ningún archivo se haya movido o renombrado: vuelve a importarlo en la biblioteca y sustitúyelo "
     "en la línea de tiempo, la voz en off, la música o las capas."),
    ("Un fichier est verrouillé par un autre programme.", "A file is locked by another program.",
     "Un file è bloccato da un altro programma.", "Un archivo está bloqueado por otro programa."),
    ("Ferme le lecteur vidéo, l'explorateur ou le logiciel qui utilise le fichier, puis relance.",
     "Close the video player, file explorer or software using the file, then try again.",
     "Chiudi il lettore video, Esplora file o il programma che usa il file, poi riprova.",
     "Cierra el reproductor, el explorador o el programa que usa el archivo y vuelve a intentarlo."),
    ("Le disque est plein.", "The disk is full.", "Il disco è pieno.", "El disco está lleno."),
    ("Libère de l'espace (anciens rendus du dossier sorties, corbeille), puis relance.",
     "Free up space (old renders in the sorties folder, recycle bin), then try again.",
     "Libera spazio (vecchi render nella cartella sorties, cestino), poi riprova.",
     "Libera espacio (renders antiguos de la carpeta sorties, papelera) y vuelve a intentarlo."),
    ("L'encodeur de la carte graphique n'est pas disponible sur cet ordinateur.",
     "The graphics card encoder is not available on this computer.",
     "L'encoder della scheda grafica non è disponibile su questo computer.",
     "El codificador de la tarjeta gráfica no está disponible en este ordenador."),
    ("Dans « Format et rendu », choisis l'encodeur « cpu (x264) ».",
     "In “Format and render”, choose the “cpu (x264)” encoder.",
     "In « Formato e rendering », scegli l'encoder « cpu (x264) ».",
     "En «Formato y renderizado», elige el codificador «cpu (x264)»."),
    ("L'ordinateur manque de mémoire.", "The computer is out of memory.", "Il computer non ha abbastanza memoria.",
     "El ordenador no tiene suficiente memoria."),
    ("Ferme d'autres programmes, utilise l'aperçu rapide ou une qualité plus basse, ou découpe la vidéo.",
     "Close other programs, use the quick preview or a lower quality, or split the video.",
     "Chiudi altri programmi, usa l'anteprima rapida o una qualità più bassa, oppure dividi il video.",
     "Cierra otros programas, usa la vista previa rápida o una calidad más baja, o divide el vídeo."),
    ("FFmpeg n'a pas pu fabriquer la vidéo.", "FFmpeg could not build the video.", "FFmpeg non è riuscito a creare il video.",
     "FFmpeg no ha podido crear el vídeo."),
    ("Lance un aperçu rapide avec un seul extrait à la fois pour trouver le fichier en cause, vérifie ses heures de "
     "début et de fin, puis relance.",
     "Run a quick preview with one clip at a time to find the faulty file, check its start and end times, then try "
     "again.",
     "Fai un'anteprima rapida con una clip alla volta per trovare il file che dà problemi, controlla inizio e fine, "
     "poi riprova.",
     "Haz una vista previa rápida con un solo fragmento cada vez para encontrar el archivo que falla, comprueba su "
     "inicio y su fin y vuelve a intentarlo."),
    ("La voix Piper n'a produit aucun son.", "The Piper voice produced no sound.", "La voce Piper non ha prodotto alcun suono.",
     "La voz Piper no ha producido ningún sonido."),
    ("La voix Piper n'a produit aucun son pour « {text} ».", "The Piper voice produced no sound for “{text}”.",
     "La voce Piper non ha prodotto alcun suono per « {text} ».", "La voz Piper no ha producido ningún sonido para «{text}»."),
    ("Vérifie que le texte contient des mots (pas seulement des chiffres ou des symboles). Si l'erreur touche "
     "toutes les phrases, réinstalle le moteur de voix compatible : {cmd}",
     "Check that the text contains words (not only numbers or symbols). If every sentence fails, reinstall the "
     "compatible voice engine: {cmd}",
     "Controlla che il testo contenga parole (non solo numeri o simboli). Se l'errore riguarda tutte le frasi, "
     "reinstalla il motore vocale compatibile: {cmd}",
     "Comprueba que el texto contiene palabras (no solo números o símbolos). Si falla con todas las frases, "
     "reinstala el motor de voz compatible: {cmd}"),
    ("Piper n'est pas installé. Dans le dossier de l'application, lance : {cmd}",
     "Piper is not installed. In the application folder, run: {cmd}",
     "Piper non è installato. Nella cartella dell'applicazione, esegui: {cmd}",
     "Piper no está instalado. En la carpeta de la aplicación, ejecuta: {cmd}"),
    ("La version {v} de sherpa-onnx ne sait plus faire parler les voix Piper. Remets la version compatible : {cmd}",
     "sherpa-onnx version {v} can no longer speak with Piper voices. Reinstall the compatible version: {cmd}",
     "La versione {v} di sherpa-onnx non sa più far parlare le voci Piper. Reinstalla la versione compatibile: {cmd}",
     "La versión {v} de sherpa-onnx ya no puede hacer hablar a las voces Piper. Vuelve a instalar la versión "
     "compatible: {cmd}"),
    ("Un module Python manque : {mod}.", "A Python module is missing: {mod}.", "Manca un modulo Python: {mod}.",
     "Falta un módulo de Python: {mod}."),
    ("Dans le dossier de l'application, lance : {cmd}", "In the application folder, run: {cmd}",
     "Nella cartella dell'applicazione, esegui: {cmd}", "En la carpeta de la aplicación, ejecuta: {cmd}"),
    ("Fichier introuvable : {name}", "File not found: {name}", "File non trovato: {name}",
     "Archivo no encontrado: {name}"),
    ("Il a été déplacé, renommé ou supprimé. Réimporte-le dans la médiathèque et remets-le à sa place (timeline, "
     "calques, voix off ou musique).",
     "It was moved, renamed or deleted. Import it again into the library and put it back in place (timeline, "
     "layers, voice-over or music).",
     "È stato spostato, rinominato o eliminato. Reimportalo nella libreria e rimettilo al suo posto (timeline, "
     "livelli, voce fuori campo o musica).",
     "Se ha movido, renombrado o eliminado. Vuelve a importarlo en la biblioteca y ponlo en su sitio (línea de "
     "tiempo, capas, voz en off o música)."),
    ("Accès refusé au fichier {name}.", "Access denied to the file {name}.", "Accesso negato al file {name}.",
     "Acceso denegado al archivo {name}."),
    ("Ferme le programme qui l'utilise (lecteur vidéo, Excel…) ou choisis un autre dossier, puis relance.",
     "Close the program using it (video player, Excel…) or choose another folder, then try again.",
     "Chiudi il programma che lo usa (lettore video, Excel…) o scegli un'altra cartella, poi riprova.",
     "Cierra el programa que lo usa (reproductor, Excel…) o elige otra carpeta y vuelve a intentarlo."),
    ("Pas de connexion à Internet (ou le service ne répond pas).", "No Internet connection (or the service is not "
     "responding).", "Nessuna connessione a Internet (o il servizio non risponde).",
     "No hay conexión a Internet (o el servicio no responde)."),
    ("Vérifie ta connexion : elle est nécessaire pour ElevenLabs et pour le premier téléchargement d'une voix Piper "
     "ou d'un modèle Whisper. Le montage, lui, fonctionne hors ligne.",
     "Check your connection: it is needed for ElevenLabs and for the first download of a Piper voice or a Whisper "
     "model. Editing itself works offline.",
     "Controlla la connessione: serve per ElevenLabs e per il primo download di una voce Piper o di un modello "
     "Whisper. Il montaggio invece funziona offline.",
     "Comprueba tu conexión: hace falta para ElevenLabs y para la primera descarga de una voz Piper o de un modelo "
     "Whisper. La edición funciona sin conexión."),
    ("Cette image n'est pas lisible.", "This image cannot be read.", "Questa immagine non è leggibile.",
     "Esta imagen no se puede leer."),
    ("Convertis-la en PNG ou en JPG, puis réimporte-la.", "Convert it to PNG or JPG, then import it again.",
     "Convertila in PNG o JPG, poi reimportala.", "Conviértela a PNG o JPG y vuelve a importarla."),
    ("Corrige la valeur indiquée puis relance.", "Fix the value shown, then try again.",
     "Correggi il valore indicato, poi riprova.", "Corrige el valor indicado y vuelve a intentarlo."),
    ("Erreur interne de FilCutPush ({kind}).", "FilCutPush internal error ({kind}).", "Errore interno di FilCutPush ({kind}).",
     "Error interno de FilCutPush ({kind})."),
    ("Ce n'est pas de ta faute. Réessaie une fois ; si l'erreur revient, envoie le fichier journal_erreurs.log au "
     "développeur (GitHub → Issues) en expliquant ce que tu faisais.",
     "It's not your fault. Try once more; if the error comes back, send the journal_erreurs.log file to the "
     "developer (GitHub → Issues) and explain what you were doing.",
     "Non è colpa tua. Riprova una volta; se l'errore ritorna, invia il file journal_erreurs.log allo sviluppatore "
     "(GitHub → Issues) spiegando cosa stavi facendo.",
     "No es culpa tuya. Vuelve a intentarlo una vez; si el error se repite, envía el archivo journal_erreurs.log al "
     "desarrollador (GitHub → Issues) explicando lo que estabas haciendo."),
    # erreurs de sens dans la timeline et les calques
    ("Ligne {n} de la timeline : ", "Timeline row {n}: ", "Riga {n} della timeline: ", "Fila {n} de la línea de tiempo: "),
    ("fichier introuvable ({name}).", "file not found ({name}).", "file non trovato ({name}).",
     "archivo no encontrado ({name})."),
    ("Le fichier a été déplacé, renommé ou supprimé : réimporte-le puis corrige la colonne « fichier » (ou retire la "
     "ligne).",
     "The file was moved, renamed or deleted: import it again and fix the “file” column (or remove the row).",
     "Il file è stato spostato, rinominato o eliminato: reimportalo e correggi la colonna « file » (o togli la riga).",
     "El archivo se ha movido, renombrado o eliminado: vuelve a importarlo y corrige la columna «archivo» (o quita "
     "la fila)."),
    ("ce fichier n'est ni une vidéo ni une image ({name}).", "this file is neither a video nor an image ({name}).",
     "questo file non è né un video né un'immagine ({name}).", "este archivo no es ni un vídeo ni una imagen ({name})."),
    ("Un fichier audio va dans « Audio » (voix off ou musique), pas dans la timeline.",
     "An audio file goes in “Audio” (voice-over or music), not in the timeline.",
     "Un file audio va in « Audio » (voce fuori campo o musica), non nella timeline.",
     "Un archivo de audio va en «Audio» (voz en off o música), no en la línea de tiempo."),
    ("vitesse {v:g} impossible.", "speed {v:g} is not possible.", "velocità {v:g} impossibile.",
     "velocidad {v:g} imposible."),
    ("Écris une vitesse entre 0,1 et 4 (1 = normale, 2 = deux fois plus rapide).",
     "Enter a speed between 0.1 and 4 (1 = normal, 2 = twice as fast).",
     "Scrivi una velocità tra 0,1 e 4 (1 = normale, 2 = due volte più veloce).",
     "Escribe una velocidad entre 0,1 y 4 (1 = normal, 2 = el doble de rápido)."),
    ("volume négatif.", "negative volume.", "volume negativo.", "volumen negativo."),
    ("Écris un volume entre 0 (muet) et 2 (double).", "Enter a volume between 0 (muted) and 2 (double).",
     "Scrivi un volume tra 0 (muto) e 2 (doppio).", "Escribe un volumen entre 0 (silencio) y 2 (doble)."),
    ("le début ({s:g} s) est après la fin du fichier ({d:.1f} s).",
     "the start ({s:g} s) is after the end of the file ({d:.1f} s).",
     "l'inizio ({s:g} s) è dopo la fine del file ({d:.1f} s).",
     "el inicio ({s:g} s) está después del final del archivo ({d:.1f} s)."),
    ("Écris un début plus petit que {d:.1f} s (colonne « début »).",
     "Enter a start smaller than {d:.1f} s (“start” column).",
     "Scrivi un inizio più piccolo di {d:.1f} s (colonna « inizio »).",
     "Escribe un inicio menor que {d:.1f} s (columna «inicio»)."),
    ("la fin ({e:g} s) est avant le début ({s:g} s).", "the end ({e:g} s) is before the start ({s:g} s).",
     "la fine ({e:g} s) è prima dell'inizio ({s:g} s).", "el fin ({e:g} s) está antes del inicio ({s:g} s)."),
    ("Corrige les colonnes « début » et « fin » : la fin doit être plus grande que le début (laisse « fin » vide pour "
     "aller jusqu'au bout du fichier).",
     "Fix the “start” and “end” columns: the end must be greater than the start (leave “end” empty to go to the end "
     "of the file).",
     "Correggi le colonne « inizio » e « fine »: la fine deve essere più grande dell'inizio (lascia « fine » vuota "
     "per arrivare alla fine del file).",
     "Corrige las columnas «inicio» y «fin»: el fin debe ser mayor que el inicio (deja «fin» vacío para llegar al "
     "final del archivo)."),
    ("Écris le recadrage en % retirés de chaque bord, dans l'ordre gauche/haut/droite/bas, par exemple 10/0/10/0 "
     "(ou laisse la case vide).",
     "Enter the crop as % removed from each edge, in the order left/top/right/bottom, e.g. 10/0/10/0 (or leave the "
     "cell empty).",
     "Scrivi il ritaglio in % tolti da ogni bordo, nell'ordine sinistra/alto/destra/basso, per esempio 10/0/10/0 "
     "(o lascia la cella vuota).",
     "Escribe el recorte en % quitado de cada borde, en el orden izquierda/arriba/derecha/abajo, por ejemplo "
     "10/0/10/0 (o deja la celda vacía)."),
    ("L'heure d'apparition ne peut pas être négative.", "The appearance time cannot be negative.",
     "Il momento di comparsa non può essere negativo.", "El momento de aparición no puede ser negativo."),
    ("Écris 0 ou plus dans « Apparaît à ».", "Enter 0 or more in “Appears at”.", "Scrivi 0 o più in « Appare a ».",
     "Escribe 0 o más en «Aparece en»."),
    ("Le calque disparaîtrait ({e:g} s) avant d'apparaître ({s:g} s).",
     "The layer would disappear ({e:g} s) before appearing ({s:g} s).",
     "Il livello scomparirebbe ({e:g} s) prima di apparire ({s:g} s).",
     "La capa desaparecería ({e:g} s) antes de aparecer ({s:g} s)."),
    ("Mets dans « Disparaît à » une heure plus grande que « Apparaît à », ou 0 pour garder le calque jusqu'à la fin.",
     "Put a time greater than “Appears at” in “Disappears at”, or 0 to keep the layer until the end.",
     "Metti in « Scompare a » un tempo più grande di « Appare a », oppure 0 per tenere il livello fino alla fine.",
     "Pon en «Desaparece en» un tiempo mayor que «Aparece en», o 0 para mantener la capa hasta el final."),
    # animations et positions des calques
    ("fondu", "fade", "dissolvenza", "fundido"),
    ("montée", "rise", "salita", "subida"),
    ("haut", "top", "in alto", "arriba"),
    ("bas", "bottom", "in basso", "abajo"),
    # mouvements des images fixes
    ("panoramique vers la droite", "pan right", "panoramica a destra", "paneo a la derecha"),
    ("panoramique vers la gauche", "pan left", "panoramica a sinistra", "paneo a la izquierda"),
    ("Ken Burns", "Ken Burns", "Ken Burns", "Ken Burns"),
    # colonnes des tableaux
    ("mouvement", "motion", "movimento", "movimiento"),
    ("largeur_%", "width_%", "larghezza_%", "ancho_%"),
    ("opacité", "opacity", "opacità", "opacidad"),
    ("animation", "animation", "animazione", "animación"),
    ("texte", "text", "testo", "texto"),
    ("taille", "size", "dimensione", "tamaño"),
    ("effet", "effect", "effetto", "efecto"),
    ("intensité", "intensity", "intensità", "intensidad"),

    # ---- stickers
    ("pulsation", "pulse", "pulsazione", "pulsación"),
    ("rebond", "bounce", "rimbalzo", "rebote"),
    ("balancement", "swing", "oscillazione", "balanceo"),
    ("Sticker", "Sticker", "Sticker", "Sticker"),
    ("Clique sur un sticker (ou choisis un emoji), règle son animation puis « Ajouter le sticker ». Il rejoint le "
     "tableau des incrustations, où tu peux encore le modifier.",
     "Click a sticker (or pick an emoji), set its animation, then “Add sticker”. It joins the overlay table, where "
     "you can still edit it.",
     "Clicca su uno sticker (o scegli un'emoji), regola l'animazione e poi « Aggiungi lo sticker ». Finisce nella "
     "tabella delle sovrapposizioni, dove puoi ancora modificarlo.",
     "Haz clic en un sticker (o elige un emoji), ajusta su animación y luego «Añadir el sticker». Pasa a la tabla "
     "de superposiciones, donde aún puedes modificarlo."),
    ("Emoji", "Emoji", "Emoji", "Emoji"),
    ("ou colle le tien (Windows + point)", "or paste your own (Windows + period)", "o incolla la tua (Windows + punto)",
     "o pega el tuyo (Windows + punto)"),
    ("Utiliser cet emoji", "Use this emoji", "Usa questa emoji", "Usar este emoji"),
    ("Importer un sticker", "Import a sticker", "Importa uno sticker", "Importar un sticker"),
    ("Sticker choisi", "Chosen sticker", "Sticker scelto", "Sticker elegido"),
    ("Sticker choisi : {name}", "Chosen sticker: {name}", "Sticker scelto: {name}", "Sticker elegido: {name}"),
    ("PNG, GIF, WebP animé ou WebM transparent : ton propre sticker passe par « Importer un sticker ».",
     "PNG, GIF, animated WebP or transparent WebM: add your own sticker with “Import a sticker”.",
     "PNG, GIF, WebP animato o WebM trasparente: il tuo sticker passa da « Importa uno sticker ».",
     "PNG, GIF, WebP animado o WebM transparente: tu propio sticker se añade con «Importar un sticker»."),
    ("Animation", "Animation", "Animazione", "Animación"),
    ("pulsation, rebond et balancement bougent tant que le sticker est à l'écran",
     "pulse, bounce and swing keep moving while the sticker is on screen",
     "pulsazione, rimbalzo e oscillazione si muovono finché lo sticker è sullo schermo",
     "pulsación, rebote y balanceo se mueven mientras el sticker está en pantalla"),
    ("Ajouter le sticker", "Add sticker", "Aggiungi lo sticker", "Añadir el sticker"),
    ("Un sticker doit être une image (PNG, GIF, WebP) ou une vidéo transparente (WebM).",
     "A sticker must be an image (PNG, GIF, WebP) or a transparent video (WebM).",
     "Uno sticker deve essere un'immagine (PNG, GIF, WebP) o un video trasparente (WebM).",
     "Un sticker debe ser una imagen (PNG, GIF, WebP) o un vídeo transparente (WebM)."),
    ("⚠ cette vidéo n'est pas transparente : elle s'affichera comme une carte.",
     "⚠ this video is not transparent: it will be shown as a card.",
     "⚠ questo video non è trasparente: verrà mostrato come una scheda.",
     "⚠ este vídeo no es transparente: se mostrará como una tarjeta."),
    ("Choisis un fichier.", "Choose a file.", "Scegli un file.", "Elige un archivo."),
    ("Clique d'abord sur un sticker (ou choisis un emoji).", "First click a sticker (or pick an emoji).",
     "Prima clicca su uno sticker (o scegli un'emoji).", "Primero haz clic en un sticker (o elige un emoji)."),
    ("Choisis ou colle un emoji (un seul).", "Pick or paste one emoji.", "Scegli o incolla un'emoji (una sola).",
     "Elige o pega un emoji (solo uno)."),
    ("Exemple : 🔥 😂 👀 — copie-le depuis le clavier emoji (Windows + point).",
     "Example: 🔥 😂 👀 — copy it from the emoji keyboard (Windows + period).",
     "Esempio: 🔥 😂 👀 — copiala dalla tastiera emoji (Windows + punto).",
     "Ejemplo: 🔥 😂 👀 — cópialo desde el teclado de emojis (Windows + punto)."),
    ("Aucune police d'emoji en couleur sur cet ordinateur.", "No color emoji font on this computer.",
     "Nessun font di emoji a colori su questo computer.", "No hay ninguna fuente de emojis en color en este ordenador."),
    ("Importe plutôt une image PNG transparente comme sticker.", "Import a transparent PNG image as a sticker instead.",
     "Importa invece un'immagine PNG trasparente come sticker.",
     "Importa en su lugar una imagen PNG transparente como sticker."),
    ("Cet emoji n'existe pas dans la police du système.", "This emoji is not in the system font.",
     "Questa emoji non esiste nel font di sistema.", "Este emoji no existe en la fuente del sistema."),
    ("Essaie un autre emoji.", "Try another emoji.", "Prova un'altra emoji.", "Prueba otro emoji."),
    # stickers intégrés (noms affichés et textes dessinés)
    ("bouton S'abonner", "Subscribe button", "pulsante Iscriviti", "botón Suscribirse"),
    ("cœur", "heart", "cuore", "corazón"),
    ("étoile", "star", "stella", "estrella"),
    ("flèche droite", "right arrow", "freccia a destra", "flecha derecha"),
    ("flèche gauche", "left arrow", "freccia a sinistra", "flecha izquierda"),
    ("flèche haut", "up arrow", "freccia in alto", "flecha arriba"),
    ("flèche bas", "down arrow", "freccia in basso", "flecha abajo"),
    ("cercle rouge", "red circle", "cerchio rosso", "círculo rojo"),
    ("éclair", "lightning", "fulmine", "rayo"),
    ("coche", "check mark", "spunta", "marca de verificación"),
    ("croix", "cross", "croce", "cruz"),
    ("badge Nouveau", "New badge", "badge Nuovo", "insignia Nuevo"),
    ("Nouveau", "New", "Nuovo", "Nuevo"),
    ("WOW !", "WOW!", "WOW!", "¡WOW!"),

    # ---- effets spéciaux
    ("Effets spéciaux", "Special effects", "Effetti speciali", "Efectos especiales"),
    ("secousse, zoom, flash, filtres", "shake, zoom, flash, filters", "scossa, zoom, flash, filtri",
     "sacudida, zoom, flash, filtros"),
    ("Sur un passage de la vidéo finale, sous les calques : stickers, textes et sous-titres restent nets par-dessus. "
     "« Fin » vide ou 0 = jusqu'à la fin.",
     "On a part of the final video, below the layers: stickers, text and subtitles stay sharp on top. "
     "Empty or 0 “End” = until the end.",
     "Su un passaggio del video finale, sotto i livelli: sticker, testi e sottotitoli restano nitidi sopra. "
     "« Fine » vuoto o 0 = fino alla fine.",
     "En un tramo del vídeo final, debajo de las capas: stickers, textos y subtítulos quedan nítidos encima. "
     "«Fin» vacío o 0 = hasta el final."),
    ("Effet", "Effect", "Effetto", "Efecto"),
    ("secousse, zoom et flash : moments forts · filtres : ambiance",
     "shake, zoom and flash: key moments · filters: mood",
     "scossa, zoom e flash: momenti forti · filtri: atmosfera",
     "sacudida, zoom y flash: momentos clave · filtros: ambiente"),
    ("Début (s)", "Start (s)", "Inizio (s)", "Inicio (s)"),
    ("Fin (s)", "End (s)", "Fine (s)", "Fin (s)"),
    ("Intensité", "Intensity", "Intensità", "Intensidad"),
    ("Ajouter l'effet", "Add effect", "Aggiungi l'effetto", "Añadir el efecto"),
    ("secousse", "shake", "scossa", "sacudida"),
    ("zoom punch", "punch zoom", "zoom punch", "zoom punch"),
    ("zoom progressif", "slow zoom", "zoom progressivo", "zoom progresivo"),
    ("flash blanc", "white flash", "flash bianco", "destello blanco"),
    ("flash noir", "black flash", "flash nero", "destello negro"),
    ("noir et blanc", "black and white", "bianco e nero", "blanco y negro"),
    ("vintage", "vintage", "vintage", "vintage"),
    ("couleurs vives", "vivid colors", "colori vivaci", "colores vivos"),
    ("cinéma", "cinematic", "cinema", "cine"),
    ("chaud", "warm", "caldo", "cálido"),
    ("froid", "cool", "freddo", "frío"),
    ("vignette", "vignette", "vignettatura", "viñeta"),
    ("glitch", "glitch", "glitch", "glitch"),
    ("négatif", "negative", "negativo", "negativo"),
    ("Le début ne peut pas être négatif.", "The start cannot be negative.", "L'inizio non può essere negativo.",
     "El inicio no puede ser negativo."),
    ("Écris 0 ou plus dans « Début ».", "Enter 0 or more in “Start”.", "Scrivi 0 o più in « Inizio ».",
     "Escribe 0 o más en «Inicio»."),
    ("L'effet finirait ({e:g} s) avant de commencer ({s:g} s).",
     "The effect would end ({e:g} s) before it starts ({s:g} s).",
     "L'effetto finirebbe ({e:g} s) prima di iniziare ({s:g} s).",
     "El efecto terminaría ({e:g} s) antes de empezar ({s:g} s)."),
    ("Mets dans « Fin » une heure plus grande que « Début », ou 0 pour aller jusqu'à la fin.",
     "Put a time greater than “Start” in “End”, or 0 to go until the end.",
     "Metti in « Fine » un tempo più grande di « Inizio », oppure 0 per arrivare fino alla fine.",
     "Pon en «Fin» un tiempo mayor que «Inicio», o 0 para llegar hasta el final."),
    ("Effet ajouté : {name}, de {s} s à {e} s.", "Effect added: {name}, from {s} s to {e} s.",
     "Effetto aggiunto: {name}, da {s} s a {e} s.", "Efecto añadido: {name}, de {s} s a {e} s."),
    ("Effet ajouté : {name}, de {s} s jusqu'à la fin.", "Effect added: {name}, from {s} s until the end.",
     "Effetto aggiunto: {name}, da {s} s fino alla fine.", "Efecto añadido: {name}, desde {s} s hasta el final."),
    ("⚠ Effet ignoré (hors de la vidéo ou durée nulle) : {name}",
     "⚠ Effect skipped (outside the video or zero duration): {name}",
     "⚠ Effetto ignorato (fuori dal video o durata nulla): {name}",
     "⚠ Efecto ignorado (fuera del vídeo o duración nula): {name}"),
    ("✨ Effets spéciaux : {names}", "✨ Special effects: {names}", "✨ Effetti speciali: {names}",
     "✨ Efectos especiales: {names}"),
    ("zoom fixe", "fixed zoom", "zoom fisso", "zoom fijo"),

    # ---- rythme et effets sonores
    ("Rythme et effets sonores", "Rhythm and sound effects", "Ritmo ed effetti sonori", "Ritmo y efectos de sonido"),
    ("le montage suit la musique", "the edit follows the music", "il montaggio segue la musica",
     "el montaje sigue la música"),
    ("Analyser le rythme de la musique", "Analyze the music's rhythm", "Analizza il ritmo della musica",
     "Analizar el ritmo de la música"),
    ("La musique est celle des réglages Audio (fichier ou générée).",
     "The music is the one in the Audio settings (file or generated).",
     "La musica è quella delle impostazioni Audio (file o generata).",
     "La música es la de los ajustes de Audio (archivo o generada)."),
    ("Effet sur les temps", "Effect on the beats", "Effetto sui battiti", "Efecto en los tiempos"),
    ("Fréquence", "Frequency", "Frequenza", "Frecuencia"),
    ("tous les temps", "every beat", "ogni battito", "cada tiempo"),
    ("tous les 2 temps", "every 2 beats", "ogni 2 battiti", "cada 2 tiempos"),
    ("tous les 4 temps (1 mesure)", "every 4 beats (1 bar)", "ogni 4 battiti (1 battuta)",
     "cada 4 tiempos (1 compás)"),
    ("tous les 8 temps", "every 8 beats", "ogni 8 battiti", "cada 8 tiempos"),
    ("Images fixes calées sur le rythme (chaque coupe tombe sur un temps)",
     "Still images synced to the rhythm (every cut lands on a beat)",
     "Immagini fisse a tempo (ogni taglio cade su un battito)",
     "Imágenes fijas al ritmo (cada corte cae en un tiempo)"),
    ("À chaque coupe : effet", "On every cut: effect", "A ogni taglio: effetto", "En cada corte: efecto"),
    ("zoom alterné = un plan sur deux resserré (jump cut)", "alternating zoom = every other shot tighter (jump cut)",
     "zoom alternato = un'inquadratura su due più stretta (jump cut)",
     "zoom alterno = un plano de cada dos más cerrado (jump cut)"),
    ("À chaque coupe : son", "On every cut: sound", "A ogni taglio: suono", "En cada corte: sonido"),
    ("Intensité de l'effet", "Effect intensity", "Intensità dell'effetto", "Intensidad del efecto"),
    ("Volume du son", "Sound volume", "Volume del suono", "Volumen del sonido"),
    ("Effet sonore à un moment précis", "Sound effect at a given moment", "Effetto sonoro in un momento preciso",
     "Efecto de sonido en un momento preciso"),
    ("Écouter", "Listen", "Ascolta", "Escuchar"),
    ("Importer un son", "Import a sound", "Importa un suono", "Importar un sonido"),
    ("Au moment (s)", "At (s)", "Al momento (s)", "En el momento (s)"),
    ("Volume", "Volume", "Volume", "Volumen"),
    ("Ajouter le son", "Add sound", "Aggiungi il suono", "Añadir el sonido"),
    ("zoom alterné", "alternating zoom", "zoom alternato", "zoom alterno"),
    ("swipe", "swipe", "swipe", "swipe"),
    ("succès", "success", "successo", "éxito"),
    ("clic", "click", "clic", "clic"),
    ("bip censure", "censor beep", "bip censura", "pitido de censura"),
    ("déclic photo", "camera shutter", "scatto foto", "obturador de foto"),
    ("Un effet sonore doit être un fichier audio (MP3, WAV…).", "A sound effect must be an audio file (MP3, WAV…).",
     "Un effetto sonoro deve essere un file audio (MP3, WAV…).",
     "Un efecto de sonido debe ser un archivo de audio (MP3, WAV…)."),
    ("Choisis d'abord un son.", "First choose a sound.", "Prima scegli un suono.", "Primero elige un sonido."),
    ("Écris 0 ou plus dans « Au moment (s) ».", "Enter 0 or more in “At (s)”.", "Scrivi 0 o più in « Al momento (s) ».",
     "Escribe 0 o más en «En el momento (s)»."),
    ("Son ajouté à {s} s.", "Sound added at {s} s.", "Suono aggiunto a {s} s.", "Sonido añadido en {s} s."),
    ("⚠ Aucun rythme net dans cette musique : les effets sur les temps ne seront pas ajoutés.",
     "⚠ No clear rhythm in this music: no effects will be added on the beats.",
     "⚠ Nessun ritmo netto in questa musica: gli effetti sui battiti non verranno aggiunti.",
     "⚠ No hay un ritmo claro en esta música: no se añadirán efectos en los tiempos."),
    ("🥁 ≈ {bpm:.0f} BPM · {n} temps sur {dur:.0f} s · un temps toutes les {p:.2f} s",
     "🥁 ≈ {bpm:.0f} BPM · {n} beats in {dur:.0f} s · one beat every {p:.2f} s",
     "🥁 ≈ {bpm:.0f} BPM · {n} battiti in {dur:.0f} s · un battito ogni {p:.2f} s",
     "🥁 ≈ {bpm:.0f} BPM · {n} tiempos en {dur:.0f} s · un tiempo cada {p:.2f} s"),
    ("🥁 Musique générée « {mood} » : {bpm} BPM exacts", "🥁 Generated music “{mood}”: exactly {bpm} BPM",
     "🥁 Musica generata « {mood} »: {bpm} BPM esatti", "🥁 Música generada «{mood}»: {bpm} BPM exactos"),
    ("Ajoute d'abord une musique (réglages Audio → Musique) ou choisis une musique générée.",
     "First add music (Audio settings → Music) or choose generated music.",
     "Prima aggiungi una musica (impostazioni Audio → Musica) o scegli una musica generata.",
     "Primero añade una música (ajustes de Audio → Música) o elige una música generada."),
    ("⚠ Rythme de la musique introuvable : {err}", "⚠ Could not find the music's rhythm: {err}",
     "⚠ Ritmo della musica non trovato: {err}", "⚠ No se encontró el ritmo de la música: {err}"),
    ("⚠ Images sur le rythme : ajoute une musique (fichier ou générée).",
     "⚠ Images on the rhythm: add music (file or generated).",
     "⚠ Immagini a tempo: aggiungi una musica (file o generata).",
     "⚠ Imágenes al ritmo: añade una música (archivo o generada)."),
    ("🥁 {n} images calées sur le rythme ({bpm:.0f} BPM)", "🥁 {n} images synced to the rhythm ({bpm:.0f} BPM)",
     "🥁 {n} immagini a tempo ({bpm:.0f} BPM)", "🥁 {n} imágenes al ritmo ({bpm:.0f} BPM)"),
    ("⚠ Effets sur le rythme : ajoute une musique (fichier ou générée).",
     "⚠ Effects on the rhythm: add music (file or generated).",
     "⚠ Effetti a tempo: aggiungi una musica (file o generata).",
     "⚠ Efectos al ritmo: añade una música (archivo o generada)."),
    ("🥁 Rythme : {bpm:.0f} BPM, {n} effets « {fx} » sur les temps",
     "🥁 Rhythm: {bpm:.0f} BPM, {n} “{fx}” effects on the beats",
     "🥁 Ritmo: {bpm:.0f} BPM, {n} effetti « {fx} » sui battiti",
     "🥁 Ritmo: {bpm:.0f} BPM, {n} efectos «{fx}» en los tiempos"),
    ("✂ {n} coupes : {fx} · {snd}", "✂ {n} cuts: {fx} · {snd}", "✂ {n} tagli: {fx} · {snd}",
     "✂ {n} cortes: {fx} · {snd}"),
    ("🔊 Effets sonores : {n}", "🔊 Sound effects: {n}", "🔊 Effetti sonori: {n}", "🔊 Efectos de sonido: {n}"),

    # ---- studio audio
    ("Studio audio", "Audio studio", "Studio audio", "Estudio de audio"),
    ("enchaînement", "chain", "concatenazione", "encadenado"),
    ("superposition", "layering", "sovrapposizione", "superposición"),
    ("effets micro", "mic effects", "effetti microfono", "efectos de micro"),
    ("Enchaînement", "Chaining", "Concatenazione", "Encadenado"),
    ("Superposition", "Layering", "Sovrapposizione", "Superposición"),
    ("Effets micro", "Mic effects", "Effetti microfono", "Efectos de micro"),
    ("Enchaîner", "Chain", "Concatena", "Encadenar"),
    ("Superposer", "Layer", "Sovrapponi", "Superponer"),
    ("Effets micro et mixage", "Mic effects and mixing", "Effetti microfono e mixaggio", "Efectos de micro y mezcla"),
    ("Morceaux", "Tracks", "Brani", "Pistas"),
    ("Durée du fondu enchaîné (s)", "Crossfade length (s)", "Durata della dissolvenza incrociata (s)",
     "Duración del fundido cruzado (s)"),
    ("Courbe du fondu", "Fade curve", "Curva della dissolvenza", "Curva del fundido"),
    ("équilibré", "balanced", "bilanciata", "equilibrada"),
    ("linéaire", "linear", "lineare", "lineal"),
    ("rapide", "fast", "rapida", "rápida"),
    ("Finition", "Finishing", "Rifinitura", "Acabado"),
    ("Fondu d'entrée (s)", "Fade in (s)", "Dissolvenza in entrata (s)", "Fundido de entrada (s)"),
    ("Fondu de sortie (s)", "Fade out (s)", "Dissolvenza in uscita (s)", "Fundido de salida (s)"),
    ("Volume normalisé (-14 LUFS)", "Normalized volume (-14 LUFS)", "Volume normalizzato (-14 LUFS)",
     "Volumen normalizado (-14 LUFS)"),
    ("Enchaîner les morceaux", "Chain the tracks", "Concatena i brani", "Encadenar las pistas"),
    ("Forme d'onde", "Waveform", "Forma d'onda", "Forma de onda"),
    ("Utiliser comme musique du projet", "Use as project music", "Usa come musica del progetto",
     "Usar como música del proyecto"),
    ("Pistes", "Tracks", "Tracce", "Pistas"),
    ("Rôle", "Role", "Ruolo", "Función"),
    ("musique", "music", "musica", "música"),
    ("voix", "voice", "voce", "voz"),
    ("ambiance", "ambience", "ambiente", "ambiente"),
    ("Mélange", "Mix", "Mix", "Mezcla"),
    ("Durée du résultat", "Result length", "Durata del risultato", "Duración del resultado"),
    ("la voix", "the voice", "la voce", "la voz"),
    ("« la voix » : le mélange s'arrête quand la voix finit", "“the voice”: the mix stops when the voice ends",
     "« la voce »: il mix si ferma quando finisce la voce", "«la voz»: la mezcla se detiene cuando termina la voz"),
    ("Ducking : la musique baisse quand la voix parle", "Ducking: the music dips when the voice speaks",
     "Ducking: la musica si abbassa quando parla la voce", "Ducking: la música baja cuando habla la voz"),
    ("Superposer les pistes", "Layer the tracks", "Sovrapponi le tracce", "Superponer las pistas"),
    ("Ta voix", "Your voice", "La tua voce", "Tu voz"),
    ("enregistre-la ici ou importe un fichier", "record it here or import a file", "registrala qui o importa un file",
     "grábala aquí o importa un archivo"),
    ("Micro ou fichier", "Microphone or file", "Microfono o file", "Micrófono o archivo"),
    ("Effet de voix", "Voice effect", "Effetto voce", "Efecto de voz"),
    ("Console de mixage", "Mixing console", "Mixer", "Mesa de mezclas"),
    ("Graves (dB)", "Bass (dB)", "Bassi (dB)", "Graves (dB)"),
    ("Médiums (dB)", "Mids (dB)", "Medi (dB)", "Medios (dB)"),
    ("Aigus (dB)", "Treble (dB)", "Acuti (dB)", "Agudos (dB)"),
    ("Compresseur", "Compressor", "Compressore", "Compresor"),
    ("égalise le volume : les passages faibles remontent", "evens out the volume: quiet parts come up",
     "uniforma il volume: i passaggi deboli salgono", "iguala el volumen: los pasajes suaves suben"),
    ("Gain (dB)", "Gain (dB)", "Guadagno (dB)", "Ganancia (dB)"),
    ("sans changer la hauteur de la voix", "without changing the pitch", "senza cambiare l'altezza della voce",
     "sin cambiar el tono de la voz"),
    ("Remettre la console à zéro", "Reset the console", "Azzera il mixer", "Reiniciar la mesa"),
    ("Appliquer les effets", "Apply effects", "Applica gli effetti", "Aplicar los efectos"),
    ("Utiliser comme voix off du projet", "Use as project voice-over", "Usa come voce fuori campo del progetto",
     "Usar como voz en off del proyecto"),
    ("Chaque outil a son dossier : retrouve, écoute et réutilise tes fichiers.",
     "Each tool has its own folder: find, play and reuse your files.",
     "Ogni strumento ha la sua cartella: ritrova, ascolta e riusa i tuoi file.",
     "Cada herramienta tiene su carpeta: encuentra, escucha y reutiliza tus archivos."),
    ("Fichiers", "Files", "File", "Archivos"),
    ("Actualiser", "Refresh", "Aggiorna", "Actualizar"),
    ("Ouvrir", "Open", "Apri", "Abrir"),
    ("Sorties rangées dans", "Outputs saved in", "File salvati in", "Salidas guardadas en"),
    ("Fichier créé", "File created", "File creato", "Archivo creado"),
    ("{n} fichier(s) dans « {kind} »", "{n} file(s) in “{kind}”", "{n} file in « {kind} »",
     "{n} archivo(s) en «{kind}»"),
    ("Aucune sortie « {kind} » pour l'instant.", "No “{kind}” output yet.", "Ancora nessun file « {kind} ».",
     "Todavía no hay salidas «{kind}»."),
    ("Crée ou choisis d'abord un fichier audio.", "First create or choose an audio file.",
     "Prima crea o scegli un file audio.", "Primero crea o elige un archivo de audio."),
    ("✅ Utilisé comme musique du projet (onglet Montage → Audio).",
     "✅ Used as project music (Editor tab → Audio).",
     "✅ Usato come musica del progetto (scheda Montaggio → Audio).",
     "✅ Usado como música del proyecto (pestaña Edición → Audio)."),
    ("✅ Utilisé comme voix off du projet (onglet Montage → Audio).",
     "✅ Used as project voice-over (Editor tab → Audio).",
     "✅ Usato come voce fuori campo del progetto (scheda Montaggio → Audio).",
     "✅ Usado como voz en off del proyecto (pestaña Edición → Audio)."),
    ("voix studio", "studio voice", "voce da studio", "voz de estudio"),
    ("radio", "radio", "radio", "radio"),
    ("mégaphone", "megaphone", "megafono", "megáfono"),
    ("robot", "robot", "robot", "robot"),
    ("écho", "echo", "eco", "eco"),
    ("grande salle", "large hall", "grande sala", "sala grande"),
    ("voix grave", "deep voice", "voce grave", "voz grave"),
    ("voix aiguë", "high voice", "voce acuta", "voz aguda"),
    ("monstre", "monster", "mostro", "monstruo"),
    ("chorale", "choir", "coro", "coro"),
    ("alien", "alien", "alieno", "alienígena"),
    ("Morceau trop court après la coupe : {name}", "Track too short after trimming: {name}",
     "Brano troppo corto dopo il taglio: {name}", "Pista demasiado corta tras el recorte: {name}"),
    ("⚠ Rythme introuvable ({err}) : fondu normal", "⚠ Rhythm not found ({err}): normal fade",
     "⚠ Ritmo non trovato ({err}): dissolvenza normale", "⚠ Ritmo no encontrado ({err}): fundido normal"),
    ("🥁 Transition {k} → {k2} : sur le temps ({bpm:.0f} BPM), fondu de {d:.2f} s",
     "🥁 Transition {k} → {k2}: on the beat ({bpm:.0f} BPM), {d:.2f} s fade",
     "🥁 Transizione {k} → {k2}: a tempo ({bpm:.0f} BPM), dissolvenza di {d:.2f} s",
     "🥁 Transición {k} → {k2}: al ritmo ({bpm:.0f} BPM), fundido de {d:.2f} s"),
    ("⚠ Transition {k} → {k2} : pas de rythme net, fondu normal",
     "⚠ Transition {k} → {k2}: no clear rhythm, normal fade",
     "⚠ Transizione {k} → {k2}: ritmo poco chiaro, dissolvenza normale",
     "⚠ Transición {k} → {k2}: sin ritmo claro, fundido normal"),
    ("Ajoute au moins 2 fichiers audio à enchaîner.", "Add at least 2 audio files to chain.",
     "Aggiungi almeno 2 file audio da concatenare.", "Añade al menos 2 archivos de audio para encadenar."),
    ("🔗 {n} morceaux enchaînés : {dur:.1f} s", "🔗 {n} tracks chained: {dur:.1f} s",
     "🔗 {n} brani concatenati: {dur:.1f} s", "🔗 {n} pistas encadenadas: {dur:.1f} s"),
    ("Ajoute au moins 2 fichiers audio à superposer.", "Add at least 2 audio files to layer.",
     "Aggiungi almeno 2 file audio da sovrapporre.", "Añade al menos 2 archivos de audio para superponer."),
    ("🎚 Ducking : la musique baisse quand la voix parle", "🎚 Ducking: the music dips when the voice speaks",
     "🎚 Ducking: la musica si abbassa quando parla la voce", "🎚 Ducking: la música baja cuando habla la voz"),
    ("🎛 {n} pistes superposées : {dur:.1f} s", "🎛 {n} tracks layered: {dur:.1f} s",
     "🎛 {n} tracce sovrapposte: {dur:.1f} s", "🎛 {n} pistas superpuestas: {dur:.1f} s"),
    ("Enregistre ta voix ou importe un fichier audio.", "Record your voice or import an audio file.",
     "Registra la tua voce o importa un file audio.", "Graba tu voz o importa un archivo de audio."),
    ("🎙 Effet « {preset} » appliqué : {dur:.1f} s", "🎙 “{preset}” effect applied: {dur:.1f} s",
     "🎙 Effetto « {preset} » applicato: {dur:.1f} s", "🎙 Efecto «{preset}» aplicado: {dur:.1f} s"),

    # ---- menu principal
    ("Menu principal", "Main menu", "Menu principale", "Menú principal"),

    # ---- studio audio : pistes illimitées, transitions de DJ, isolateur tactile
    ("transition", "transition", "transizione", "transición"),
    ("rôle", "role", "ruolo", "función"),
    ("commence à", "starts at", "inizia a", "empieza en"),
    ("boucle", "loop", "loop", "bucle"),
    ("coupe sèche", "hard cut", "taglio netto", "corte seco"),
    ("isolateur (bass swap)", "isolator (bass swap)", "isolatore (bass swap)", "aislador (bass swap)"),
    ("back spin", "back spin", "back spin", "back spin"),
    ("freinage", "vinyl brake", "frenata vinile", "frenado de vinilo"),
    ("graves", "bass", "bassi", "graves"),
    ("médiums", "mids", "medi", "medios"),
    ("aigus", "treble", "acuti", "agudos"),
    ("Graves", "Bass", "Bassi", "Graves"),
    ("Médiums", "Mids", "Medi", "Medios"),
    ("Aigus", "Treble", "Acuti", "Agudos"),
    ("coupés", "cut", "tagliati", "cortados"),
    ("Isolateur", "Isolator", "Isolatore", "Aislador"),
    ("Isolateur 3 bandes", "3-band isolator", "Isolatore a 3 bande", "Aislador de 3 bandas"),
    ("tout le résultat", "the whole result", "tutto il risultato", "todo el resultado"),
    ("Glisse avec le doigt ou la souris · double-tap = 0 dB · KILL coupe la bande",
     "Slide with your finger or mouse · double-tap = 0 dB · KILL cuts the band",
     "Scorri con il dito o il mouse · doppio tocco = 0 dB · KILL taglia la banda",
     "Desliza con el dedo o el ratón · doble toque = 0 dB · KILL corta la banda"),
    ("Tout à 0", "All to 0", "Tutto a 0", "Todo a 0"),
    ("🎚 Transitions : {list}", "🎚 Transitions: {list}", "🎚 Transizioni: {list}", "🎚 Transiciones: {list}"),
    ("⚠ {n} morceaux : seuls les {max} premiers sont gardés.", "⚠ {n} tracks: only the first {max} are kept.",
     "⚠ {n} brani: vengono tenuti solo i primi {max}.", "⚠ {n} pistas: solo se conservan las {max} primeras."),
    ("🥁 Transition {k} → {k2} : {fx} sur le temps ({bpm:.0f} BPM)",
     "🥁 Transition {k} → {k2}: {fx} on the beat ({bpm:.0f} BPM)",
     "🥁 Transizione {k} → {k2}: {fx} a tempo ({bpm:.0f} BPM)",
     "🥁 Transición {k} → {k2}: {fx} al ritmo ({bpm:.0f} BPM)"),
    ("Ignoré (ni audio ni vidéo) : {name}", "Skipped (neither audio nor video): {name}",
     "Ignorato (né audio né video): {name}", "Ignorado (ni audio ni vídeo): {name}"),
    ("{n} piste(s) ajoutée(s) : {total} au total.", "{n} track(s) added: {total} in total.",
     "{n} traccia/e aggiunta/e: {total} in totale.", "{n} pista(s) añadida(s): {total} en total."),
    ("Aucun fichier audio dans la médiathèque de l'onglet Montage.", "No audio file in the Editor tab's media library.",
     "Nessun file audio nella libreria della scheda Montaggio.",
     "No hay ningún archivo de audio en la biblioteca de la pestaña Edición."),
    ("Transition « {t} » appliquée à toutes les pistes.", "“{t}” transition applied to every track.",
     "Transizione « {t} » applicata a tutte le tracce.", "Transición «{t}» aplicada a todas las pistas."),
    ("autant que tu veux, joués dans l'ordre", "as many as you like, played in order",
     "quanti vuoi, suonati in ordine", "tantas como quieras, en orden"),
    ("autant que tu veux, jouées en même temps", "as many as you like, played at the same time",
     "quante vuoi, suonate insieme", "tantas como quieras, sonando a la vez"),
    ("Ajouter des morceaux", "Add tracks", "Aggiungi brani", "Añadir pistas"),
    ("Ajouter des pistes", "Add tracks", "Aggiungi tracce", "Añadir pistas"),
    ("Sons de la médiathèque", "Sounds from the media library", "Suoni della libreria", "Sonidos de la biblioteca"),
    ("Rôle des pistes ajoutées", "Role of added tracks", "Ruolo delle tracce aggiunte", "Función de las pistas añadidas"),
    ("Choisis plusieurs fichiers d'un coup (Ctrl ou Maj). Début et fin se remplissent tout seuls avec le morceau "
     "entier : modifie-les pour couper. Volume et transition vers le morceau suivant se règlent aussi. Clique sur une "
     "ligne pour l'écouter.",
     "Pick several files at once (Ctrl or Shift). Start and end are filled in automatically with the whole track: "
     "edit them to trim. Volume and transition to the next track can be set too. Click a row to listen to it.",
     "Scegli più file insieme (Ctrl o Maiusc). Inizio e fine si compilano da soli con il brano intero: modificali "
     "per tagliare. Si regolano anche il volume e la transizione verso il brano successivo. Clicca su una riga per "
     "ascoltarla.",
     "Elige varios archivos a la vez (Ctrl o Mayús). Inicio y fin se rellenan solos con la pista entera: cámbialos "
     "para recortar. También se ajustan el volumen y la transición a la pista siguiente. Haz clic en una fila para "
     "escucharla."),

    # ---- platine DJ
    ("Platine DJ", "DJ deck", "Console DJ", "Mesa de DJ"),
    ("platine dj", "DJ deck", "console DJ", "mesa de DJ"),
    ("corne de stade", "stadium horn", "tromba da stadio", "bocina de estadio"),
    ("sirène", "siren", "sirena", "sirena"),
    ("scratch", "scratch", "scratch", "scratch"),
    ("laser", "laser", "laser", "láser"),
    ("grosse caisse", "kick drum", "cassa", "bombo"),
    ("clap", "clap", "clap", "palmada"),
    ("roulement", "snare roll", "rullata", "redoble"),
    ("impact", "impact", "impatto", "impacto"),
    ("filtre grave", "low filter", "filtro bassi", "filtro de graves"),
    ("filtre aigu", "high filter", "filtro acuti", "filtro de agudos"),
    ("flanger", "flanger", "flanger", "flanger"),
    ("roll", "roll", "roll", "roll"),
    ("hachoir", "chopper", "trancia", "cortador"),
    ("moment", "time", "momento", "momento"),
    ("instrument", "instrument", "strumento", "instrumento"),
    ("Instruments", "Instruments", "Strumenti", "Instrumentos"),
    ("Effets de platine", "Deck effects", "Effetti della console", "Efectos de la mesa"),
    ("touche pendant l’écoute (ou touches 1 à 9)", "tap while it plays (or keys 1 to 9)",
     "tocca durante l'ascolto (o tasti da 1 a 9)", "toca mientras suena (o teclas 1 a 9)"),
    ("maintiens appuyé (ou touches Q W E R T Y)", "hold down (or keys Q W E R T Y)",
     "tieni premuto (o tasti Q W E R T Y)", "mantén pulsado (o teclas Q W E R T Y)"),
    ("Chaque coup s’inscrit dans les tableaux au moment de la lecture. Espace = lecture/pause.",
     "Every hit is written into the tables at the playback time. Space = play/pause.",
     "Ogni colpo si scrive nelle tabelle al momento della riproduzione. Spazio = play/pausa.",
     "Cada golpe se anota en las tablas en el momento de la reproducción. Espacio = reproducir/pausa."),
    ("Choisis une musique ci-dessus : elle se jouera ici.", "Pick a song above: it will play here.",
     "Scegli una musica qui sopra: suonerà qui.", "Elige una canción arriba: sonará aquí."),
    ("Choisis un fichier audio (ou une vidéo avec du son).", "Pick an audio file (or a video with sound).",
     "Scegli un file audio (o un video con audio).", "Elige un archivo de audio (o un vídeo con sonido)."),
    ("Ta musique", "Your song", "La tua musica", "Tu canción"),
    ("celle sur laquelle tu joues", "the one you play over", "quella su cui suoni", "sobre la que tocas"),
    ("Choisir une musique", "Choose a song", "Scegli una musica", "Elegir una canción"),
    ("Résultat d'Enchaîner", "Chain result", "Risultato di Concatena", "Resultado de Encadenar"),
    ("Résultat de Superposer", "Layer result", "Risultato di Sovrapponi", "Resultado de Superponer"),
    ("Joue en direct", "Play live", "Suona dal vivo", "Toca en directo"),
    ("comme un DJ", "like a DJ", "come un DJ", "como un DJ"),
    ("Tes coups", "Your hits", "I tuoi colpi", "Tus golpes"),
    ("modifiables : moment, volume, durée, intensité", "editable: time, volume, length, intensity",
     "modificabili: momento, volume, durata, intensità", "editables: momento, volumen, duración, intensidad"),
    ("Instruments : le moment est la seconde de la musique où tombe le coup. Effets : début, fin et intensité (0 à 1). "
     "Tu peux tout corriger à la main.",
     "Instruments: the time is the second of the song where the hit lands. Effects: start, end and intensity (0 to 1). "
     "You can fix everything by hand.",
     "Strumenti: il momento è il secondo della musica in cui cade il colpo. Effetti: inizio, fine e intensità (da 0 a "
     "1). Puoi correggere tutto a mano.",
     "Instrumentos: el momento es el segundo de la canción en el que cae el golpe. Efectos: inicio, fin e intensidad "
     "(0 a 1). Puedes corregirlo todo a mano."),
    ("Mixage", "Mixing", "Mixaggio", "Mezcla"),
    ("Caler sur le temps", "Snap to the beat", "Aggancia al battito", "Ajustar al tiempo"),
    ("chaque coup et chaque effet tombent pile sur le temps le plus proche",
     "every hit and every effect lands right on the nearest beat",
     "ogni colpo e ogni effetto cadono esattamente sul battito più vicino",
     "cada golpe y cada efecto caen justo en el tiempo más cercano"),
    ("Volume des instruments", "Instrument volume", "Volume degli strumenti", "Volumen de los instrumentos"),
    ("Mixer la platine", "Mix the deck", "Mixa la console", "Mezclar la mesa"),
    ("Choisis d'abord une musique pour la platine.", "Pick a song for the deck first.",
     "Scegli prima una musica per la console.", "Elige primero una canción para la mesa."),
    ("Musique trop courte pour la platine (1 s au moins).", "Song too short for the deck (1 s minimum).",
     "Musica troppo corta per la console (almeno 1 s).", "Canción demasiado corta para la mesa (1 s como mínimo)."),
    ("Touche au moins un pad (instrument ou effet) pendant l'écoute.",
     "Hit at least one pad (instrument or effect) while it plays.",
     "Tocca almeno un pad (strumento o effetto) durante l'ascolto.",
     "Toca al menos un pad (instrumento o efecto) mientras suena."),
    ("🥁 Rythme : {bpm:.0f} BPM", "🥁 Tempo: {bpm:.0f} BPM", "🥁 Ritmo: {bpm:.0f} BPM", "🥁 Ritmo: {bpm:.0f} BPM"),
    ("⚠ Rythme introuvable ({err}) : moments gardés tels quels", "⚠ No beat found ({err}): times kept as played",
     "⚠ Ritmo non trovato ({err}): momenti lasciati come suonati",
     "⚠ Ritmo no encontrado ({err}): momentos tal como se tocaron"),
    ("🎯 Coups et effets calés sur le temps", "🎯 Hits and effects snapped to the beat",
     "🎯 Colpi ed effetti agganciati al battito", "🎯 Golpes y efectos ajustados al tiempo"),
    # ---- platine DJ : textures et bus d'effets
    ("espace", "space", "spazio", "espacio"),
    ("shimmer", "shimmer", "shimmer", "shimmer"),
    ("dub", "dub", "dub", "dub"),
    ("crush", "crush", "crush", "crush"),
    ("gel", "freeze", "congela", "congelar"),
    ("vinyle", "vinyl", "vinile", "vinilo"),
    ("vent", "wind", "vento", "viento"),
    ("pluie", "rain", "pioggia", "lluvia"),
    ("bruit montant", "noise riser", "rumore in salita", "ruido ascendente"),
    ("Textures sonores", "Sound textures", "Texture sonore", "Texturas sonoras"),
    ("maintiens appuyé (ou touches A à L)", "hold down (or keys A to L)", "tieni premuto (o tasti da A a L)",
     "mantén pulsado (o teclas A a L)"),
    ("Volume des textures", "Texture volume", "Volume delle texture", "Volumen de las texturas"),
    ("vinyle, vent, pluie, bruit montant", "vinyl, wind, rain, noise riser", "vinile, vento, pioggia, rumore in salita",
     "vinilo, viento, lluvia, ruido ascendente"),
    ("Bus d'effets", "Effects bus", "Bus degli effetti", "Bus de efectos"),
    ("Send/Return ou Master", "Send/Return or Master", "Send/Return o Master", "Send/Return o Master"),
    ("Routage des effets", "Effects routing", "Instradamento degli effetti", "Enrutamiento de efectos"),
    ("auto", "auto", "auto", "auto"),
    ("Send/Return : le son d'origine reste intact, l'effet s'ajoute et sa queue continue de résonner (idéal : écho, "
     "espace, shimmer, dub). Master : l'effet traite tout le mix et s'arrête au relâchement (idéal : filtres, "
     "hachoir, crush). Auto : chaque effet sur son bus.",
     "Send/Return: the original sound stays intact, the effect is added and its tail keeps ringing (best for: echo, "
     "space, shimmer, dub). Master: the effect processes the whole mix and stops on release (best for: filters, "
     "chopper, crush). Auto: each effect on its own bus.",
     "Send/Return: il suono originale resta intatto, l'effetto si aggiunge e la sua coda continua a risuonare "
     "(ideale: eco, spazio, shimmer, dub). Master: l'effetto tratta tutto il mix e si ferma al rilascio (ideale: "
     "filtri, trancia, crush). Auto: ogni effetto sul suo bus.",
     "Send/Return: el sonido original queda intacto, el efecto se suma y su cola sigue sonando (ideal: eco, espacio, "
     "shimmer, dub). Master: el efecto procesa toda la mezcla y se detiene al soltar (ideal: filtros, cortador, "
     "crush). Auto: cada efecto en su bus."),
    ("quantité envoyée dans l'effet", "amount sent into the effect", "quantità inviata all'effetto",
     "cantidad enviada al efecto"),
    ("niveau de l'effet rendu au mix", "level of the effect returned to the mix", "livello dell'effetto reso al mix",
     "nivel del efecto devuelto a la mezcla"),
    ("0 = son d'origine, 1 = tout traité", "0 = original sound, 1 = fully processed", "0 = suono originale, 1 = tutto trattato",
     "0 = sonido original, 1 = todo procesado"),
    ("Fondu des effets (s)", "Effect fade (s)", "Dissolvenza degli effetti (s)", "Fundido de los efectos (s)"),
    ("intégration fluide : chaque effet entre et sort en douceur", "smooth blending: each effect fades in and out",
     "integrazione fluida: ogni effetto entra ed esce dolcemente", "integración fluida: cada efecto entra y sale suavemente"),
    ("🔀 Bus : {list} · fondu {fade:.2f} s", "🔀 Bus: {list} · fade {fade:.2f} s", "🔀 Bus: {list} · dissolvenza {fade:.2f} s",
     "🔀 Bus: {list} · fundido {fade:.2f} s"),

    # ---- découper
    ("Découper", "Cut", "Taglia", "Cortar"),
    ("découpe", "cuts", "tagli", "cortes"),
    ("Découpe", "Cutting", "Taglio", "Corte"),
    ("garder la sélection", "keep the selection", "tieni la selezione", "conservar la selección"),
    ("couper aux repères", "split at markers", "taglia ai segnaposto", "cortar en las marcas"),
    ("enlever la sélection", "remove the selection", "togli la selezione", "quitar la selección"),
    ("celle que tu veux couper", "the one you want to cut", "quella che vuoi tagliare", "la que quieres cortar"),
    ("Dernier fichier du Studio", "Latest Studio file", "Ultimo file dello Studio", "Último archivo del Estudio"),
    ("Choisis le passage", "Choose the part", "Scegli il passaggio", "Elige el fragmento"),
    ("au doigt, à la souris ou au clavier", "with your finger, mouse or keyboard", "con il dito, il mouse o la tastiera",
     "con el dedo, el ratón o el teclado"),
    ("Que faire ?", "What to do?", "Cosa fare?", "¿Qué hacer?"),
    ("couper aux repères = un fichier par morceau · enlever = le passage choisi disparaît, le reste est recollé",
     "split at markers = one file per piece · remove = the chosen part disappears, the rest is joined back",
     "taglia ai segnaposto = un file per pezzo · togli = il passaggio scelto sparisce, il resto viene riunito",
     "cortar en las marcas = un archivo por trozo · quitar = el fragmento elegido desaparece, el resto se vuelve a unir"),
    ("Couper", "Cut", "Taglia", "Cortar"),
    ("Morceaux créés", "Pieces created", "Pezzi creati", "Trozos creados"),
    ("Envoyer dans Enchaîner", "Send to Chain", "Invia a Concatena", "Enviar a Encadenar"),
    ("Choisis une musique ci-dessus : sa forme d’onde s’affichera ici.", "Pick a song above: its waveform will show here.",
     "Scegli una musica qui sopra: la sua forma d'onda apparirà qui.",
     "Elige una canción arriba: su forma de onda aparecerá aquí."),
    ("Écouter la sélection", "Play the selection", "Ascolta la selezione", "Escuchar la selección"),
    ("Début ici", "Start here", "Inizio qui", "Inicio aquí"),
    ("Fin ici", "End here", "Fine qui", "Fin aquí"),
    ("Repère ici", "Marker here", "Segnaposto qui", "Marca aquí"),
    ("Retirer le repère", "Remove marker", "Togli il segnaposto", "Quitar la marca"),
    ("Tout sélectionner", "Select all", "Seleziona tutto", "Seleccionar todo"),
    ("Aimant sur le temps", "Snap to the beat", "Calamita sul battito", "Imán en el tiempo"),
    ("Boucle", "Loop", "Loop", "Bucle"),
    ("Glisse sur la forme d’onde pour choisir un passage, touche-la pour y placer la lecture. Clavier : I = début, "
     "O = fin, M = repère, Suppr = retirer, flèches = ajuster (Maj = 1 s), Espace = lecture.",
     "Drag across the waveform to choose a part, tap it to move playback there. Keyboard: I = start, O = end, "
     "M = marker, Delete = remove, arrows = adjust (Shift = 1 s), Space = play.",
     "Trascina sulla forma d'onda per scegliere un passaggio, toccala per spostare lì la riproduzione. Tastiera: "
     "I = inizio, O = fine, M = segnaposto, Canc = togli, frecce = regola (Maiusc = 1 s), Spazio = play.",
     "Arrastra sobre la forma de onda para elegir un fragmento, tócala para llevar ahí la reproducción. Teclado: "
     "I = inicio, O = fin, M = marca, Supr = quitar, flechas = ajustar (Mayús = 1 s), Espacio = reproducir."),
    ("Aucune musique chargée.", "No song loaded.", "Nessuna musica caricata.", "Ninguna canción cargada."),
    ("Sélection : {a} → {b} ({d:.1f} s)", "Selection: {a} → {b} ({d:.1f} s)", "Selezione: {a} → {b} ({d:.1f} s)",
     "Selección: {a} → {b} ({d:.1f} s)"),
    ("{n} repère(s) → {p} morceaux", "{n} marker(s) → {p} pieces", "{n} segnaposto → {p} pezzi",
     "{n} marca(s) → {p} trozos"),
    ("Aucun fichier créé dans le Studio audio pour l'instant.", "No file created in the Audio studio yet.",
     "Nessun file creato nello Studio audio per ora.", "Todavía no hay archivos creados en el Estudio de audio."),
    ("{n} fichier(s) créé(s)", "{n} file(s) created", "{n} file creati", "{n} archivo(s) creado(s)"),
    ("Coupe d'abord la musique.", "Cut the song first.", "Prima taglia la musica.", "Corta primero la canción."),
    ("Choisis d'abord une musique à découper.", "Pick a song to cut first.", "Scegli prima una musica da tagliare.",
     "Elige primero una canción para cortar."),
    ("Sélection trop courte : choisis un début et une fin plus écartés.",
     "Selection too short: pick a start and an end further apart.",
     "Selezione troppo corta: scegli un inizio e una fine più distanti.",
     "Selección demasiado corta: elige un inicio y un fin más separados."),
    ("La sélection couvre tout le morceau : il ne resterait rien.",
     "The selection covers the whole track: nothing would be left.",
     "La selezione copre tutto il brano: non resterebbe niente.",
     "La selección cubre toda la pista: no quedaría nada."),
    ("✂️ Passage enlevé ({a} → {b}) : il reste {dur:.1f} s", "✂️ Part removed ({a} → {b}): {dur:.1f} s left",
     "✂️ Passaggio tolto ({a} → {b}): restano {dur:.1f} s", "✂️ Fragmento quitado ({a} → {b}): quedan {dur:.1f} s"),
    ("⚠ Aucun repère : la sélection est gardée en un seul morceau.", "⚠ No marker: the selection is kept as one piece.",
     "⚠ Nessun segnaposto: la selezione resta un unico pezzo.",
     "⚠ Ninguna marca: la selección se conserva en un solo trozo."),
    ("✂️ Sélection gardée ({a} → {b}) : {dur:.1f} s", "✂️ Selection kept ({a} → {b}): {dur:.1f} s",
     "✂️ Selezione tenuta ({a} → {b}): {dur:.1f} s", "✂️ Selección conservada ({a} → {b}): {dur:.1f} s"),
    ("✂️ {n} morceaux coupés aux repères", "✂️ {n} pieces split at the markers", "✂️ {n} pezzi tagliati ai segnaposto",
     "✂️ {n} trozos cortados en las marcas"),
    ("🎧 Platine DJ : {n} instrument(s), {m} effet(s), {dur:.1f} s", "🎧 DJ deck: {n} instrument(s), {m} effect(s), {dur:.1f} s",
     "🎧 Console DJ: {n} strumento/i, {m} effetto/i, {dur:.1f} s",
     "🎧 Mesa de DJ: {n} instrumento(s), {m} efecto(s), {dur:.1f} s"),
    ("Chaque ligne se modifie : rôle, volume, moment où la piste commence, boucle. Clique sur une ligne pour l'écouter.",
     "Every row is editable: role, volume, when the track starts, loop. Click a row to listen to it.",
     "Ogni riga si modifica: ruolo, volume, momento in cui la traccia inizia, loop. Clicca su una riga per ascoltarla.",
     "Cada fila se puede editar: función, volumen, momento en que empieza la pista, bucle. Haz clic en una fila para "
     "escucharla."),
    ("Écoute de la piste choisie", "Listen to the chosen track", "Ascolto della traccia scelta",
     "Escucha de la pista elegida"),
    ("Transitions", "Transitions", "Transizioni", "Transiciones"),
    ("touche un pad", "tap a pad", "tocca un pad", "toca un pad"),
    ("transition donnée aux nouveaux morceaux · écho, back spin et freinage = effets de relâchement du morceau qui se "
     "termine",
     "transition given to new tracks · echo, back spin and brake = release effects on the track that ends",
     "transizione data ai nuovi brani · eco, back spin e frenata = effetti di rilascio del brano che finisce",
     "transición para las pistas nuevas · eco, back spin y frenado = efectos de salida de la pista que termina"),
    ("Appliquer ce pad à toutes les pistes", "Apply this pad to every track", "Applica questo pad a tutte le tracce",
     "Aplicar este pad a todas las pistas"),
    ("fondu et isolateur ; 0 = coupe sèche", "fade and isolator; 0 = hard cut", "dissolvenza e isolatore; 0 = taglio netto",
     "fundido y aislador; 0 = corte seco"),
    ("Transitions sur le rythme", "Beat-matched transitions", "Transizioni a tempo", "Transiciones al ritmo"),
    ("fondus en mesures entières, échos et spins pile sur un temps, et le morceau suivant démarre sur son temps",
     "fades in whole bars, echoes and spins right on a beat, and the next track starts on its own beat",
     "dissolvenze in battute intere, eco e spin esattamente su un battito, e il brano successivo parte sul suo battito",
     "fundidos en compases enteros, ecos y spins justo en un tiempo, y la pista siguiente arranca en su tiempo"),

    # ---- mode viral
    ("Mode viral (en un clic)", "Viral mode (one click)", "Modalità virale (in un clic)", "Modo viral (en un clic)"),
    ("Règle tout le projet façon Short viral. Ensuite, chaque réglage reste modifiable à la main.",
     "Sets up the whole project like a viral Short. Every setting stays editable by hand afterwards.",
     "Imposta tutto il progetto in stile Short virale. Poi ogni impostazione resta modificabile a mano.",
     "Ajusta todo el proyecto al estilo Short viral. Después, cada ajuste sigue siendo editable a mano."),
    ("Accroche (2 premières secondes)", "Hook (first 2 seconds)", "Gancio (primi 2 secondi)",
     "Gancho (primeros 2 segundos)"),
    ("Attends la fin… 😱", "Wait for the end… 😱", "Aspetta la fine… 😱", "Espera al final… 😱"),
    ("Inclure", "Include", "Includi", "Incluir"),
    ("Appliquer le mode viral", "Apply viral mode", "Applica la modalità virale", "Aplicar el modo viral"),
    ("format vertical 9:16", "vertical 9:16 format", "formato verticale 9:16", "formato vertical 9:16"),
    ("sous-titres karaoké", "karaoke subtitles", "sottotitoli karaoke", "subtítulos karaoke"),
    ("couper les silences", "cut silences", "taglia i silenzi", "cortar los silencios"),
    ("zoom alterné + whoosh", "alternating zoom + whoosh", "zoom alternato + whoosh", "zoom alterno + whoosh"),
    ("musique énergique au rythme", "energetic music on the beat", "musica energica a tempo",
     "música enérgica al ritmo"),
    ("sticker S'abonner à la fin", "Subscribe sticker at the end", "sticker Iscriviti alla fine",
     "sticker Suscribirse al final"),
    ("format 9:16", "9:16 format", "formato 9:16", "formato 9:16"),
    ("accroche animée", "animated hook", "gancio animato", "gancho animado"),
    ("sous-titres : installe Whisper (pip install faster-whisper) ou écris le texte dans « Sous-titres → Texte »",
     "subtitles: install Whisper (pip install faster-whisper) or write the text in “Subtitles → Text”",
     "sottotitoli: installa Whisper (pip install faster-whisper) o scrivi il testo in « Sottotitoli → Testo »",
     "subtítulos: instala Whisper (pip install faster-whisper) o escribe el texto en «Subtítulos → Texto»"),
    ("silences coupés", "silences cut", "silenzi tagliati", "silencios cortados"),
    ("zoom alterné + whoosh à chaque coupe", "alternating zoom + whoosh on every cut",
     "zoom alternato + whoosh a ogni taglio", "zoom alterno + whoosh en cada corte"),
    ("musique au rythme", "music on the beat", "musica a tempo", "música al ritmo"),
    ("sticker S'abonner (3 dernières secondes)", "Subscribe sticker (last 3 seconds)",
     "sticker Iscriviti (ultimi 3 secondi)", "sticker Suscribirse (últimos 3 segundos)"),
    ("⚡ Mode viral appliqué : {done}.", "⚡ Viral mode applied: {done}.", "⚡ Modalità virale applicata: {done}.",
     "⚡ Modo viral aplicado: {done}."),
    ("Lance l'aperçu rapide pour voir le résultat.", "Run the quick preview to see the result.",
     "Avvia l'anteprima rapida per vedere il risultato.", "Lanza la vista previa rápida para ver el resultado."),

    # ---- Screen Record (enregistrement d'écran)
    ("Enregistrer l'écran", "Screen Record", "Registra schermo", "Grabar pantalla"),
    ("Screen Record est un enregistreur d'écran gratuit qui capture ton écran, ta voix, ton visage et le son "
     "de l'ordinateur — pour partager tout de suite après chaque enregistrement.",
     "Screen Record is a free screen recorder that captures your screen, voice, face and system audio — "
     "so you can share instantly after every recording.",
     "Screen Record è un registratore dello schermo gratuito che cattura schermo, voce, volto e audio del "
     "computer, così puoi condividere subito dopo ogni registrazione.",
     "Screen Record es un grabador de pantalla gratuito que captura tu pantalla, tu voz, tu cara y el audio del "
     "ordenador, para que compartas al instante después de cada grabación."),
    ("Gratuit · 100 % local · sans filigrane", "Free · 100% local · no watermark",
     "Gratis · 100% locale · senza filigrana", "Gratis · 100 % local · sin marca de agua"),
    ("Voir ce que fait chaque fonction", "See what each feature does", "Vedi cosa fa ogni funzione",
     "Ver qué hace cada función"),
    ("Enregistrement d'écran rapide et simple", "Fast and easy screen recording",
     "Registrazione dello schermo facile e veloce", "Grabación de pantalla rápida y sencilla"),
    ("Un écran entier ou une seule fenêtre, en un clic.", "A whole screen or a single window, in one click.",
     "Uno schermo intero o una sola finestra, con un clic.", "Una pantalla completa o una sola ventana, con un clic."),
    ("Ta voix au micro", "Record your voice from the microphone", "Registra la tua voce dal microfono",
     "Graba tu voz con el micrófono"),
    ("Commente pendant que tu enregistres.", "Narrate while you record.", "Commenta mentre registri.",
     "Comenta mientras grabas."),
    ("Le son de l'ordinateur", "Capture computer system audio", "Cattura l'audio del computer",
     "Captura el audio del ordenador"),
    ("Vidéos, musique, sons des applications : sans câble virtuel ni réglage.",
     "Videos, music, app sounds: no virtual cable, no setup.",
     "Video, musica, suoni delle app: senza cavo virtuale né configurazione.",
     "Vídeos, música, sonidos de las apps: sin cable virtual ni configuración."),
    ("Ta webcam", "Record from your webcam", "Registra dalla webcam", "Graba con tu webcam"),
    ("Ton visage dans un médaillon rond ou carré, de la taille et dans le coin de ton choix.",
     "Your face in a round or square bubble, at the size and in the corner you choose.",
     "Il tuo volto in un riquadro rotondo o quadrato, della dimensione e nell'angolo che preferisci.",
     "Tu cara en un círculo o un cuadrado, del tamaño y en la esquina que elijas."),
    ("Sans filigrane ni limite de durée", "No watermark and no time limit",
     "Nessuna filigrana e nessun limite di tempo", "Sin marca de agua ni límite de tiempo"),
    ("Tes vidéos t'appartiennent : enregistre aussi longtemps que tu veux.",
     "Your videos are yours: record as long as you want.",
     "I video sono tuoi: registra per tutto il tempo che vuoi.",
     "Tus vídeos son tuyos: graba todo el tiempo que quieras."),
    ("Léger, sans ralentissement", "Lightweight app (no lag)", "App leggera (nessun rallentamento)",
     "App ligera (sin retrasos)"),
    ("Encodage par la carte graphique quand elle le permet.", "Hardware encoding on your graphics card when available.",
     "Codifica con la scheda video quando è disponibile.", "Codificación con la tarjeta gráfica cuando está disponible."),
    ("Partage instantané par lien", "Instant sharing via link", "Condivisione immediata tramite link",
     "Compartir al instante con un enlace"),
    ("Un lien à ouvrir sur un téléphone ou un autre ordinateur de ton réseau Wi-Fi.",
     "A link to open on a phone or another computer on your Wi-Fi network.",
     "Un link da aprire su un telefono o un altro computer della tua rete Wi-Fi.",
     "Un enlace para abrir en un móvil u otro ordenador de tu red Wi-Fi."),
    ("Zoom automatique sur les clics", "Automatic zoom on clicks", "Zoom automatico sui clic",
     "Zoom automático en los clics"),
    ("L'image s'approche de chaque clic, suit le curseur, puis revient.",
     "The view zooms in on every click, follows the cursor, then zooms back out.",
     "L'inquadratura si avvicina a ogni clic, segue il cursore, poi torna indietro.",
     "La imagen se acerca a cada clic, sigue el cursor y luego vuelve."),
    ("Coupe automatique", "Automatic trimming", "Taglio automatico", "Recorte automático"),
    ("Le début, la fin et les longues pauses sont retirés tout seuls.",
     "The start, the end and long pauses are removed for you.",
     "L'inizio, la fine e le pause lunghe vengono tolti in automatico.",
     "El inicio, el final y las pausas largas se eliminan solos."),
    ("Version Short 9:16", "9:16 Short version", "Versione Short 9:16", "Versión Short 9:16"),
    ("Cadre qui suit le curseur, écran entier sur fond flou, ou écran en haut et webcam en bas : prête pour Shorts, "
     "Reels et TikTok.",
     "A frame that follows the cursor, the full screen on a blurred background, or the screen on top and the webcam "
     "below: ready for Shorts, Reels and TikTok.",
     "Inquadratura che segue il cursore, schermo intero su sfondo sfocato, oppure schermo sopra e webcam sotto: pronta "
     "per Shorts, Reels e TikTok.",
     "Encuadre que sigue el cursor, pantalla completa sobre fondo desenfocado, o pantalla arriba y webcam abajo: lista "
     "para Shorts, Reels y TikTok."),
    ("Que veux-tu enregistrer ?", "What do you want to record?", "Cosa vuoi registrare?", "¿Qué quieres grabar?"),
    ("Son et webcam", "Sound and webcam", "Audio e webcam", "Sonido y webcam"),
    ("Montage automatique", "Automatic editing", "Montaggio automatico", "Edición automática"),
    ("Montage automatique…", "Automatic editing…", "Montaggio automatico…", "Edición automática…"),
    ("Montage automatique… {pct} %", "Automatic editing… {pct}%", "Montaggio automatico… {pct}%",
     "Edición automática… {pct} %"),
    ("Ta vidéo", "Your video", "Il tuo video", "Tu vídeo"),
    ("dossier sorties/screen_record", "sorties/screen_record folder", "cartella sorties/screen_record",
     "carpeta sorties/screen_record"),
    ("Partager par lien", "Share via link", "Condividi tramite link", "Compartir con un enlace"),
    ("Micro", "Microphone", "Microfono", "Micrófono"),
    ("Son de l'ordinateur", "Computer audio", "Audio del computer", "Audio del ordenador"),
    ("Webcam", "Webcam", "Webcam", "Webcam"),
    ("Position de la webcam", "Webcam position", "Posizione della webcam", "Posición de la webcam"),
    ("Forme de la webcam", "Webcam shape", "Forma della webcam", "Forma de la webcam"),
    ("rond", "round", "rotondo", "redondo"),
    ("carré", "square", "quadrato", "cuadrado"),
    ("Taille de la webcam (%)", "Webcam size (%)", "Dimensione della webcam (%)", "Tamaño de la webcam (%)"),
    ("part de la hauteur de la vidéo", "share of the video height", "parte dell'altezza del video",
     "parte de la altura del vídeo"),
    ("Aperçu de la place de la webcam", "Preview of the webcam placement", "Anteprima della posizione della webcam",
     "Vista previa de la posición de la webcam"),
    ("ton écran", "your screen", "il tuo schermo", "tu pantalla"),
    ("Voir ma webcam en direct", "Show my webcam live", "Mostra la mia webcam in diretta", "Ver mi webcam en directo"),
    ("Arrêter l'aperçu", "Stop the preview", "Ferma l'anteprima", "Detener la vista previa"),
    ("Aperçu impossible : autorise la caméra dans le navigateur, ou ferme le programme qui l'utilise déjà.",
     "Preview unavailable: allow the camera in the browser, or close the program already using it.",
     "Anteprima impossibile: consenti la fotocamera nel browser, o chiudi il programma che la sta già usando.",
     "Vista previa imposible: permite la cámara en el navegador, o cierra el programa que ya la usa."),
    ("L'aperçu s'arrête tout seul au démarrage de l'enregistrement.",
     "The preview stops by itself when recording starts.",
     "L'anteprima si ferma da sola all'inizio della registrazione.",
     "La vista previa se detiene sola al empezar la grabación."),
    ("En direct : ce que la webcam enregistre", "Live: what the webcam is recording",
     "In diretta: ciò che la webcam sta registrando", "En directo: lo que graba la webcam"),
    ("Aperçu de la webcam pendant l'enregistrement", "Webcam preview while recording",
     "Anteprima della webcam durante la registrazione", "Vista previa de la webcam durante la grabación"),
    ("Aucun", "None", "Nessuno", "Ninguno"),
    ("Aucune", "None", "Nessuna", "Ninguna"),
    ("Actualiser les listes", "Refresh lists", "Aggiorna gli elenchi", "Actualizar las listas"),
    ("Force du zoom", "Zoom strength", "Intensità dello zoom", "Intensidad del zoom"),
    ("Coupe automatique (début, fin, longues pauses)", "Automatic trimming (start, end, long pauses)",
     "Taglio automatico (inizio, fine, pause lunghe)", "Recorte automático (inicio, final, pausas largas)"),
    ("Créer aussi la version 9:16 (Shorts, Reels, TikTok)", "Also create the 9:16 version (Shorts, Reels, TikTok)",
     "Crea anche la versione 9:16 (Shorts, Reels, TikTok)", "Crear también la versión 9:16 (Shorts, Reels, TikTok)"),
    ("Images par seconde", "Frames per second", "Fotogrammi al secondo", "Fotogramas por segundo"),
    ("Démarrer l'enregistrement", "Start recording", "Avvia la registrazione", "Iniciar la grabación"),
    ("Arrêter", "Stop", "Ferma", "Detener"),
    ("Avant de démarrer, ferme ce qui ne doit pas être vu (e-mails, mots de passe, notifications).",
     "Before you start, close anything that should not be seen (emails, passwords, notifications).",
     "Prima di iniziare, chiudi ciò che non deve vedersi (email, password, notifiche).",
     "Antes de empezar, cierra lo que no deba verse (correos, contraseñas, notificaciones)."),
    ("Les vidéos protégées (Netflix…) apparaissent en noir : c'est une protection du système.",
     "Protected videos (Netflix…) appear black: this is a system protection.",
     "I video protetti (Netflix…) appaiono neri: è una protezione del sistema.",
     "Los vídeos protegidos (Netflix…) aparecen en negro: es una protección del sistema."),
    ("Protège ta vie privée", "Protect your privacy", "Proteggi la tua privacy", "Protege tu privacidad"),
    ("Ok, démarrer", "Ok, start", "Ok, avvia", "Ok, empezar"),
    ("Mes enregistrements", "My recordings", "Le mie registrazioni", "Mis grabaciones"),
    ("Ouvrir le dossier", "Open folder", "Apri la cartella", "Abrir la carpeta"),
    ("Créer un lien de partage", "Create a share link", "Crea un link di condivisione", "Crear un enlace para compartir"),
    ("Arrêter le partage", "Stop sharing", "Interrompi la condivisione", "Dejar de compartir"),
    ("Lien de partage", "Share link", "Link di condivisione", "Enlace para compartir"),
    ("Ouvre ce lien sur un téléphone ou un ordinateur connecté au même Wi-Fi. La première fois, Windows peut "
     "demander d'autoriser l'accès au réseau : choisis « Réseaux privés ». Le lien fonctionne tant que FilCutPush est ouvert.",
     "Open this link on a phone or computer connected to the same Wi-Fi. The first time, Windows may ask you to "
     "allow network access: choose “Private networks”. The link works as long as FilCutPush is open.",
     "Apri questo link su un telefono o un computer collegato allo stesso Wi-Fi. La prima volta Windows può "
     "chiedere di consentire l'accesso alla rete: scegli « Reti private ». Il link funziona finché FilCutPush è aperto.",
     "Abre este enlace en un móvil u ordenador conectado a la misma Wi-Fi. La primera vez, Windows puede pedir "
     "que permitas el acceso a la red: elige «Redes privadas». El enlace funciona mientras FilCutPush esté abierto."),
    ("⏳ Départ dans {n} s : affiche la fenêtre ou la page à enregistrer.",
     "⏳ Starting in {n} s: bring up the window or page you want to record.",
     "⏳ Si parte tra {n} s: mostra la finestra o la pagina da registrare.",
     "⏳ Empieza en {n} s: muestra la ventana o la página que quieres grabar."),
    ("🔴 Enregistrement en cours · {time}", "🔴 Recording · {time}", "🔴 Registrazione in corso · {time}",
     "🔴 Grabando · {time}"),
    ("Pour arrêter : bouton « Arrêter » dans FilCutPush, ou {key} depuis n'importe quelle fenêtre.",
     "To stop: the “Stop” button in FilCutPush, or {key} from any window.",
     "Per fermare: pulsante « Ferma » in FilCutPush, oppure {key} da qualsiasi finestra.",
     "Para detener: botón «Detener» en FilCutPush, o {key} desde cualquier ventana."),
    ("Prêt. Choisis ce que tu veux enregistrer, puis clique sur « Démarrer l'enregistrement ».",
     "Ready. Choose what you want to record, then click “Start recording”.",
     "Pronto. Scegli cosa vuoi registrare, poi clicca su « Avvia la registrazione ».",
     "Listo. Elige qué quieres grabar y haz clic en «Iniciar la grabación»."),
    ("✅ Vidéo prête : {dur}.", "✅ Video ready: {dur}.", "✅ Video pronto: {dur}.", "✅ Vídeo listo: {dur}."),
    ("{cut} retirées (début, fin, pauses).", "{cut} removed (start, end, pauses).",
     "{cut} tolti (inizio, fine, pause).", "{cut} eliminados (inicio, final, pausas)."),
    ("{n} zooms automatiques.", "{n} automatic zooms.", "{n} zoom automatici.", "{n} zooms automáticos."),
    ("Choisis d'abord un enregistrement.", "Choose a recording first.", "Scegli prima una registrazione.",
     "Elige primero una grabación."),
    ("principal", "main", "principale", "principal"),
    ("Écran {n}", "Screen {n}", "Schermo {n}", "Pantalla {n}"),
    ("Choisis un écran ou une fenêtre.", "Choose a screen or a window.", "Scegli uno schermo o una finestra.",
     "Elige una pantalla o una ventana."),
    ("Clique sur « Actualiser les listes » si la liste est vide.", "Click “Refresh lists” if the list is empty.",
     "Clicca su « Aggiorna gli elenchi » se l'elenco è vuoto.", "Haz clic en «Actualizar las listas» si la lista está vacía."),
    ("La fenêtre choisie est fermée ou réduite.", "The chosen window is closed or minimized.",
     "La finestra scelta è chiusa o ridotta a icona.", "La ventana elegida está cerrada o minimizada."),
    ("Ouvre-la à l'écran, puis clique sur « Actualiser les listes ».",
     "Bring it up on screen, then click “Refresh lists”.",
     "Aprila sullo schermo, poi clicca su « Aggiorna gli elenchi ».",
     "Ábrela en pantalla y haz clic en «Actualizar las listas»."),
    ("L'enregistrement d'écran fonctionne sous Windows, Linux (X11) et macOS.",
     "Screen recording works on Windows, Linux (X11) and macOS.",
     "La registrazione dello schermo funziona su Windows, Linux (X11) e macOS.",
     "La grabación de pantalla funciona en Windows, Linux (X11) y macOS."),
    ("Un enregistrement est déjà en cours.", "A recording is already in progress.",
     "Una registrazione è già in corso.", "Ya hay una grabación en curso."),
    ("{source} indisponible : {msg}", "{source} unavailable: {msg}", "{source} non disponibile: {msg}",
     "{source} no disponible: {msg}"),
    ("La capture de l'écran n'a pas démarré : {msg}", "Screen capture did not start: {msg}",
     "La cattura dello schermo non è partita: {msg}", "La captura de pantalla no se inició: {msg}"),
    ("Arrêt de l'enregistrement…", "Stopping the recording…", "Arresto della registrazione…",
     "Deteniendo la grabación…"),
    ("Les fichiers bruts sont conservés ici : {path}", "The raw files are kept here: {path}",
     "I file grezzi sono conservati qui: {path}", "Los archivos sin editar se guardan aquí: {path}"),
    ("Rien n'a été enregistré.", "Nothing was recorded.", "Non è stato registrato nulla.", "No se grabó nada."),
    ("Recommence : l'enregistrement a été arrêté trop tôt.", "Try again: the recording was stopped too early.",
     "Riprova: la registrazione è stata fermata troppo presto.", "Vuelve a intentarlo: la grabación se detuvo demasiado pronto."),
    ("Recherche des pauses…", "Looking for pauses…", "Ricerca delle pause…", "Buscando pausas…"),
    ("Export simple de secours…", "Simple backup export…", "Esportazione semplice di riserva…",
     "Exportación simple de respaldo…"),
    ("Terminé.", "Done.", "Fatto.", "Listo."),
    ("Aucun réseau détecté.", "No network detected.", "Nessuna rete rilevata.", "No se detectó ninguna red."),
    ("Connecte l'ordinateur au Wi-Fi ou à la box pour partager.",
     "Connect the computer to Wi-Fi or to your router to share.",
     "Collega il computer al Wi-Fi o al router per condividere.",
     "Conecta el ordenador a la Wi-Fi o al router para compartir."),
    ("Informations système", "System information", "Informazioni di sistema", "Información del sistema"),
    # ---- Screen Record : pause, mises en page 9:16, réduction du bruit
    ("Pause et reprise", "Pause and resume", "Pausa e ripresa", "Pausa y reanudación"),
    ("Mets en pause quand tu veux : rien n'est enregistré pendant la pause.",
     "Pause whenever you like: nothing is recorded during the pause.",
     "Metti in pausa quando vuoi: durante la pausa non viene registrato niente.",
     "Pausa cuando quieras: no se graba nada durante la pausa."),
    ("Réduction du bruit", "Noise reduction", "Riduzione del rumore", "Reducción de ruido"),
    ("Ventilateur, clavier, souffle : ta voix reste, le bruit part.",
     "Fan, keyboard, hiss: your voice stays, the noise goes.",
     "Ventola, tastiera, fruscio: la tua voce resta, il rumore se ne va.",
     "Ventilador, teclado, soplido: tu voz se queda, el ruido se va."),
    ("Pause : bouton « Pause », ou {key}.", "Pause: “Pause” button, or {key}.",
     "Pausa: pulsante «Pausa», oppure {key}.", "Pausa: botón «Pausa», o {key}."),
    ("⏸️ En pause · {time} enregistrées. Rien n'est capturé pendant la pause.",
     "⏸️ Paused · {time} recorded. Nothing is captured during the pause.",
     "⏸️ In pausa · {time} registrati. Durante la pausa non viene catturato niente.",
     "⏸️ En pausa · {time} grabados. No se captura nada durante la pausa."),
    ("Pour reprendre : bouton « Reprendre » (départ dans 3 s), ou {key} (tout de suite).",
     "To resume: “Resume” button (starts in 3 s), or {key} (right away).",
     "Per riprendere: pulsante «Riprendi» (parte tra 3 s), oppure {key} (subito).",
     "Para reanudar: botón «Reanudar» (empieza en 3 s), o {key} (al instante)."),
    ("⏳ Reprise dans {n} s : affiche la fenêtre ou la page à enregistrer.",
     "⏳ Resuming in {n} s: bring up the window or page to record.",
     "⏳ Si riprende tra {n} s: mostra la finestra o la pagina da registrare.",
     "⏳ Se reanuda en {n} s: muestra la ventana o la página que quieres grabar."),
    ("Reprendre", "Resume", "Riprendi", "Reanudar"),
    ("Pause", "Pause", "Pausa", "Pausa"),
    ("Réduction du bruit du micro", "Microphone noise reduction", "Riduzione del rumore del microfono",
     "Reducción de ruido del micrófono"),
    ("Mise en page 9:16", "9:16 layout", "Impaginazione 9:16", "Diseño 9:16"),
    ("sans webcam, « écran en haut + webcam en bas » devient « écran entier + fond flou »",
     "without a webcam, “screen on top + webcam below” becomes “full screen + blurred background”",
     "senza webcam, «schermo sopra + webcam sotto» diventa «schermo intero + sfondo sfocato»",
     "sin webcam, «pantalla arriba + webcam abajo» pasa a ser «pantalla completa + fondo desenfocado»"),
    ("suivre le curseur", "follow the cursor", "segui il cursore", "seguir el cursor"),
    ("écran entier + fond flou", "full screen + blurred background", "schermo intero + sfondo sfocato",
     "pantalla completa + fondo desenfocado"),
    ("écran en haut + webcam en bas", "screen on top + webcam below", "schermo sopra + webcam sotto",
     "pantalla arriba + webcam abajo"),
    ("légère", "light", "leggera", "ligera"),
    ("forte (voix)", "strong (voice)", "forte (voce)", "fuerte (voz)"),
    ("Réduction du bruit (son des clips)", "Noise reduction (clip audio)", "Riduzione del rumore (audio delle clip)",
     "Reducción de ruido (audio de los clips)"),
    ("légère : souffle constant ; forte : garde la voix et retire ventilateur, clavier, climatisation",
     "light: constant hiss; strong: keeps the voice and removes fan, keyboard, air conditioning",
     "leggera: fruscio costante; forte: tiene la voce e toglie ventola, tastiera, condizionatore",
     "ligera: soplido constante; fuerte: conserva la voz y quita ventilador, teclado, aire acondicionado"),
    ("Réduire le bruit", "Reduce noise", "Riduci il rumore", "Reducir el ruido"),
    ("souffle, ventilateur, clavier", "hiss, fan, keyboard", "fruscio, ventola, tastiera", "soplido, ventilador, teclado"),
    ("Niveau", "Level", "Livello", "Nivel"),
    ("Extrait à partir de (s)", "Sample from (s)", "Estratto a partire da (s)", "Fragmento desde (s)"),
    ("Écouter 10 s avant / après", "Listen to 10 s before / after", "Ascolta 10 s prima / dopo",
     "Escuchar 10 s antes / después"),
    ("Nettoyer le fichier", "Clean the file", "Pulisci il file", "Limpiar el archivo"),
    ("Avant", "Before", "Prima", "Antes"),
    ("Après", "After", "Dopo", "Después"),
    ("Vidéo : l'image est copiée sans perte, seul le son est nettoyé (MP4). Audio seul : fichier WAV. Pour un montage, "
     "choisis plutôt « Réduction du bruit » dans Réglages → Audio.",
     "Video: the picture is copied losslessly, only the sound is cleaned (MP4). Audio only: WAV file. For an edit, "
     "use “Noise reduction” in Settings → Audio instead.",
     "Video: l'immagine viene copiata senza perdita, viene pulito solo l'audio (MP4). Solo audio: file WAV. Per un "
     "montaggio, usa invece «Riduzione del rumore» in Impostazioni → Audio.",
     "Vídeo: la imagen se copia sin pérdida, solo se limpia el sonido (MP4). Solo audio: archivo WAV. Para un montaje, "
     "usa mejor «Reducción de ruido» en Ajustes → Audio."),
    ("🔇 Réduction du bruit : {level}", "🔇 Noise reduction: {level}", "🔇 Riduzione del rumore: {level}",
     "🔇 Reducción de ruido: {level}"),
    ("Assemblage des morceaux…", "Joining the parts…", "Unione delle parti…", "Uniendo las partes…"),
    ("Choisis un niveau de réduction du bruit.", "Choose a noise reduction level.",
     "Scegli un livello di riduzione del rumore.", "Elige un nivel de reducción de ruido."),
    ("Ce fichier n'a pas de son : {name}", "This file has no sound: {name}", "Questo file non ha audio: {name}",
     "Este archivo no tiene sonido: {name}"),
    # ---- Screen Record sous Linux et macOS
    ("Le FFmpeg trouvé ne sait pas capturer l'écran ou le son ({what}).",
     "The FFmpeg found cannot capture the screen or sound ({what}).",
     "L'FFmpeg trovato non sa catturare lo schermo o l'audio ({what}).",
     "El FFmpeg encontrado no sabe capturar la pantalla o el sonido ({what})."),
    ("Installe FFmpeg avec ton gestionnaire de paquets : « sudo apt install ffmpeg » (Linux) ou « brew install ffmpeg » "
     "(Mac), puis relance FilCutPush.",
     "Install FFmpeg with your package manager: “sudo apt install ffmpeg” (Linux) or “brew install ffmpeg” (Mac), "
     "then restart FilCutPush.",
     "Installa FFmpeg con il gestore dei pacchetti: «sudo apt install ffmpeg» (Linux) o «brew install ffmpeg» (Mac), "
     "poi riavvia FilCutPush.",
     "Instala FFmpeg con tu gestor de paquetes: «sudo apt install ffmpeg» (Linux) o «brew install ffmpeg» (Mac) y "
     "vuelve a abrir FilCutPush."),
    ("Sous Wayland, l'enregistrement d'écran n'est pas encore possible.",
     "Screen recording is not possible under Wayland yet.",
     "Con Wayland la registrazione dello schermo non è ancora possibile.",
     "Con Wayland todavía no se puede grabar la pantalla."),
    ("À l'écran de connexion, choisis une session « Xorg » (par exemple « Ubuntu sur Xorg »), puis relance FilCutPush.",
     "On the login screen, choose an “Xorg” session (for example “Ubuntu on Xorg”), then restart FilCutPush.",
     "Nella schermata di accesso scegli una sessione «Xorg» (ad esempio «Ubuntu su Xorg»), poi riavvia FilCutPush.",
     "En la pantalla de inicio de sesión, elige una sesión «Xorg» (por ejemplo «Ubuntu en Xorg») y vuelve a abrir "
     "FilCutPush."),
    ("Aucun affichage X11 trouvé (variable DISPLAY vide).", "No X11 display found (DISPLAY variable is empty).",
     "Nessuno schermo X11 trovato (variabile DISPLAY vuota).",
     "No se encontró ninguna pantalla X11 (variable DISPLAY vacía)."),
    ("Lance FilCutPush depuis ta session de bureau, pas depuis une console sans affichage.",
     "Start FilCutPush from your desktop session, not from a console without a display.",
     "Avvia FilCutPush dalla sessione desktop, non da una console senza schermo.",
     "Abre FilCutPush desde tu sesión de escritorio, no desde una consola sin pantalla."),
    ("Micro par défaut", "Default microphone", "Microfono predefinito", "Micrófono predeterminado"),
    ("Son de l'ordinateur (sortie par défaut)", "Computer audio (default output)",
     "Audio del computer (uscita predefinita)", "Audio del ordenador (salida predeterminada)"),
    ("le son n'a pas démarré", "the sound did not start", "l'audio non è partito", "el sonido no se inició"),
    ("Souris et clavier non suivis (zoom et coupe automatiques limités) : {msg}",
     "Mouse and keyboard not tracked (automatic zoom and trimming limited): {msg}",
     "Mouse e tastiera non rilevati (zoom e taglio automatici limitati): {msg}",
     "Ratón y teclado sin seguimiento (zoom y recorte automáticos limitados): {msg}"),
    ("sur Mac : installe BlackHole (gratuit) et envoie le son vers lui, sinon cette liste reste vide",
     "on Mac: install BlackHole (free) and send the sound to it, otherwise this list stays empty",
     "su Mac: installa BlackHole (gratuito) e invia l'audio a BlackHole, altrimenti l'elenco resta vuoto",
     "en Mac: instala BlackHole (gratis) y envía el sonido a él; si no, esta lista queda vacía"),
    ("Mac : autorise FilCutPush (ou le Terminal) dans Réglages Système → Confidentialité et sécurité : « Enregistrement de "
     "l'écran », « Micro », « Caméra », et « Surveillance de l'entrée » pour les raccourcis. Sur un portable, les "
     "touches F8 / F9 se tapent avec fn.",
     "Mac: allow FilCutPush (or Terminal) in System Settings → Privacy & Security: “Screen Recording”, “Microphone”, "
     "“Camera”, and “Input Monitoring” for the shortcuts. On a laptop, press F8 / F9 together with fn.",
     "Mac: autorizza FilCutPush (o il Terminale) in Impostazioni di Sistema → Privacy e sicurezza: «Registrazione schermo», "
     "«Microfono», «Fotocamera» e «Monitoraggio input» per le scorciatoie. Su un portatile, F8 / F9 si premono con fn.",
     "Mac: autoriza FilCutPush (o el Terminal) en Ajustes del Sistema → Privacidad y seguridad: «Grabación de pantalla», "
     "«Micrófono», «Cámara» y «Monitorización de entrada» para los atajos. En un portátil, F8 / F9 se pulsan con fn."),
    ("Linux : fonctionne dans une session X11 (Xorg). Sous Wayland, choisis « Xorg » à l'écran de connexion.",
     "Linux: works in an X11 (Xorg) session. Under Wayland, choose “Xorg” on the login screen.",
     "Linux: funziona in una sessione X11 (Xorg). Con Wayland, scegli «Xorg» nella schermata di accesso.",
     "Linux: funciona en una sesión X11 (Xorg). Con Wayland, elige «Xorg» en la pantalla de inicio de sesión."),
    # ---- Découper en scènes (core/scenecut.py)
    ("Découper en scènes", "Split into scenes", "Dividi in scene", "Dividir en escenas"),
    ("Vidéo à découper", "Video to split", "Video da dividere", "Vídeo que dividir"),
    ("Comment découper ?", "How to split?", "Come dividere?", "¿Cómo dividir?"),
    ("changements de plan", "shot changes", "cambi di inquadratura", "cambios de plano"),
    ("pauses dans la parole", "pauses in speech", "pause nel parlato", "pausas al hablar"),
    ("toutes les N secondes", "every N seconds", "ogni N secondi", "cada N segundos"),
    ("pauses dans la parole : quelqu'un parle sans changement de plan (tutoriel, podcast, discours) · toutes les N "
     "secondes : morceaux de durée fixe",
     "pauses in speech: someone talks without shot changes (tutorial, podcast, speech) · every N seconds: "
     "fixed-length pieces",
     "pause nel parlato: qualcuno parla senza cambi di inquadratura (tutorial, podcast, discorso) · ogni N secondi: "
     "pezzi di durata fissa",
     "pausas al hablar: alguien habla sin cambios de plano (tutorial, pódcast, discurso) · cada N segundos: "
     "trozos de duración fija"),
    ("Durée de chaque scène (s)", "Length of each scene (s)", "Durata di ogni scena (s)",
     "Duración de cada escena (s)"),
    ("Placer chaque coupure sur la pause la plus proche", "Move each cut to the nearest pause",
     "Sposta ogni taglio sulla pausa più vicina", "Mover cada corte a la pausa más cercana"),
    ("évite de couper au milieu d'un mot ; décoché : coupures exactes",
     "avoids cutting in the middle of a word; unchecked: exact cuts",
     "evita di tagliare a metà parola; senza spunta: tagli esatti",
     "evita cortar en mitad de una palabra; sin marcar: cortes exactos"),
    ("Unir les scènes plus courtes que (s)", "Merge scenes shorter than (s)", "Unisci le scene più corte di (s)",
     "Unir las escenas más cortas que (s)"),
    ("ne découpe pas : une scène trop courte rejoint la précédente",
     "does not split: a scene that is too short joins the previous one",
     "non divide: una scena troppo corta si unisce alla precedente",
     "no divide: una escena demasiado corta se une a la anterior"),
    ("{n} coupures trouvées, mais les scènes duraient moins de {s:g} s et ont été regroupées : baisse « Unir les "
     "scènes plus courtes que ».",
     "{n} cuts found, but the scenes were shorter than {s:g} s and were merged: lower “Merge scenes shorter than”.",
     "{n} tagli trovati, ma le scene duravano meno di {s:g} s e sono state unite: abbassa «Unisci le scene più "
     "corte di».",
     "{n} cortes encontrados, pero las escenas duraban menos de {s:g} s y se han unido: baja «Unir las escenas más "
     "cortas que»."),
    ("Aucune pause trouvée : la parole est continue ou couverte par une musique. Essaie « toutes les N secondes » ou "
     "une sensibilité plus haute.",
     "No pause found: the speech is continuous or covered by music. Try “every N seconds” or a higher sensitivity.",
     "Nessuna pausa trovata: il parlato è continuo o coperto dalla musica. Prova «ogni N secondi» o una sensibilità "
     "più alta.",
     "No se encontró ninguna pausa: el habla es continua o la tapa una música. Prueba «cada N segundos» o una "
     "sensibilidad más alta."),
    ("La scène {k} dure {d} sur {t} : aucune pause trouvée dans cette partie (parole continue ou musique). Essaie "
     "« toutes les N secondes » ou une sensibilité plus haute.",
     "Scene {k} lasts {d} of {t}: no pause found in that part (continuous speech or music). Try “every N seconds” "
     "or a higher sensitivity.",
     "La scena {k} dura {d} su {t}: nessuna pausa trovata in quella parte (parlato continuo o musica). Prova «ogni "
     "N secondi» o una sensibilità più alta.",
     "La escena {k} dura {d} de {t}: no se encontró ninguna pausa en esa parte (habla continua o música). Prueba "
     "«cada N segundos» o una sensibilidad más alta."),
    ("La scène {k} dure {d} sur {t} : cette partie est filmée en une seule prise de vue. Essaie « pauses dans la "
     "parole » ou « toutes les N secondes ».",
     "Scene {k} lasts {d} of {t}: that part is filmed in a single shot. Try “pauses in speech” or “every N seconds”.",
     "La scena {k} dura {d} su {t}: quella parte è ripresa con un'unica inquadratura. Prova «pause nel parlato» o "
     "«ogni N secondi».",
     "La escena {k} dura {d} de {t}: esa parte está grabada en una sola toma. Prueba «pausas al hablar» o «cada N "
     "segundos»."),
    ("La vidéo est plus courte que la durée choisie : baisse « Durée de chaque scène ».",
     "The video is shorter than the chosen length: lower “Length of each scene”.",
     "Il video è più corto della durata scelta: abbassa «Durata di ogni scena».",
     "El vídeo es más corto que la duración elegida: baja «Duración de cada escena»."),
    ("Aucun changement de plan trouvé : c'est sans doute une seule prise de vue. Essaie « pauses dans la parole », "
     "« toutes les N secondes » ou une sensibilité plus haute.",
     "No shot change found: it is probably a single shot. Try “pauses in speech”, “every N seconds” or a higher "
     "sensitivity.",
     "Nessun cambio di inquadratura trovato: probabilmente è un'unica ripresa. Prova «pause nel parlato», «ogni N "
     "secondi» o una sensibilità più alta.",
     "No se encontró ningún cambio de plano: probablemente es una sola toma. Prueba «pausas al hablar», «cada N "
     "segundos» o una sensibilidad más alta."),
    ("Sensibilité", "Sensitivity", "Sensibilità", "Sensibilidad"),
    ("basse", "low", "bassa", "baja"),
    ("moyenne", "medium", "media", "media"),
    ("haute = plus de scènes", "high = more scenes", "alta = più scene", "alta = más escenas"),
    ("Trouver les scènes", "Find the scenes", "Trova le scene", "Buscar las escenas"),
    ("Vidéo d'origine", "Original video", "Video originale", "Vídeo original"),
    ("Choisis les scènes à garder", "Choose the scenes to keep", "Scegli le scene da tenere",
     "Elige las escenas que conservar"),
    ("Clic : garder ✓ / exclure · ▶ : lire la scène · clic droit (ou ⋯) : toutes les options",
     "Click: keep ✓ / exclude · ▶: play the scene · right-click (or ⋯): all options",
     "Clic: tieni ✓ / escludi · ▶: riproduci la scena · clic destro (o ⋯): tutte le opzioni",
     "Clic: conservar ✓ / excluir · ▶: reproducir la escena · clic derecho (o ⋯): todas las opciones"),
    ("Une seule vidéo avec les scènes gardées", "One video with the kept scenes", "Un unico video con le scene tenute",
     "Un solo vídeo con las escenas conservadas"),
    ("Créer la vidéo", "Create the video", "Crea il video", "Crear el vídeo"),
    ("Les scènes trouvées apparaîtront ici.", "The scenes found will appear here.", "Le scene trovate appariranno qui.",
     "Las escenas encontradas aparecerán aquí."),
    ("**{n} scènes** · {k} gardées · durée gardée **{d}** sur {t}", "**{n} scenes** · {k} kept · kept length **{d}** of {t}",
     "**{n} scene** · {k} tenute · durata tenuta **{d}** su {t}",
     "**{n} escenas** · {k} conservadas · duración conservada **{d}** de {t}"),
    ("gardée", "kept", "tenuta", "conservada"),
    ("exclue", "excluded", "esclusa", "excluida"),
    ("Toutes les options", "All options", "Tutte le opzioni", "Todas las opciones"),
    ("Lire cette scène", "Play this scene", "Riproduci questa scena", "Reproducir esta escena"),
    ("Garder cette scène", "Keep this scene", "Tieni questa scena", "Conservar esta escena"),
    ("Exclure cette scène", "Exclude this scene", "Escludi questa scena", "Excluir esta escena"),
    ("Garder seulement celle-ci", "Keep only this one", "Tieni solo questa", "Conservar solo esta"),
    ("Fusionner avec la précédente", "Merge with the previous one", "Unisci alla precedente", "Unir con la anterior"),
    ("Fusionner avec la suivante", "Merge with the next one", "Unisci alla successiva", "Unir con la siguiente"),
    ("Couper en deux", "Split in two", "Dividi in due", "Cortar en dos"),
    ("Exporter cette scène seule", "Export this scene only", "Esporta solo questa scena", "Exportar solo esta escena"),
    ("Tout garder", "Keep all", "Tieni tutte", "Conservar todas"),
    ("Tout exclure", "Exclude all", "Escludi tutte", "Excluir todas"),
    ("Inverser la sélection", "Invert selection", "Inverti la selezione", "Invertir la selección"),
    ("Annuler", "Undo", "Annulla", "Deshacer"),
    ("Rien à annuler.", "Nothing to undo.", "Niente da annullare.", "Nada que deshacer."),
    ("Recherche des scènes", "Finding the scenes", "Ricerca delle scene", "Buscando las escenas"),
    ("Création des miniatures", "Creating thumbnails", "Creazione delle miniature", "Creando miniaturas"),
    ("Création de la vidéo", "Creating the video", "Creazione del video", "Creando el vídeo"),
    ("Clique d'abord sur « Trouver les scènes ».", "First click “Find the scenes”.", "Clicca prima su «Trova le scene».",
     "Primero haz clic en «Buscar las escenas»."),
    ("Choisis un fichier vidéo (MP4, MOV, MKV, WEBM…).", "Choose a video file (MP4, MOV, MKV, WEBM…).",
     "Scegli un file video (MP4, MOV, MKV, WEBM…).", "Elige un archivo de vídeo (MP4, MOV, MKV, WEBM…)."),
    ("Durée de la vidéo illisible : {name}", "Unreadable video length: {name}", "Durata del video illeggibile: {name}",
     "Duración del vídeo ilegible: {name}"),
    ("Le fichier est peut-être incomplet : réexporte-le puis réessaie.",
     "The file may be incomplete: export it again, then retry.",
     "Il file forse è incompleto: esportalo di nuovo e riprova.",
     "Puede que el archivo esté incompleto: vuelve a exportarlo y reinténtalo."),
    ("Cette vidéo n'a pas de son : impossible de trouver les pauses dans la parole.",
     "This video has no sound: pauses in speech cannot be found.",
     "Questo video non ha audio: impossibile trovare le pause nel parlato.",
     "Este vídeo no tiene sonido: no se pueden encontrar las pausas al hablar."),
    ("Choisis plutôt « changements de plan ».", "Choose “shot changes” instead.",
     "Scegli invece «cambi di inquadratura».", "Elige mejor «cambios de plano»."),
    ("Aucune scène gardée.", "No scene kept.", "Nessuna scena tenuta.", "Ninguna escena conservada."),
    ("Clique sur une scène pour la garder (✓), puis réessaie.", "Click a scene to keep it (✓), then retry.",
     "Clicca su una scena per tenerla (✓), poi riprova.", "Haz clic en una escena para conservarla (✓) y reinténtalo."),
    # ---- Barre flottante de Screen Record (core/floatbar.py, core/barapi.py)
    ("Afficher la barre sur le bureau", "Show the bar on the desktop", "Mostra la barra sul desktop",
     "Mostrar la barra en el escritorio"),
    ("Ouvrir la barre au démarrage de FilCutPush", "Open the bar when FilCutPush starts", "Apri la barra all'avvio di FilCutPush",
     "Abrir la barra al iniciar FilCutPush"),
    ("toujours au premier plan : enregistrer, pause, arrêter, photo de l'écran ou d'une zone, sans revenir dans FilCutPush",
     "always on top: record, pause, stop, screenshot of the screen or of an area, without going back to FilCutPush",
     "sempre in primo piano: registra, pausa, ferma, foto dello schermo o di una zona, senza tornare in FilCutPush",
     "siempre en primer plano: grabar, pausa, detener, captura de la pantalla o de una zona, sin volver a FilCutPush"),
    ("Barre ouverte sur le bord droit de l'écran. Fais-la glisser où tu veux.",
     "Bar opened on the right edge of the screen. Drag it wherever you like.",
     "Barra aperta sul bordo destro dello schermo. Trascinala dove vuoi.",
     "Barra abierta en el borde derecho de la pantalla. Arrástrala donde quieras."),
    ("La barre est déjà ouverte.", "The bar is already open.", "La barra è già aperta.", "La barra ya está abierta."),
    ("Ouvrir la barre", "Open the bar", "Apri la barra", "Abrir la barra"),
    ("Réduire la barre", "Collapse the bar", "Riduci la barra", "Reducir la barra"),
    ("Photo de l'écran", "Screenshot", "Foto dello schermo", "Captura de pantalla"),
    ("Réglages", "Settings", "Impostazioni", "Ajustes"),
    ("Annuler le compte à rebours", "Cancel the countdown", "Annulla il conto alla rovescia",
     "Cancelar la cuenta atrás"),
    ("Arrêter l'enregistrement", "Stop recording", "Ferma la registrazione", "Detener la grabación"),
    ("Montage en cours… {p} %", "Editing in progress… {p}%", "Montaggio in corso… {p}%", "Montaje en curso… {p} %"),
    ("Ouvrir la vidéo", "Open the video", "Apri il video", "Abrir el vídeo"),
    ("FilCutPush ne répond pas.", "FilCutPush is not responding.", "FilCutPush non risponde.", "FilCutPush no responde."),
    ("📷 Photo enregistrée : {name}", "📷 Screenshot saved: {name}", "📷 Foto salvata: {name}",
     "📷 Captura guardada: {name}"),
    ("Ouvrir l'image", "Open the image", "Apri l'immagine", "Abrir la imagen"),
    ("Dessiner une zone…", "Draw an area…", "Disegna una zona…", "Dibujar una zona…"),
    ("Zone {w}×{h}", "Area {w}×{h}", "Zona {w}×{h}", "Zona {w}×{h}"),
    ("Ouvrir Screen Record dans FilCutPush", "Open Screen Record in FilCutPush", "Apri Screen Record in FilCutPush",
     "Abrir Screen Record en FilCutPush"),
    ("Ouvrir le dossier des enregistrements", "Open the recordings folder", "Apri la cartella delle registrazioni",
     "Abrir la carpeta de grabaciones"),
    ("Fermer la barre", "Close the bar", "Chiudi la barra", "Cerrar la barra"),
    ("Fais glisser pour choisir la zone · Échap pour annuler", "Drag to choose the area · Esc to cancel",
     "Trascina per scegliere la zona · Esc per annullare", "Arrastra para elegir la zona · Esc para cancelar"),
    ("Zone trop petite (64 × 64 pixels minimum).", "Area too small (64 × 64 pixels minimum).",
     "Zona troppo piccola (minimo 64 × 64 pixel).", "Zona demasiado pequeña (mínimo 64 × 64 píxeles)."),
    ("choisis la zone", "choose the area", "scegli la zona", "elige la zona"),
    ("Photo", "Screenshot", "Foto", "Captura"),
    ("Enregistrer", "Record", "Registra", "Grabar"),
    ("📷 Fais glisser pour choisir la zone de la photo, ou clique sur un écran pour le prendre entier · Échap pour "
     "annuler",
     "📷 Drag to choose the area of the screenshot, or click a screen to take all of it · Esc to cancel",
     "📷 Trascina per scegliere la zona della foto, o clicca su uno schermo per prenderlo intero · Esc per annullare",
     "📷 Arrastra para elegir la zona de la captura, o haz clic en una pantalla para tomarla entera · Esc para "
     "cancelar"),
    ("🎥 Fais glisser pour choisir la zone à filmer, ou clique sur un écran pour le prendre entier · Échap pour "
     "annuler",
     "🎥 Drag to choose the area to record, or click a screen to record all of it · Esc to cancel",
     "🎥 Trascina per scegliere la zona da registrare, o clicca su uno schermo per prenderlo intero · Esc per "
     "annullare",
     "🎥 Arrastra para elegir la zona que grabar, o haz clic en una pantalla para tomarla entera · Esc para "
     "cancelar"),
    ("Fais glisser pour choisir la zone, ou clique sur un écran · Échap pour annuler",
     "Drag to choose the area, or click a screen · Esc to cancel",
     "Trascina per scegliere la zona, o clicca su uno schermo · Esc per annullare",
     "Arrastra para elegir la zona, o haz clic en una pantalla · Esc para cancelar"),
    ("{name} · clic : tout l'écran", "{name} · click: whole screen", "{name} · clic: tutto lo schermo",
     "{name} · clic: toda la pantalla"),
    ("📷 Photo copiée : colle-la où tu veux avec {keys}.", "📷 Screenshot copied: paste it anywhere with {keys}.",
     "📷 Foto copiata: incollala dove vuoi con {keys}.", "📷 Captura copiada: pégala donde quieras con {keys}."),
    ("Enregistrée aussi : {name}", "Also saved as: {name}", "Salvata anche come: {name}",
     "Guardada también como: {name}"),
    # ---- Écran partagé (core/splitscreen.py)
    ("Écran partagé (plusieurs vidéos)", "Split screen (several videos)", "Schermo diviso (più video)",
     "Pantalla dividida (varios vídeos)"),
    ("2 à 4 vidéos", "2 to 4 videos", "Da 2 a 4 video", "De 2 a 4 vídeos"),
    ("une par case, dans l'ordre", "one per cell, in order", "uno per riquadro, in ordine", "uno por casilla, en orden"),
    ("(facultatif)", "(optional)", "(facoltativo)", "(opcional)"),
    ("Disposition", "Layout", "Disposizione", "Disposición"),
    ("côte à côte", "side by side", "affiancati", "lado a lado"),
    ("haut / bas", "top / bottom", "sopra / sotto", "arriba / abajo"),
    ("grille", "grid", "griglia", "cuadrícula"),
    ("une grande + petites", "one large + small ones", "uno grande + piccoli", "una grande + pequeñas"),
    ("Espace entre les cases (px)", "Space between cells (px)", "Spazio tra i riquadri (px)",
     "Espacio entre casillas (px)"),
    ("Durée : comme la vidéo…", "Length: like the video that is…", "Durata: come il video…", "Duración: como el vídeo…"),
    ("la plus courte", "shortest", "più corto", "más corto"),
    ("la plus longue", "longest", "più lungo", "más largo"),
    ("la plus longue : les autres se figent sur leur dernière image",
     "longest: the others freeze on their last frame",
     "più lungo: gli altri restano fermi sull'ultima immagine",
     "más largo: los demás se congelan en su última imagen"),
    ("Son", "Sound", "Audio", "Sonido"),
    ("toutes (mélange)", "all (mixed)", "tutti (mix)", "todos (mezcla)"),
    ("vidéo 1", "video 1", "video 1", "vídeo 1"),
    ("vidéo 2", "video 2", "video 2", "vídeo 2"),
    ("vidéo 3", "video 3", "video 3", "vídeo 3"),
    ("vidéo 4", "video 4", "video 4", "vídeo 4"),
    ("aucun son", "no sound", "nessun audio", "sin sonido"),
    ("Aperçu et vidéo finale", "Preview and final video", "Anteprima e video finale", "Vista previa y vídeo final"),
    ("Ajoute entre 2 et 4 vidéos.", "Add between 2 and 4 videos.", "Aggiungi da 2 a 4 video.", "Añade entre 2 y 4 vídeos."),
    ("Une vidéo par case : « Vidéo 1 », « Vidéo 2 »…", "One video per cell: “Video 1”, “Video 2”…",
     "Un video per riquadro: «Video 1», «Video 2»…", "Un vídeo por casilla: «Vídeo 1», «Vídeo 2»…"),
    ("Ce fichier n'est ni une vidéo ni une image ({name}).", "This file is neither a video nor an image ({name}).",
     "Questo file non è né un video né un'immagine ({name}).", "Este archivo no es ni un vídeo ni una imagen ({name})."),
    ("Il faut au moins une vidéo (les images seules n'ont pas de durée).",
     "At least one video is needed (images alone have no length).",
     "Serve almeno un video (le immagini da sole non hanno durata).",
     "Hace falta al menos un vídeo (las imágenes solas no tienen duración)."),
    ("Remplace une des images par une vidéo.", "Replace one of the images with a video.",
     "Sostituisci una delle immagini con un video.", "Sustituye una de las imágenes por un vídeo."),
    ("Le son choisi ({a}) correspond à une case vide.", "The chosen sound ({a}) belongs to an empty cell.",
     "L'audio scelto ({a}) corrisponde a un riquadro vuoto.", "El sonido elegido ({a}) corresponde a una casilla vacía."),
    ("Choisis le son d'une vidéo ajoutée, ou « toutes (mélange) ».", "Choose the sound of an added video, or “all (mixed)”.",
     "Scegli l'audio di un video aggiunto, oppure «tutti (mix)».",
     "Elige el sonido de un vídeo añadido, o «todos (mezcla)»."),
    # ---- organisation en espaces (menu principal et sous-onglets)
    ("Créer", "Create", "Crea", "Crear"),
    ("Mes fichiers", "My files", "I miei file", "Mis archivos"),
    ("Écran partagé", "Split screen", "Schermo diviso", "Pantalla dividida"),
    ("Remplacer la voix", "Replace the voice", "Sostituisci la voce", "Sustituir la voz"),
    ("Extraire l'audio", "Extract audio", "Estrai l'audio", "Extraer el audio"),
    ("Vidéo → Short", "Video → Short", "Video → Short", "Vídeo → Short"),
    ("Voix off, musiques, mixage et nettoyage du son. Tout ce que tu crées ici se retrouve dans « Mes fichiers ».",
     "Voice-overs, music, mixing and sound clean-up. Everything you create here shows up in “My files”.",
     "Voci fuori campo, musiche, mixaggio e pulizia del suono. Tutto ciò che crei qui si ritrova in «I miei file».",
     "Voces en off, música, mezcla y limpieza del sonido. Todo lo que crees aquí aparece en «Mis archivos»."),
    # ---- Mes fichiers
    ("Tout ce que tu crées dans FilCutPush, du plus récent au plus ancien. Les fichiers sont rangés dans {path}.",
     "Everything you create in FilCutPush, newest first. The files are stored in {path}.",
     "Tutto ciò che crei in FilCutPush, dal più recente al più vecchio. I file sono salvati in {path}.",
     "Todo lo que creas en FilCutPush, del más reciente al más antiguo. Los archivos se guardan en {path}."),
    ("Trouve un fichier", "Find a file", "Trova un file", "Encuentra un archivo"),
    ("Type", "Type", "Tipo", "Tipo"),
    ("tous les types", "all types", "tutti i tipi", "todos los tipos"),
    ("vidéos", "videos", "video", "vídeos"),
    ("sons", "sounds", "suoni", "sonidos"),
    ("images", "images", "immagini", "imágenes"),
    ("sous-titres et textes", "subtitles and texts", "sottotitoli e testi", "subtítulos y textos"),
    ("Dossier", "Folder", "Cartella", "Carpeta"),
    ("tous les dossiers", "all folders", "tutte le cartelle", "todas las carpetas"),
    ("Rechercher dans le nom", "Search in the name", "Cerca nel nome", "Buscar en el nombre"),
    ("nom du fichier…", "file name…", "nome del file…", "nombre del archivo…"),
    ("Ouvrir le dossier des sorties", "Open the output folder", "Apri la cartella delle uscite",
     "Abrir la carpeta de salidas"),
    ("Ouvrir son dossier", "Open its folder", "Apri la sua cartella", "Abrir su carpeta"),
    ("Ajouter à la médiathèque du Montage", "Add to the Editor media library", "Aggiungi alla mediateca del Montaggio",
     "Añadir a la mediateca de Edición"),
    ("Aucun fichier pour l'instant : ce que tu crées dans FilCutPush apparaîtra ici.",
     "No files yet: what you create in FilCutPush will appear here.",
     "Ancora nessun file: ciò che crei in FilCutPush apparirà qui.",
     "Todavía no hay archivos: lo que crees en FilCutPush aparecerá aquí."),
    ("Aucun fichier ne correspond à ces filtres.", "No file matches these filters.",
     "Nessun file corrisponde a questi filtri.", "Ningún archivo coincide con estos filtros."),
    ("{n} fichier(s) sur {total}", "{n} file(s) out of {total}", "{n} file su {total}", "{n} archivo(s) de {total}"),
    ("les {n} plus récents sont listés", "the {n} most recent are listed", "sono elencati i {n} più recenti",
     "se muestran los {n} más recientes"),
    ("Ce fichier n'existe plus.", "This file no longer exists.", "Questo file non esiste più.",
     "Este archivo ya no existe."),
    ("Choisis un fichier dans la liste.", "Choose a file from the list.", "Scegli un file dall'elenco.",
     "Elige un archivo de la lista."),
    ("✅ Ajouté à la médiathèque (onglet Montage).", "✅ Added to the media library (Editor tab).",
     "✅ Aggiunto alla mediateca (scheda Montaggio).", "✅ Añadido a la mediateca (pestaña Edición)."),
    # ---- Accueil
    ("Accueil", "Home", "Home", "Inicio"),
    ("Que veux-tu faire ?", "What do you want to do?", "Cosa vuoi fare?", "¿Qué quieres hacer?"),
    ("Choisis une activité : FilCutPush ouvre le bon outil.", "Pick an activity: FilCutPush opens the right tool.",
     "Scegli un'attività: FilCutPush apre lo strumento giusto.", "Elige una actividad: FilCutPush abre la herramienta adecuada."),
    ("Faire un Short viral", "Make a viral Short", "Crea uno Short virale", "Hacer un Short viral"),
    ("Format 9:16, sous-titres karaoké, silences coupés et zooms, en un clic.",
     "9:16 format, karaoke subtitles, silences removed and zooms, in one click.",
     "Formato 9:16, sottotitoli karaoke, silenzi tagliati e zoom, in un clic.",
     "Formato 9:16, subtítulos karaoke, silencios cortados y zooms, en un clic."),
    ("Monter une vidéo", "Edit a video", "Monta un video", "Montar un vídeo"),
    ("Importe tes vidéos et images, place-les sur la timeline, ajoute textes et musique.",
     "Import your videos and images, put them on the timeline, add text and music.",
     "Importa i tuoi video e immagini, mettili sulla timeline, aggiungi testi e musica.",
     "Importa tus vídeos e imágenes, colócalos en la línea de tiempo, añade textos y música."),
    ("Créer une voix off", "Create a voice-over", "Crea una voce fuori campo", "Crear una voz en off"),
    ("Écris le texte, choisis une voix (ou la tienne) : voix et sous-titres en une fois.",
     "Write the text, pick a voice (or your own): voice and subtitles in one go.",
     "Scrivi il testo, scegli una voce (o la tua): voce e sottotitoli in un colpo solo.",
     "Escribe el texto, elige una voz (o la tuya): voz y subtítulos de una vez."),
    ("Écran, micro et webcam, avec zoom automatique sur les clics.",
     "Screen, microphone and webcam, with automatic zoom on clicks.",
     "Schermo, microfono e webcam, con zoom automatico sui clic.",
     "Pantalla, micrófono y webcam, con zoom automático en los clics."),
    ("Travailler une musique", "Work on music", "Lavora su una musica", "Trabajar una música"),
    ("Enchaîne, coupe, superpose tes morceaux ou mixe-les comme un DJ.",
     "Chain, cut, layer your tracks or mix them like a DJ.",
     "Concatena, taglia, sovrapponi i tuoi brani o mixali come un DJ.",
     "Encadena, corta, superpón tus pistas o mézclalas como un DJ."),
    ("Doubler une vidéo", "Dub a video", "Doppia un video", "Doblar un vídeo"),
    ("Créer une scène animée", "Create an animated scene", "Crea una scena animata", "Crear una escena animada"),
    ("Titre animé, écran final « S'abonner », avant / après, chiffres clés…",
     "Animated title, “Subscribe” end screen, before / after, key figures…",
     "Titolo animato, schermata finale «Iscriviti», prima / dopo, numeri chiave…",
     "Título animado, pantalla final «Suscribirse», antes / después, cifras clave…"),
    ("Faire un classement", "Make a ranking", "Crea una classifica", "Hacer una clasificación"),
    ("Un Short « Top N » : la liste se remplit clip après clip.",
     "A “Top N” Short: the list fills up clip after clip.",
     "Uno Short «Top N»: la lista si riempie clip dopo clip.",
     "Un Short «Top N»: la lista se llena clip tras clip."),
    ("Dernières créations", "Latest creations", "Ultime creazioni", "Últimas creaciones"),
    ("Aucun fichier pour l’instant : tes créations apparaîtront ici.",
     "No files yet: your creations will appear here.",
     "Ancora nessun file: le tue creazioni appariranno qui.",
     "Todavía no hay archivos: tus creaciones aparecerán aquí."),
    ("Tout voir dans « Mes fichiers »", "See everything in “My files”", "Vedi tutto in «I miei file»",
     "Ver todo en «Mis archivos»"),
    # ---- Doublage : séparation voix / fond (core/separation.py)
    ("Doublage", "Dubbing", "Doppiaggio", "Doblaje"),
    ("Doubler une vidéo : sépare la voix d'origine du fond (musique, ambiance), récupère le texte, fais-le lire par "
     "une nouvelle voix, puis pose-la sur le fond.",
     "Dub a video: separate the original voice from the background (music, ambience), get the text, have it read by "
     "a new voice, then lay it over the background.",
     "Doppia un video: separa la voce originale dallo sfondo (musica, ambiente), recupera il testo, fallo leggere da "
     "una nuova voce, poi posala sullo sfondo.",
     "Dobla un vídeo: separa la voz original del fondo (música, ambiente), recupera el texto, haz que lo lea una voz "
     "nueva y colócala sobre el fondo."),
    ("Sépare la voix du fond, puis pose une nouvelle voix sur la musique et l'ambiance.",
     "Separate the voice from the background, then lay a new voice over the music and ambience.",
     "Separa la voce dallo sfondo, poi posa una nuova voce sulla musica e sull'ambiente.",
     "Separa la voz del fondo y coloca una voz nueva sobre la música y el ambiente."),
    ("Séparer la voix et le fond", "Separate voice and background", "Separa voce e sfondo", "Separar voz y fondo"),
    ("Demucs, sur ton PC", "Demucs, on your PC", "Demucs, sul tuo PC", "Demucs, en tu PC"),
    ("Installer la séparation (une seule fois)", "Install separation (only once)", "Installa la separazione (una volta sola)",
     "Instalar la separación (una sola vez)"),
    ("Vidéo ou audio", "Video or audio", "Video o audio", "Vídeo o audio"),
    ("Voix seule", "Voice only", "Solo voce", "Solo la voz"),
    ("Fond seul (sans la voix)", "Background only (no voice)", "Solo sfondo (senza voce)", "Solo el fondo (sin la voz)"),
    ("Vidéo sans la voix", "Video without the voice", "Video senza la voce", "Vídeo sin la voz"),
    ("Utiliser le fond comme musique du projet", "Use the background as the project's music",
     "Usa lo sfondo come musica del progetto", "Usar el fondo como música del proyecto"),
    ("Langue de la voix d'origine", "Language of the original voice", "Lingua della voce originale",
     "Idioma de la voz original"),
    ("Transcrire la voix", "Transcribe the voice", "Trascrivi la voce", "Transcribir la voz"),
    ("Texte de la voix (corrige-le ou traduis-le)", "Text of the voice (correct or translate it)",
     "Testo della voce (correggilo o traducilo)", "Texto de la voz (corrígelo o tradúcelo)"),
    ("Envoyer le texte dans Voix off", "Send the text to Voice-over", "Invia il testo a Voce fuori campo",
     "Enviar el texto a Voz en off"),
    ("Poser la nouvelle voix", "Lay down the new voice", "Posa la nuova voce", "Colocar la voz nueva"),
    ("sur le fond ou sur le son d'origine", "over the background or the original sound",
     "sullo sfondo o sul suono originale", "sobre el fondo o sobre el sonido original"),
    ("Clip vidéo (rempli après la séparation)", "Video clip (filled in after separation)",
     "Clip video (compilata dopo la separazione)", "Clip de vídeo (se rellena tras la separación)"),
    ("Garder le fond sans la voix d'origine", "Keep the background without the original voice",
     "Tieni lo sfondo senza la voce originale", "Conservar el fondo sin la voz original"),
    ("après l'étape 1 ; décoché : le son d'origine est gardé au volume choisi",
     "after step 1; unticked: the original sound is kept at the chosen volume",
     "dopo il passaggio 1; non spuntato: il suono originale resta al volume scelto",
     "tras el paso 1; sin marcar: se conserva el sonido original al volumen elegido"),
    ("Volume du fond ou du son d'origine", "Volume of the background or original sound",
     "Volume dello sfondo o del suono originale", "Volumen del fondo o del sonido original"),
    ("Sépare d'abord la voix et le fond (étape 1), ou décoche « Garder le fond sans la voix d'origine ».",
     "First separate the voice and background (step 1), or untick “Keep the background without the original voice”.",
     "Separa prima la voce e lo sfondo (passaggio 1), oppure togli la spunta a «Tieni lo sfondo senza la voce "
     "originale».",
     "Separa primero la voz y el fondo (paso 1), o desmarca «Conservar el fondo sin la voz original»."),
    ("Ajoute la vidéo et la nouvelle voix (ou génère-en une dans Audio → Voix off).",
     "Add the video and the new voice (or generate one in Audio → Voice-over).",
     "Aggiungi il video e la nuova voce (o generane una in Audio → Voce fuori campo).",
     "Añade el vídeo y la voz nueva (o genera una en Audio → Voz en off)."),
    ("Le fond séparé n'a pas la même durée que la vidéo : vérifie que c'est bien la même vidéo.",
     "The separated background is not the same length as the video: check that it is the same video.",
     "Lo sfondo separato non ha la stessa durata del video: verifica che sia proprio lo stesso video.",
     "El fondo separado no dura lo mismo que el vídeo: comprueba que sea el mismo vídeo."),
    ("Séparation voix / fond installée (Demucs, sur ton PC).", "Voice / background separation installed (Demucs, on your PC).",
     "Separazione voce / sfondo installata (Demucs, sul tuo PC).", "Separación voz / fondo instalada (Demucs, en tu PC)."),
    ("Installation de la séparation (quelques minutes)", "Installing separation (a few minutes)",
     "Installazione della separazione (qualche minuto)", "Instalando la separación (unos minutos)"),
    ("Séparation voix / fond installée.", "Voice / background separation installed.",
     "Separazione voce / sfondo installata.", "Separación voz / fondo instalada."),
    # ---- séparation en 3 pistes (voix, musique, ambiance)
    ("Voix + fond (2 pistes)", "Voice + background (2 tracks)", "Voce + sfondo (2 tracce)",
     "Voz + fondo (2 pistas)"),
    ("Voix + musique + ambiance (3 pistes)", "Voice + music + ambience (3 tracks)",
     "Voce + musica + ambiente (3 tracce)", "Voz + música + ambiente (3 pistas)"),
    ("Ambiance et bruitages", "Ambience and sound effects", "Ambiente ed effetti sonori", "Ambiente y efectos"),
    ("Séparer en", "Split into", "Separa in", "Separar en"),
    ("3 pistes : la musique est séparée des bruits et de l'ambiance (son de film, vlog, reportage) ; le chant "
     "d'une chanson reste dans la musique. 4 pistes : sépare aussi le chant des instruments (clip, vidéo sur une "
     "chanson).",
     "3 tracks: the music is split from the noises and ambience (film sound, vlog, report); the singing of a song "
     "stays in the music. 4 tracks: also splits the singing from the instruments (music video, video set to a song).",
     "3 tracce: la musica viene separata da rumori e ambiente (audio di film, vlog, reportage); il canto di una "
     "canzone resta nella musica. 4 tracce: separa anche il canto dagli strumenti (videoclip, video su una canzone).",
     "3 pistas: la música se separa de los ruidos y el ambiente (sonido de película, vlog, reportaje); el canto de "
     "una canción se queda en la música. 4 pistas: separa también el canto de los instrumentos (videoclip, vídeo "
     "con una canción)."),
    ("Voix + chant + instruments + ambiance (4 pistes)", "Voice + singing + instruments + ambience (4 tracks)",
     "Voce + canto + strumenti + ambiente (4 tracce)", "Voz + canto + instrumentos + ambiente (4 pistas)"),
    ("Chant", "Singing", "Canto", "Canto"),
    ("Chant seul", "Singing only", "Solo canto", "Solo canto"),
    ("Instruments seuls", "Instruments only", "Solo strumenti", "Solo instrumentos"),
    ("Séparation de la voix, du chant, des instruments et de l'ambiance",
     "Separating voice, singing, instruments and ambience", "Separazione di voce, canto, strumenti e ambiente",
     "Separando voz, canto, instrumentos y ambiente"),
    ("Voix, chant, instruments et ambiance séparés en {s} s ({device}).",
     "Voice, singing, instruments and ambience separated in {s} s ({device}).",
     "Voce, canto, strumenti e ambiente separati in {s} s ({device}).",
     "Voz, canto, instrumentos y ambiente separados en {s} s ({device})."),
    ("Enlever de la vidéo", "Remove from the video", "Togli dal video", "Quitar del vídeo"),
    ("Coche ce que tu veux retirer. Exemple en 3 pistes : Musique → la vidéo garde la voix et l'ambiance.",
     "Tick what you want to remove. Example with 3 tracks: Music → the video keeps the voice and the ambience.",
     "Seleziona ciò che vuoi togliere. Esempio con 3 tracce: Musica → il video mantiene voce e ambiente.",
     "Marca lo que quieres quitar. Ejemplo con 3 pistas: Música → el vídeo conserva la voz y el ambiente."),
    ("Vidéo après séparation", "Video after separation", "Video dopo la separazione", "Vídeo tras la separación"),
    ("Son après séparation", "Sound after separation", "Audio dopo la separazione", "Sonido tras la separación"),
    ("Refaire la vidéo avec ce choix", "Remake the video with this choice", "Rifai il video con questa scelta",
     "Rehacer el vídeo con esta elección"),
    ("Chaque piste séparée", "Each separated track", "Ogni traccia separata", "Cada pista separada"),
    ("Enlevé", "Removed", "Tolto", "Quitado"),
    ("Reste", "Remaining", "Resta", "Queda"),
    ("Niveau de chaque piste : {list}", "Level of each track: {list}", "Livello di ogni traccia: {list}",
     "Nivel de cada pista: {list}"),
    ("Presque rien dans ce fichier pour : {parts}.", "Almost nothing in this file for: {parts}.",
     "Quasi niente in questo file per: {parts}.", "Casi nada en este archivo para: {parts}."),
    ("Il ne reste presque plus de son ({db} dB) : ce fichier ne contenait presque que ce que tu as enlevé.",
     "Almost no sound is left ({db} dB): this file contained almost only what you removed.",
     "Non resta quasi più audio ({db} dB): questo file conteneva quasi solo ciò che hai tolto.",
     "Casi no queda sonido ({db} dB): este archivo contenía casi solo lo que has quitado."),
    ("Ce fichier est déjà le résultat d'une séparation : pour un meilleur résultat, repars de la vidéo d'origine.",
     "This file is already the result of a separation: for a better result, start again from the original video.",
     "Questo file è già il risultato di una separazione: per un risultato migliore, riparti dal video originale.",
     "Este archivo ya es el resultado de una separación: para un mejor resultado, parte del vídeo original."),
    ("Coche au moins une piste à enlever.", "Tick at least one track to remove.",
     "Seleziona almeno una traccia da togliere.", "Marca al menos una pista para quitar."),
    ("Il ne resterait aucun son : décoche au moins une piste à enlever.",
     "No sound would be left: untick at least one track to remove.",
     "Non resterebbe alcun audio: deseleziona almeno una traccia da togliere.",
     "No quedaría ningún sonido: desmarca al menos una pista para quitar."),
    ("Vidéo refaite.", "Video remade.", "Video rifatto.", "Vídeo rehecho."),
    ("Garder dans la vidéo", "Keep in the video", "Mantieni nel video", "Conservar en el vídeo"),
    ("Meilleure qualité (3 fois plus lent)", "Best quality (3 times slower)", "Qualità migliore (3 volte più lento)",
     "Mejor calidad (3 veces más lento)"),
    ("Séparer", "Split", "Separa", "Separar"),
    ("Musique seule", "Music only", "Solo musica", "Solo música"),
    ("Vidéo avec les pistes gardées", "Video with the kept tracks", "Video con le tracce mantenute",
     "Vídeo con las pistas conservadas"),
    ("Refaire la vidéo avec les pistes cochées", "Remake the video with the ticked tracks",
     "Rifai il video con le tracce selezionate", "Rehacer el vídeo con las pistas marcadas"),
    ("Gardé : {parts}.", "Kept: {parts}.", "Mantenuto: {parts}.", "Conservado: {parts}."),
    ("Téléchargement du modèle 3 pistes ({mb} Mo, une seule fois)",
     "Downloading the 3-track model ({mb} MB, only once)", "Download del modello a 3 tracce ({mb} MB, una sola volta)",
     "Descargando el modelo de 3 pistas ({mb} MB, una sola vez)"),
    ("Séparation de la voix, de la musique et de l'ambiance", "Separating voice, music and ambience",
     "Separazione di voce, musica e ambiente", "Separando voz, música y ambiente"),
    ("Voix, musique et ambiance séparées en {s} s ({device}).", "Voice, music and ambience separated in {s} s ({device}).",
     "Voce, musica e ambiente separati in {s} s ({device}).", "Voz, música y ambiente separados en {s} s ({device})."),
    ("Ces pistes ne viennent pas de la dernière séparation : relance « Séparer ».",
     "These tracks don't come from the last separation: run “Split” again.",
     "Queste tracce non vengono dall'ultima separazione: rilancia «Separa».",
     "Estas pistas no vienen de la última separación: vuelve a pulsar «Separar»."),
    ("Téléchargement du modèle de séparation impossible : {err}", "Could not download the separation model: {err}",
     "Impossibile scaricare il modello di separazione: {err}", "No se pudo descargar el modelo de separación: {err}"),
    ("Le modèle de séparation téléchargé est abîmé ou modifié (empreinte différente) : il a été effacé. "
     "Réessaie plus tard.",
     "The downloaded separation model is damaged or modified (fingerprint mismatch): it was deleted. Try again later.",
     "Il modello di separazione scaricato è danneggiato o modificato (impronta diversa): è stato eliminato. "
     "Riprova più tardi.",
     "El modelo de separación descargado está dañado o modificado (huella distinta): se ha borrado. "
     "Vuelve a intentarlo más tarde."),
    ("Garde au moins une piste.", "Keep at least one track.", "Mantieni almeno una traccia.",
     "Conserva al menos una pista."),
    ("Décoche au moins une piste : sinon le résultat serait identique à l'original.",
     "Untick at least one track: otherwise the result would be identical to the original.",
     "Deseleziona almeno una traccia: altrimenti il risultato sarebbe identico all'originale.",
     "Desmarca al menos una pista: si no, el resultado sería idéntico al original."),
    ("Ajoute une vidéo ou un fichier audio.", "Add a video or an audio file.", "Aggiungi un video o un file audio.",
     "Añade un vídeo o un archivo de audio."),
    ("Séparation de la voix et du fond", "Separating voice and background", "Separazione di voce e sfondo",
     "Separando la voz y el fondo"),
    ("Voix et fond séparés en {s} s ({device}).", "Voice and background separated in {s} s ({device}).",
     "Voce e sfondo separati in {s} s ({device}).", "Voz y fondo separados en {s} s ({device})."),
    ("Sépare d'abord la voix et le fond (étape 1).", "First separate the voice and background (step 1).",
     "Separa prima la voce e lo sfondo (passaggio 1).", "Separa primero la voz y el fondo (paso 1)."),
    ("Écris ou transcris d'abord le texte.", "Write or transcribe the text first.", "Scrivi o trascrivi prima il testo.",
     "Escribe o transcribe primero el texto."),
    ("Texte envoyé dans Voix off : choisis une voix et génère, puis reviens ici pour l'étape 2.",
     "Text sent to Voice-over: pick a voice and generate, then come back here for step 2.",
     "Testo inviato a Voce fuori campo: scegli una voce e genera, poi torna qui per il passaggio 2.",
     "Texto enviado a Voz en off: elige una voz y genera, luego vuelve aquí para el paso 2."),
    ("La séparation voix / fond n'est pas encore installée : clique sur « Installer la séparation » ({size} à "
     "télécharger, une seule fois).",
     "Voice / background separation is not installed yet: click “Install separation” ({size} to download, only "
     "once).",
     "La separazione voce / sfondo non è ancora installata: clicca su «Installa la separazione» ({size} da "
     "scaricare, una volta sola).",
     "La separación voz / fondo aún no está instalada: haz clic en «Instalar la separación» ({size} para descargar, "
     "una sola vez)."),
    ("Installation de la séparation impossible : {err}", "Separation could not be installed: {err}",
     "Impossibile installare la separazione: {err}", "No se pudo instalar la separación: {err}"),
    ("Ce fichier n'a pas de son : il n'y a rien à séparer.", "This file has no sound: there is nothing to separate.",
     "Questo file non ha audio: non c'è niente da separare.", "Este archivo no tiene sonido: no hay nada que separar."),
    ("La séparation a échoué : {err}", "Separation failed: {err}", "La separazione non è riuscita: {err}",
     "La separación ha fallado: {err}"),
    # ---- Fond vert et détourage (core/keying.py)
    ("Fond vert et détourage", "Green screen and cut-out", "Green screen e scontorno", "Croma y recorte"),
    ("Retire le fond d'une vidéo ou d'une photo : fond vert (ou bleu), ou détourage IA sans fond vert pour les "
     "personnes. Remplace-le par une couleur, une image, une vidéo, un flou, ou laisse-le transparent pour en faire un "
     "calque du Montage.",
     "Remove the background of a video or photo: green (or blue) screen, or AI cut-out without a green screen for "
     "people. Replace it with a colour, an image, a video, a blur, or leave it transparent to use it as an Editor "
     "layer.",
     "Togli lo sfondo di un video o di una foto: green screen (o blu), oppure scontorno IA senza green screen per le "
     "persone. Sostituiscilo con un colore, un'immagine, un video, una sfocatura, o lascialo trasparente per farne un "
     "livello del Montaggio.",
     "Quita el fondo de un vídeo o de una foto: croma verde (o azul), o recorte IA sin croma para personas. "
     "Sustitúyelo por un color, una imagen, un vídeo, un desenfoque, o déjalo transparente para usarlo como capa de "
     "Edición."),
    ("Ta vidéo ou ta photo", "Your video or photo", "Il tuo video o la tua foto", "Tu vídeo o tu foto"),
    ("Comment trouver le sujet ?", "How to find the subject?", "Come trovare il soggetto?", "¿Cómo encontrar al sujeto?"),
    ("fond vert", "green screen", "green screen", "croma verde"),
    ("fond bleu", "blue screen", "blue screen", "croma azul"),
    ("couleur choisie", "chosen colour", "colore scelto", "color elegido"),
    ("détourage IA", "AI cut-out", "scontorno IA", "recorte IA"),
    ("détourage IA : sans fond vert, pour les personnes (sur ton PC)",
     "AI cut-out: no green screen, for people (on your PC)",
     "scontorno IA: senza green screen, per le persone (sul tuo PC)",
     "recorte IA: sin croma, para personas (en tu PC)"),
    ("Détourage IA prêt (MODNet, sur ton PC).", "AI cut-out ready (MODNet, on your PC).",
     "Scontorno IA pronto (MODNet, sul tuo PC).", "Recorte IA listo (MODNet, en tu PC)."),
    ("Détourage IA prêt (MODNet, sur ton PC) : le modèle ({mb} Mo) se télécharge au premier détourage, une seule fois.",
     "AI cut-out ready (MODNet, on your PC): the model ({mb} MB) downloads on the first cut-out, only once.",
     "Scontorno IA pronto (MODNet, sul tuo PC): il modello ({mb} MB) si scarica al primo scontorno, una sola volta.",
     "Recorte IA listo (MODNet, en tu PC): el modelo ({mb} MB) se descarga en el primer recorte, una sola vez."),
    ("Le détourage IA a besoin d'ONNX Runtime : ferme FilCutPush Pro puis relance-le, il s'installe tout seul.",
     "AI cut-out needs ONNX Runtime: close FilCutPush Pro and start it again, it installs itself.",
     "Lo scontorno IA ha bisogno di ONNX Runtime: chiudi FilCutPush Pro e riaprilo, si installa da solo.",
     "El recorte IA necesita ONNX Runtime: cierra FilCutPush Pro y vuelve a abrirlo, se instala solo."),
    ("Le détourage IA des miniatures a besoin d'ONNX Runtime. Dans le dossier de l'application, lance : {cmd}",
     "Thumbnail AI cut-out needs ONNX Runtime. In the application folder, run: {cmd}",
     "Lo scontorno IA delle miniature ha bisogno di ONNX Runtime. Nella cartella dell'applicazione, esegui: {cmd}",
     "El recorte IA de las miniaturas necesita ONNX Runtime. En la carpeta de la aplicación, ejecuta: {cmd}"),
    ("Téléchargement du modèle de détourage impossible ({mb} Mo, une seule fois) : vérifie la connexion Internet. Détail : {err}",
     "Cannot download the cut-out model ({mb} MB, only once): check the Internet connection. Detail: {err}",
     "Impossibile scaricare il modello di scontorno ({mb} MB, una sola volta): controlla la connessione Internet. Dettaglio: {err}",
     "No se puede descargar el modelo de recorte ({mb} MB, una sola vez): comprueba la conexión a Internet. Detalle: {err}"),
    ("Le modèle de détourage téléchargé est invalide (empreinte différente).",
     "The downloaded cut-out model is invalid (different fingerprint).",
     "Il modello di scontorno scaricato non è valido (impronta diversa).",
     "El modelo de recorte descargado no es válido (huella distinta)."),
    ("Couleur du fond à retirer", "Background colour to remove", "Colore dello sfondo da togliere",
     "Color del fondo que se quita"),
    ("Tolérance de couleur", "Colour tolerance", "Tolleranza del colore", "Tolerancia de color"),
    ("plus haut = retire aussi les teintes proches (ombres, reflets)",
     "higher = also removes similar shades (shadows, reflections)",
     "più alto = toglie anche le tinte vicine (ombre, riflessi)",
     "más alto = quita también los tonos parecidos (sombras, reflejos)"),
    ("Adoucir les bords", "Soften edges", "Ammorbidisci i bordi", "Suavizar los bordes"),
    ("Retirer le reflet vert sur les bords", "Remove the green spill on the edges", "Togli il riflesso verde sui bordi",
     "Quitar el reflejo verde de los bordes"),
    ("Installer le détourage IA (une seule fois)", "Install AI cut-out (only once)", "Installa lo scontorno IA (una volta sola)",
     "Instalar el recorte IA (una sola vez)"),
    ("Nouveau fond", "New background", "Nuovo sfondo", "Nuevo fondo"),
    ("transparent", "transparent", "trasparente", "transparente"),
    ("image ou vidéo", "image or video", "immagine o video", "imagen o vídeo"),
    ("transparent : WebM (vidéo) ou PNG (photo), à utiliser comme calque · flou : détourage IA seulement",
     "transparent: WebM (video) or PNG (photo), to use as a layer · blur: AI cut-out only",
     "trasparente: WebM (video) o PNG (foto), da usare come livello · sfocato: solo scontorno IA",
     "transparente: WebM (vídeo) o PNG (foto), para usar como capa · desenfoque: solo recorte IA"),
    ("Couleur du nouveau fond", "New background colour", "Colore del nuovo sfondo", "Color del nuevo fondo"),
    ("Image ou vidéo du nouveau fond", "Image or video for the new background", "Immagine o video del nuovo sfondo",
     "Imagen o vídeo del nuevo fondo"),
    ("Aperçu et résultat", "Preview and result", "Anteprima e risultato", "Vista previa y resultado"),
    ("Aperçu (damier = transparent)", "Preview (checkerboard = transparent)", "Anteprima (scacchiera = trasparente)",
     "Vista previa (damero = transparente)"),
    ("Retirer le fond", "Remove the background", "Togli lo sfondo", "Quitar el fondo"),
    ("Retrait du fond", "Removing the background", "Rimozione dello sfondo", "Quitando el fondo"),
    ("Fond retiré en {s} s.", "Background removed in {s} s.", "Sfondo tolto in {s} s.", "Fondo quitado en {s} s."),
    ("Fond transparent : ajoute le fichier à la médiathèque, puis utilise-le comme calque (Montage → ② Calques et "
     "effets).",
     "Transparent background: add the file to the media library, then use it as a layer (Editor → ② Layers and "
     "effects).",
     "Sfondo trasparente: aggiungi il file alla mediateca, poi usalo come livello (Montaggio → ② Livelli ed effetti).",
     "Fondo transparente: añade el archivo a la mediateca y úsalo como capa (Edición → ② Capas y efectos)."),
    ("Détourage IA installé (RobustVideoMatting, sur ton PC).", "AI cut-out installed (RobustVideoMatting, on your PC).",
     "Scontorno IA installato (RobustVideoMatting, sul tuo PC).", "Recorte IA instalado (RobustVideoMatting, en tu PC)."),
    ("Installation du détourage IA (quelques minutes)", "Installing AI cut-out (a few minutes)",
     "Installazione dello scontorno IA (qualche minuto)", "Instalando el recorte IA (unos minutos)"),
    ("Détourage IA installé.", "AI cut-out installed.", "Scontorno IA installato.", "Recorte IA instalado."),
    ("Le détourage IA n'est pas encore installé : clique sur « Installer le détourage IA » ({size} à télécharger, une "
     "seule fois, puis ≈ 15 Mo au premier détourage).",
     "AI cut-out is not installed yet: click “Install AI cut-out” ({size} to download, only once, then ≈ 15 MB on "
     "the first cut-out).",
     "Lo scontorno IA non è ancora installato: clicca su «Installa lo scontorno IA» ({size} da scaricare, una volta "
     "sola, poi ≈ 15 MB al primo scontorno).",
     "El recorte IA aún no está instalado: haz clic en «Instalar el recorte IA» ({size} para descargar, una sola vez, "
     "y luego ≈ 15 MB en el primer recorte)."),
    ("Installation du détourage IA impossible : {err}", "AI cut-out could not be installed: {err}",
     "Impossibile installare lo scontorno IA: {err}", "No se pudo instalar el recorte IA: {err}"),
    ("Couleur invalide : {c}", "Invalid colour: {c}", "Colore non valido: {c}", "Color no válido: {c}"),
    ("Choisis l'image ou la vidéo du nouveau fond.", "Choose the image or video for the new background.",
     "Scegli l'immagine o il video del nuovo sfondo.", "Elige la imagen o el vídeo del nuevo fondo."),
    ("Le nouveau fond doit être une image ou une vidéo.", "The new background must be an image or a video.",
     "Il nuovo sfondo deve essere un'immagine o un video.", "El nuevo fondo debe ser una imagen o un vídeo."),
    ("Méthode inconnue : {m}", "Unknown method: {m}", "Metodo sconosciuto: {m}", "Método desconocido: {m}"),
    ("Fond inconnu : {b}", "Unknown background: {b}", "Sfondo sconosciuto: {b}", "Fondo desconocido: {b}"),
    ("Le fond flou garde l'image d'origine : il ne marche qu'avec le détourage IA (avec un fond vert, le flou "
     "resterait vert).",
     "The blurred background keeps the original picture: it only works with AI cut-out (with a green screen, the "
     "blur would stay green).",
     "Lo sfondo sfocato tiene l'immagine originale: funziona solo con lo scontorno IA (con un green screen, la "
     "sfocatura resterebbe verde).",
     "El fondo desenfocado conserva la imagen original: solo funciona con el recorte IA (con un croma, el desenfoque "
     "seguiría verde)."),
    ("Le détourage IA a échoué : {err}", "AI cut-out failed: {err}", "Lo scontorno IA non è riuscito: {err}",
     "El recorte IA ha fallado: {err}"),
    # ---- Fonctions façon CapCut : sous-titres animés, suivi du visage, images clés, filtres LUT
    ("Animation des sous-titres", "Subtitle animation", "Animazione dei sottotitoli", "Animación de los subtítulos"),
    ("pop : le mot prononcé grossit · mot par mot : un seul mot à l'écran, en grand",
     "pop: the spoken word grows · word by word: a single big word on screen",
     "pop: la parola pronunciata si ingrandisce · parola per parola: una sola parola grande sullo schermo",
     "pop: la palabra pronunciada crece · palabra a palabra: una sola palabra grande en pantalla"),
    ("pop", "pop", "pop", "pop"),
    ("glissement", "slide", "scivolamento", "deslizamiento"),
    ("machine à écrire", "typewriter", "macchina da scrivere", "máquina de escribir"),
    ("mot par mot", "word by word", "parola per parola", "palabra a palabra"),
    ("suivre le visage", "follow the face", "segui il volto", "seguir la cara"),
    ("🙂 {name} : aucun visage trouvé, cadrage au centre", "🙂 {name}: no face found, centred framing",
     "🙂 {name}: nessun volto trovato, inquadratura al centro", "🙂 {name}: ninguna cara encontrada, encuadre centrado"),
    ("🙂 {name} : cadrage qui suit le visage", "🙂 {name}: framing follows the face",
     "🙂 {name}: l'inquadratura segue il volto", "🙂 {name}: el encuadre sigue la cara"),
    ("Le suivi du visage a besoin d'OpenCV. Dans le dossier de l'application, lance : {cmd}",
     "Face tracking needs OpenCV. In the application folder, run: {cmd}",
     "Il tracciamento del volto richiede OpenCV. Nella cartella dell'applicazione, esegui: {cmd}",
     "El seguimiento de la cara necesita OpenCV. En la carpeta de la aplicación, ejecuta: {cmd}"),
    ("OpenCV est trop ancien : mets-le à jour ({cmd} -U).", "OpenCV is too old: update it ({cmd} -U).",
     "OpenCV è troppo vecchio: aggiornalo ({cmd} -U).", "OpenCV es demasiado antiguo: actualízalo ({cmd} -U)."),
    ("Le modèle de détection des visages téléchargé est invalide (empreinte différente).",
     "The downloaded face detection model is invalid (different fingerprint).",
     "Il modello di rilevamento dei volti scaricato non è valido (impronta diversa).",
     "El modelo de detección de caras descargado no es válido (huella diferente)."),
    ("images_clés", "keyframes", "fotogrammi_chiave", "fotogramas_clave"),
    ("Image clé illisible : « {part} ».", "Unreadable keyframe: “{part}”.",
     "Fotogramma chiave illeggibile: «{part}».", "Fotograma clave ilegible: «{part}»."),
    ("Image clé illisible : « {part} » (il faut au moins un temps, par exemple 2s).",
     "Unreadable keyframe: “{part}” (a time is required, for example 2s).",
     "Fotogramma chiave illeggibile: «{part}» (serve almeno un tempo, per esempio 2s).",
     "Fotograma clave ilegible: «{part}» (hace falta al menos un tiempo, por ejemplo 2s)."),
    ("Écris les images clés comme : 0s ×1 ; 2s @70,40 ×1.8 (temps, point visé en %, zoom), séparées par « ; ».",
     "Write keyframes like: 0s ×1 ; 2s @70,40 ×1.8 (time, target point in %, zoom), separated by “;”.",
     "Scrivi i fotogrammi chiave così: 0s ×1 ; 2s @70,40 ×1.8 (tempo, punto mirato in %, zoom), separati da «;».",
     "Escribe los fotogramas clave así: 0s ×1 ; 2s @70,40 ×1.8 (tiempo, punto en %, zoom), separados por «;»."),
    ("Filtre couleur (LUT)", "Colour filter (LUT)", "Filtro colore (LUT)", "Filtro de color (LUT)"),
    ("l'ambiance de toute la vidéo", "the mood of the whole video", "l'atmosfera di tutto il video",
     "el ambiente de todo el vídeo"),
    ("Filtre couleur", "Colour filter", "Filtro colore", "Filtro de color"),
    ("Ajoute tes fichiers .cube dans le dossier « luts » de ton dossier de travail",
     "Add your .cube files to the “luts” folder of your working folder",
     "Aggiungi i tuoi file .cube nella cartella «luts» della tua cartella di lavoro",
     "Añade tus archivos .cube a la carpeta «luts» de tu carpeta de trabajo"),
    ("🎨 Filtre couleur : {name}", "🎨 Colour filter: {name}", "🎨 Filtro colore: {name}", "🎨 Filtro de color: {name}"),
    ("teal et orange", "teal and orange", "verde acqua e arancio", "verde azulado y naranja"),
    ("film chaud", "warm film", "pellicola calda", "película cálida"),
    ("cinéma froid", "cold cinema", "cinema freddo", "cine frío"),
    ("noir et blanc contrasté", "high-contrast black and white", "bianco e nero contrastato",
     "blanco y negro contrastado"),
    ("délavé", "faded", "sbiadito", "desvaído"),
    ("couleurs éclatantes", "vivid colours", "colori brillanti", "colores intensos"),
    ("nuit américaine", "day for night", "notte americana", "noche americana"),
    ("Éditeur", "Editor", "Editor", "Editor"),
    ("Timeline, aperçu en temps réel, images clés à la souris", "Timeline, real-time preview, keyframes with the mouse",
     "Timeline, anteprima in tempo reale, fotogrammi chiave con il mouse",
     "Línea de tiempo, vista previa en tiempo real, fotogramas clave con el ratón"),
    ("populaires", "popular", "popolari", "populares"),
    ("visages", "faces", "volti", "caras"),
    ("gestes", "gestures", "gesti", "gestos"),
    ("cœurs", "hearts", "cuori", "corazones"),
    ("objets", "objects", "oggetti", "objetos"),
    ("symboles", "symbols", "simboli", "símbolos"),
    ("angle_°", "angle_°", "angolo_°", "ángulo_°"),
    ("Choisis une photo pour la base du sticker.", "Choose a photo as the base of the sticker.",
     "Scegli una foto come base dello sticker.", "Elige una foto como base del sticker."),
    ("Importe-la d'abord dans les médias.", "Import it into the media first.", "Importala prima nei media.",
     "Impórtala primero en los medios."),
    # ---- Édition pro, sans GPL (core/edition.py, core/ff.py)
    ("Édition pro : ce FFmpeg contient des composants GPL ({exe}). Indique un FFmpeg LGPL avec la variable "
     "MONTAGE_FFMPEG.",
     "Pro edition: this FFmpeg contains GPL components ({exe}). Point the MONTAGE_FFMPEG variable to an LGPL FFmpeg.",
     "Edizione pro: questo FFmpeg contiene componenti GPL ({exe}). Indica un FFmpeg LGPL con la variabile "
     "MONTAGE_FFMPEG.",
     "Edición pro: este FFmpeg contiene componentes GPL ({exe}). Indica un FFmpeg LGPL con la variable "
     "MONTAGE_FFMPEG."),
    ("Édition pro : cette commande utilise des composants GPL ({names}).",
     "Pro edition: this command uses GPL components ({names}).",
     "Edizione pro: questo comando usa componenti GPL ({names}).",
     "Edición pro: este comando usa componentes GPL ({names})."),
    ("Édition pro : aucun encodeur vidéo sans GPL ne fonctionne sur ce PC (carte graphique, encodeur de Windows ou "
     "OpenH264).",
     "Pro edition: no GPL-free video encoder works on this PC (graphics card, Windows encoder or OpenH264).",
     "Edizione pro: nessun encoder video senza GPL funziona su questo PC (scheda grafica, encoder di Windows o "
     "OpenH264).",
     "Edición pro: ningún codificador de vídeo sin GPL funciona en este PC (tarjeta gráfica, codificador de Windows "
     "u OpenH264)."),
    ("⚠ Encodeur de la carte graphique indisponible, nouvel essai avec le processeur",
     "⚠ Graphics card encoder unavailable, retrying with the processor",
     "⚠ Encoder della scheda grafica non disponibile, nuovo tentativo con il processore",
     "⚠ Codificador de la tarjeta gráfica no disponible, nuevo intento con el procesador"),
    ("Processeur", "Processor", "Processore", "Procesador"),
    # ---- Stabilisation (core/stabilize.py)
    ("Stabiliser", "Stabilise", "Stabilizza", "Estabilizar"),
    ("Pour une vidéo filmée à la main qui tremble : FilCutPush mesure les secousses de la caméra puis les lisse (vid.stab, "
     "sur ton PC).",
     "For a shaky hand-held video: FilCutPush measures the camera shake and then smooths it out (vid.stab, on your PC).",
     "Per un video girato a mano che trema: FilCutPush misura le scosse della videocamera e poi le leviga (vid.stab, sul "
     "tuo PC).",
     "Para un vídeo grabado a mano que tiembla: FilCutPush mide las sacudidas de la cámara y luego las suaviza (vid.stab, "
     "en tu PC)."),
    ("Vidéo tremblée", "Shaky video", "Video mosso", "Vídeo tembloroso"),
    ("Force", "Strength", "Intensità", "Intensidad"),
    ("forte", "strong", "forte", "fuerte"),
    ("forte : mouvement très lissé, comme sur un pied ; légère : garde le mouvement voulu de la caméra",
     "strong: very smooth movement, as if on a tripod; light: keeps the intended camera movement",
     "forte: movimento molto levigato, come su un treppiede; leggera: tiene il movimento voluto della videocamera",
     "fuerte: movimiento muy suavizado, como en un trípode; ligera: conserva el movimiento deseado de la cámara"),
    ("Bords", "Edges", "Bordi", "Bordes"),
    ("zoom (sans bords noirs)", "zoom (no black edges)", "zoom (senza bordi neri)", "zoom (sin bordes negros)"),
    ("bords noirs", "black edges", "bordi neri", "bordes negros"),
    ("zoom : léger agrandissement, jamais de bord noir", "zoom: slight enlargement, never a black edge",
     "zoom: leggero ingrandimento, mai un bordo nero", "zoom: ligera ampliación, nunca un borde negro"),
    ("Créer aussi une vidéo avant / après", "Also create a before / after video", "Crea anche un video prima / dopo",
     "Crear también un vídeo antes / después"),
    ("Stabiliser la vidéo", "Stabilise the video", "Stabilizza il video", "Estabilizar el vídeo"),
    ("Vidéo stabilisée", "Stabilised video", "Video stabilizzato", "Vídeo estabilizado"),
    ("Avant / après", "Before / after", "Prima / dopo", "Antes / después"),
    ("Stabilisation", "Stabilising", "Stabilizzazione", "Estabilizando"),
    ("Vidéo stabilisée en {s} s.", "Video stabilised in {s} s.", "Video stabilizzato in {s} s.",
     "Vídeo estabilizado en {s} s."),
    ("Force inconnue : {l}", "Unknown strength: {l}", "Intensità sconosciuta: {l}", "Intensidad desconocida: {l}"),
    ("Choix des bords inconnu : {e}", "Unknown edge option: {e}", "Scelta dei bordi sconosciuta: {e}",
     "Opción de bordes desconocida: {e}"),
    # ---- Timeline visuelle (core/timeline.py)
    ("Timeline visuelle", "Visual timeline", "Timeline visiva", "Línea de tiempo visual"),
    ("Ajoute des extraits à la timeline (étape ①) : ils apparaissent ici. Glisse-les pour changer l'ordre, tire "
     "leurs bords pour les raccourcir, clique pour placer le curseur.",
     "Add clips to the timeline (step ①): they appear here. Drag them to change the order, pull their edges to "
     "shorten them, click to place the playhead.",
     "Aggiungi clip alla timeline (passaggio ①): appaiono qui. Trascinale per cambiare l'ordine, tira i bordi per "
     "accorciarle, clicca per posizionare il cursore.",
     "Añade clips a la línea de tiempo (paso ①): aparecen aquí. Arrástralos para cambiar el orden, tira de sus "
     "bordes para acortarlos, haz clic para colocar el cursor."),
    ("Dézoomer (touche -)", "Zoom out (- key)", "Riduci lo zoom (tasto -)", "Alejar (tecla -)"),
    ("Zoomer (touche +)", "Zoom in (+ key)", "Aumenta lo zoom (tasto +)", "Acercar (tecla +)"),
    ("Toute la vidéo", "Whole video", "Tutto il video", "Todo el vídeo"),
    ("Couper l'extrait au curseur (touche S)", "Split the clip at the playhead (S key)",
     "Taglia la clip al cursore (tasto S)", "Cortar el clip en el cursor (tecla S)"),
    ("Dupliquer", "Duplicate", "Duplica", "Duplicar"),
    ("Dupliquer l'extrait choisi", "Duplicate the selected clip", "Duplica la clip scelta", "Duplicar el clip elegido"),
    ("Supprimer l'élément choisi (touche Suppr)", "Delete the selected item (Delete key)",
     "Elimina l'elemento scelto (tasto Canc)", "Eliminar el elemento elegido (tecla Supr)"),
    ("Glisse un extrait pour changer l'ordre · tire un bord pour raccourcir · clic = curseur et aperçu · flèches = "
     "déplacer le curseur · S = couper · Suppr = supprimer",
     "Drag a clip to change the order · pull an edge to shorten · click = playhead and preview · arrows = move the "
     "playhead · S = split · Delete = delete",
     "Trascina una clip per cambiare l'ordine · tira un bordo per accorciare · clic = cursore e anteprima · frecce = "
     "sposta il cursore · S = taglia · Canc = elimina",
     "Arrastra un clip para cambiar el orden · tira de un borde para acortar · clic = cursor y vista previa · "
     "flechas = mover el cursor · S = cortar · Supr = eliminar"),
    ("Effets sonores", "Sound effects", "Effetti sonori", "Efectos de sonido"),
    ("Musique", "Music", "Musica", "Música"),
    # ---- Montage en 4 étapes
    ("Médias et timeline", "Media and timeline", "Media e timeline", "Medios y línea de tiempo"),
    ("Calques et effets", "Layers and effects", "Livelli ed effetti", "Capas y efectos"),
    ("Textes", "Texts", "Testi", "Textos"),
    ("Son et rythme", "Sound and rhythm", "Suono e ritmo", "Sonido y ritmo"),
    ("Étape précédente", "Previous step", "Passaggio precedente", "Paso anterior"),
    ("Fichiers et journal", "Files and log", "File e registro", "Archivos y registro"),
    ("Étape suivante", "Next step", "Passaggio successivo", "Paso siguiente"),
    ("durée et mouvement des photos", "length and motion of photos", "durata e movimento delle foto",
     "duración y movimiento de las fotos"),
    ("texte en grand par-dessus la vidéo", "large text over the video", "testo grande sopra il video",
     "texto grande sobre el vídeo"),
    ("script, .srt, Whisper ou ceux de la vidéo", "script, .srt, Whisper or the video's own",
     "script, .srt, Whisper o quelli del video", "guion, .srt, Whisper o los del vídeo"),
    ("Voix off et musique", "Voice-over and music", "Voce fuori campo e musica", "Voz en off y música"),
    ("volumes, bruit, silences", "volumes, noise, silences", "volumi, rumore, silenzi", "volúmenes, ruido, silencios"),
    # --- publication directe sur YouTube (core/youtube.py, page /publier)
    ("Impossible de joindre YouTube.", "Cannot reach YouTube.", "Impossibile raggiungere YouTube.", "No se puede contactar con YouTube."),
    ("Vérifie la connexion Internet, puis réessaie.", "Check the Internet connection, then try again.", "Controlla la connessione a Internet, poi riprova.", "Comprueba la conexión a Internet y vuelve a intentarlo."),
    ("YouTube a répondu : {msg}", "YouTube replied: {msg}", "YouTube ha risposto: {msg}", "YouTube ha respondido: {msg}"),
    ("Le titre", "The title", "Il titolo", "El título"),
    ("La description", "The description", "La descrizione", "La descripción"),
    ("Préparation de l'envoi…", "Preparing the upload…", "Preparazione del caricamento…", "Preparando la subida…"),
    ("Google a refusé la demande ({code}).", "Google refused the request ({code}).", "Google ha rifiutato la richiesta ({code}).", "Google ha rechazado la solicitud ({code})."),
    ("Reconnecte-toi à YouTube.", "Sign in to YouTube again.", "Accedi di nuovo a YouTube.", "Vuelve a conectarte a YouTube."),
    ("Le quota du jour de l'API YouTube est épuisé.", "Today's YouTube API quota is used up.", "La quota giornaliera dell'API di YouTube è esaurita.", "La cuota diaria de la API de YouTube está agotada."),
    ("Réessaie demain (remise à zéro à 9 h, heure de Paris) ou demande plus de quota à Google.", "Try again tomorrow (reset at midnight Pacific time) or ask Google for more quota.", "Riprova domani (azzeramento alle 9, ora italiana) o chiedi più quota a Google.", "Vuelve a intentarlo mañana (se reinicia a las 9, hora de España) o pide más cuota a Google."),
    ("YouTube refuse d'autres envois aujourd'hui pour cette chaîne.", "YouTube refuses more uploads today for this channel.", "YouTube rifiuta altri caricamenti oggi per questo canale.", "YouTube rechaza más subidas hoy para este canal."),
    ("Réessaie demain.", "Try again tomorrow.", "Riprova domani.", "Vuelve a intentarlo mañana."),
    ("Ce compte Google n'a pas encore de chaîne YouTube.", "This Google account has no YouTube channel yet.", "Questo account Google non ha ancora un canale YouTube.", "Esta cuenta de Google todavía no tiene canal de YouTube."),
    ("Crée ta chaîne sur youtube.com, puis reconnecte-toi.", "Create your channel on youtube.com, then sign in again.", "Crea il tuo canale su youtube.com, poi accedi di nuovo.", "Crea tu canal en youtube.com y vuelve a conectarte."),
    ("YouTube refuse les informations de la vidéo : {msg}", "YouTube rejects the video details: {msg}", "YouTube rifiuta le informazioni del video: {msg}", "YouTube rechaza la información del vídeo: {msg}"),
    ("Corrige le titre, la description, les tags ou la date, puis réessaie.", "Fix the title, description, tags or date, then try again.", "Correggi il titolo, la descrizione, i tag o la data, poi riprova.", "Corrige el título, la descripción, las etiquetas o la fecha y vuelve a intentarlo."),
    ("La connexion à YouTube a expiré.", "The YouTube sign-in has expired.", "L'accesso a YouTube è scaduto.", "La conexión con YouTube ha caducado."),
    ("YouTube refuse la miniature personnalisée.", "YouTube refuses the custom thumbnail.", "YouTube rifiuta la miniatura personalizzata.", "YouTube rechaza la miniatura personalizada."),
    ("Les miniatures personnalisées demandent une chaîne validée par téléphone : youtube.com/verify", "Custom thumbnails require a phone-verified channel: youtube.com/verify", "Le miniature personalizzate richiedono un canale verificato via telefono: youtube.com/verify", "Las miniaturas personalizadas requieren un canal verificado por teléfono: youtube.com/verify"),
    ("L'API YouTube Data v3 n'est pas activée dans ton projet Google Cloud.", "The YouTube Data API v3 is not enabled in your Google Cloud project.", "L'API YouTube Data v3 non è attivata nel tuo progetto Google Cloud.", "La API YouTube Data v3 no está habilitada en tu proyecto de Google Cloud."),
    ("Active « YouTube Data API v3 » dans la Google Cloud Console, puis réessaie.", "Enable “YouTube Data API v3” in the Google Cloud Console, then try again.", "Attiva « YouTube Data API v3 » nella Google Cloud Console, poi riprova.", "Habilita «YouTube Data API v3» en Google Cloud Console y vuelve a intentarlo."),
    ("Ce fichier n'est pas un fichier client OAuth de Google.", "This is not a Google OAuth client file.", "Questo non è un file client OAuth di Google.", "Este archivo no es un archivo de cliente OAuth de Google."),
    ("Ce client OAuth est de type « Application Web ».", "This OAuth client is a “Web application”.", "Questo client OAuth è di tipo « Applicazione web ».", "Este cliente OAuth es de tipo «Aplicación web»."),
    ("Dans la Google Cloud Console, crée un identifiant client OAuth de type « Application de bureau », puis télécharge son fichier JSON.", "In the Google Cloud Console, create an OAuth client ID of type “Desktop app”, then download its JSON file.", "Nella Google Cloud Console, crea un ID client OAuth di tipo « App desktop », poi scarica il suo file JSON.", "En Google Cloud Console, crea un ID de cliente de OAuth de tipo «App de escritorio» y descarga su archivo JSON."),
    ("Télécharge le fichier JSON de l'identifiant client (bouton ⬇ dans la Google Cloud Console).", "Download the client ID's JSON file (⬇ button in the Google Cloud Console).", "Scarica il file JSON dell'ID client (pulsante ⬇ nella Google Cloud Console).", "Descarga el archivo JSON del ID de cliente (botón ⬇ en Google Cloud Console)."),
    ("Aucun fichier client OAuth n'est installé.", "No OAuth client file is installed.", "Nessun file client OAuth è installato.", "No hay ningún archivo de cliente OAuth instalado."),
    ("Importe ton fichier client OAuth.", "Import your OAuth client file.", "Importa il tuo file client OAuth.", "Importa tu archivo de cliente OAuth."),
    ("{what} ne peut pas contenir les signes < ou >.", "{what} cannot contain the < or > signs.", "{what} non può contenere i segni < o >.", "{what} no puede contener los signos < o >."),
    ("Retire-les, puis réessaie.", "Remove them, then try again.", "Toglili, poi riprova.", "Quítalos y vuelve a intentarlo."),
    ("Le titre est obligatoire.", "The title is required.", "Il titolo è obbligatorio.", "El título es obligatorio."),
    ("Écris un titre pour la vidéo.", "Write a title for the video.", "Scrivi un titolo per il video.", "Escribe un título para el vídeo."),
    ("Le titre fait plus de {n} caractères.", "The title is longer than {n} characters.", "Il titolo supera i {n} caratteri.", "El título tiene más de {n} caracteres."),
    ("Raccourcis-le.", "Shorten it.", "Accorcialo.", "Acórtalo."),
    ("La description dépasse {n} octets.", "The description exceeds {n} bytes.", "La descrizione supera i {n} byte.", "La descripción supera los {n} bytes."),
    ("Raccourcis-la.", "Shorten it.", "Accorciala.", "Acórtala."),
    ("Les tags dépassent {n} caractères au total.", "The tags exceed {n} characters in total.", "I tag superano i {n} caratteri in totale.", "Las etiquetas superan los {n} caracteres en total."),
    ("Retire quelques tags.", "Remove a few tags.", "Togli qualche tag.", "Quita algunas etiquetas."),
    ("Un tag", "A tag", "Un tag", "Una etiqueta"),
    ("Visibilité inconnue.", "Unknown visibility.", "Visibilità sconosciuta.", "Visibilidad desconocida."),
    ("Indique si la vidéo est conçue pour les enfants.", "Say whether the video is made for kids.", "Indica se il video è destinato ai bambini.", "Indica si el vídeo está hecho para niños."),
    ("La loi l'impose (COPPA) : coche « Oui » ou « Non ».", "The law requires it (COPPA): tick “Yes” or “No”.", "Lo impone la legge (COPPA): seleziona « Sì » o « No ».", "Lo exige la ley (COPPA): marca «Sí» o «No»."),
    ("La miniature doit être une image JPG ou PNG.", "The thumbnail must be a JPG or PNG image.", "La miniatura deve essere un'immagine JPG o PNG.", "La miniatura debe ser una imagen JPG o PNG."),
    ("La miniature dépasse 2 Mo (limite de YouTube).", "The thumbnail is over 2 MB (YouTube's limit).", "La miniatura supera i 2 MB (limite di YouTube).", "La miniatura supera los 2 MB (límite de YouTube)."),
    ("Exporte-la en JPG depuis le studio miniature : elle y est compressée sous 2 Mo.", "Export it as JPG from the thumbnail studio: it is compressed below 2 MB there.", "Esportala in JPG dallo studio miniature: lì viene compressa sotto i 2 MB.", "Expórtala en JPG desde el estudio de miniaturas: allí se comprime por debajo de 2 MB."),
    ("YouTube a abandonné cet envoi (session expirée).", "YouTube dropped this upload (session expired).", "YouTube ha abbandonato questo caricamento (sessione scaduta).", "YouTube ha abandonado esta subida (sesión caducada)."),
    ("Relance la publication.", "Start the publication again.", "Riavvia la pubblicazione.", "Vuelve a lanzar la publicación."),
    ("Le fichier vidéo est vide.", "The video file is empty.", "Il file video è vuoto.", "El archivo de vídeo está vacío."),
    ("FilCutPush n'est pas connecté à YouTube.", "FilCutPush is not connected to YouTube.", "FilCutPush non è collegato a YouTube.", "FilCutPush no está conectado a YouTube."),
    ("Clique sur « Se connecter à YouTube ».", "Click “Sign in to YouTube”.", "Clicca su « Accedi a YouTube ».", "Haz clic en «Conectarse a YouTube»."),
    ("Demande inconnue : relance la connexion depuis FilCutPush.", "Unknown request: start the sign-in again from FilCutPush.", "Richiesta sconosciuta: riavvia l'accesso da FilCutPush.", "Solicitud desconocida: vuelve a iniciar la conexión desde FilCutPush."),
    ("FilCutPush est connecté à la chaîne « {name} ». Tu peux fermer cet onglet.", "FilCutPush is connected to the “{name}” channel. You can close this tab.", "FilCutPush è collegato al canale « {name} ». Puoi chiudere questa scheda.", "FilCutPush está conectado al canal «{name}». Puedes cerrar esta pestaña."),
    ("FilCutPush est connecté à YouTube. Tu peux fermer cet onglet.", "FilCutPush is connected to YouTube. You can close this tab.", "FilCutPush è collegato a YouTube. Puoi chiudere questa scheda.", "FilCutPush está conectado a YouTube. Puedes cerrar esta pestaña."),
    ("La date de publication est déjà passée.", "The publication date has already passed.", "La data di pubblicazione è già passata.", "La fecha de publicación ya ha pasado."),
    ("Choisis une date à venir.", "Choose a future date.", "Scegli una data futura.", "Elige una fecha futura."),
    ("Envoi : {done} / {total} Mo · encore {left}", "Uploading: {done} / {total} MB · {left} left", "Caricamento: {done} / {total} MB · ancora {left}", "Subiendo: {done} / {total} MB · quedan {left}"),
    ("Publiée sur YouTube.", "Published on YouTube.", "Pubblicato su YouTube.", "Publicado en YouTube."),
    ("Choisis un fichier vidéo.", "Choose a video file.", "Scegli un file video.", "Elige un archivo de vídeo."),
    ("La connexion à YouTube a expiré ou a été retirée.", "The YouTube sign-in has expired or was revoked.", "L'accesso a YouTube è scaduto o è stato revocato.", "La conexión con YouTube ha caducado o se ha retirado."),
    ("Reconnecte-toi à YouTube. (Projet Google en mode « test » : la connexion dure 7 jours.)", "Sign in to YouTube again. (Google project in “testing” mode: the sign-in lasts 7 days.)", "Accedi di nuovo a YouTube. (Progetto Google in modalità « test »: l'accesso dura 7 giorni.)", "Vuelve a conectarte a YouTube. (Proyecto de Google en modo «prueba»: la conexión dura 7 días.)"),
    ("Connexion annulée ({code}).", "Sign-in cancelled ({code}).", "Accesso annullato ({code}).", "Conexión cancelada ({code})."),
    ("Il faut cocher l'autorisation « Gérer tes vidéos YouTube ».", "You must tick the “Manage your YouTube videos” permission.", "Devi selezionare l'autorizzazione « Gestire i tuoi video YouTube ».", "Tienes que marcar el permiso «Gestionar tus vídeos de YouTube»."),
    ("Date de publication invalide.", "Invalid publication date.", "Data di pubblicazione non valida.", "Fecha de publicación no válida."),
    ("Publication annulée.", "Publication cancelled.", "Pubblicazione annullata.", "Publicación cancelada."),
    ("Vidéo envoyée.", "Video uploaded.", "Video caricato.", "Vídeo subido."),
    ("Envoi de la miniature…", "Uploading the thumbnail…", "Caricamento della miniatura…", "Subiendo la miniatura…"),
    ("La page de Google n'a pas répondu à temps.", "Google's page did not answer in time.", "La pagina di Google non ha risposto in tempo.", "La página de Google no ha respondido a tiempo."),
    ("Connexion interrompue : reprise dans {s} s…", "Connection interrupted: resuming in {s} s…", "Connessione interrotta: ripresa tra {s} s…", "Conexión interrumpida: se reanuda en {s} s…"),
    ("La vidéo est en ligne, mais pas la miniature : {p} {f}", "The video is online, but not the thumbnail: {p} {f}", "Il video è online, ma non la miniatura: {p} {f}", "El vídeo está en línea, pero no la miniatura: {p} {f}"),
    ("YouTube a gardé la vidéo en privé : les projets Google non validés par YouTube ne peuvent publier qu'en privé.", "YouTube kept the video private: Google projects not approved by YouTube can only publish privately.", "YouTube ha mantenuto il video privato: i progetti Google non approvati da YouTube possono pubblicare solo in privato.", "YouTube ha mantenido el vídeo privado: los proyectos de Google no aprobados por YouTube solo pueden publicar en privado."),
    ("Personnes et blogs", "People & Blogs", "Persone e blog", "Gente y blogs"),
    ("Divertissement", "Entertainment", "Intrattenimento", "Entretenimiento"),
    ("Éducation", "Education", "Formazione", "Educación"),
    ("Vie pratique et style", "Howto & Style", "Fai da te e stile", "Consejos y estilo"),
    ("Science et technologie", "Science & Technology", "Scienza e tecnologia", "Ciencia y tecnología"),
    ("Jeux vidéo", "Gaming", "Videogiochi", "Videojuegos"),
    ("Humour", "Comedy", "Umorismo", "Humor"),
    ("Films et animations", "Film & Animation", "Film e animazione", "Cine y animación"),
    ("Sport", "Sports", "Sport", "Deportes"),
    ("Voyages et événements", "Travel & Events", "Viaggi ed eventi", "Viajes y eventos"),
    ("Animaux", "Pets & Animals", "Animali", "Mascotas y animales"),
    ("Auto et véhicules", "Autos & Vehicles", "Motori", "Motor y vehículos"),
    ("Actualités et politique", "News & Politics", "Notizie e politica", "Noticias y política"),
    ("Associations et militantisme", "Nonprofits & Activism", "Non profit e attivismo", "ONG y activismo"),
    ("Envoyer une vidéo exportée sur ta chaîne YouTube", "Upload an exported video to your YouTube channel", "Carica un video esportato sul tuo canale YouTube", "Sube un vídeo exportado a tu canal de YouTube"),
    ("Publier", "Publish", "Pubblica", "Publicar"),
]

HELP = {
    "fr": """
### Où trouver quoi
Le menu (à gauche, ou en haut sur téléphone) range tout en 6 espaces :
- **🎬 Montage** : ton projet vidéo (médiathèque, timeline, calques, effets, réglages et export).
- **✨ Créer** : scènes animées, classement « Top N », écran partagé, miniature YouTube, Shorts en série.
- **🎚️ Audio** : voix off et clonage de ta voix, enchaîner, découper, superposer, platine DJ, effets micro,
  doublage (séparer la voix et le fond), réduire le bruit, extraire l'audio d'une vidéo.
- **🎥 Vidéo** : enregistrer l'écran, découper en scènes, fond vert et détourage, stabiliser, vidéo → Short 9:16, sous-titres (Whisper), effacer un logo,
  logo FilCutPush.
- **📁 Mes fichiers** : tout ce que FilCutPush a créé (dossier `sorties`), du plus récent au plus ancien. Filtre par type,
  dossier ou nom, regarde ou écoute, ouvre le dossier, ajoute le fichier à la médiathèque du Montage, ou utilise un
  son comme musique ou voix off du projet.
- **❓ Aide** : cette page.

**🏠 Accueil** (ouvert au démarrage) : choisis une activité (Short viral, voix off, enregistrer l'écran, doubler
une vidéo…) et FilCutPush ouvre le bon outil ; tes dernières créations s'ouvrent d'un clic dans « Mes fichiers ».
**Tous les réglages sont affichés** (effets spéciaux, rythme, bus d'effets, encodeur, réglages fins des voix…) ;
les valeurs par défaut sont déjà bonnes.

### Démarrage rapide
1. **Médiathèque** : importe tes vidéos et images (ou indique un dossier de ton PC).
2. **Inspecteur** : choisis un média, déplace le curseur, fixe le début et la fin, puis ajoute l'extrait à la timeline.
   « Recadrer l'image » retire des bords (en %) ou garde une zone au format 9:16, 1:1, 4:5 ou 16:9.
3. **Timeline** : modifie directement les cellules (ordre, vitesse 0,5 à 4, volume 0 à 2, cadrage_x 0 = gauche, 1 = droite).
4. **Réglages** à droite, puis **Aperçu rapide** (demi-résolution, très rapide) et **Exporter la vidéo**.

Le Montage se fait en **4 étapes** (① Médias et timeline, ② Calques et effets, ③ Textes, ④ Son et rythme) : le
bouton « Étape suivante » en bas de chaque étape passe à la suivante. Sur ordinateur, la colonne de droite (mode
viral, format, aperçu, « Exporter la vidéo ») reste à l'écran pendant que tu fais défiler.

**Timeline visuelle** (au-dessus des étapes) : chaque extrait est un bloc avec ses images, sur une piste ; les textes, calques, effets, sons, la voix off et la musique ont leur propre piste. Glisse un extrait pour changer l'ordre, tire un bord pour le raccourcir, clique pour placer le curseur (l'aperçu montre ce moment), « ✂ Couper » ou la touche S le coupe au curseur, Suppr le retire. Glisse un texte, un calque ou un son pour changer son moment, tire ses bords pour sa durée. − / + zooment, ⤢ montre toute la vidéo. Le tableau de l'étape ① suit chaque geste (et inversement).

### Shorts en série
**Créer → Shorts en série**. Prépare un modèle (onglet Montage → « Enregistrer comme modèle », ou un des modèles fournis), puis un tableau CSV
où **une ligne = une vidéo**. Colonnes : `id; medias; titre; texte; srt; voix_off; musique; debut; fin; recadrage; intro; outro`. `intro` et `outro` : « Titre | sous-titre » d'une scène animée d'ouverture et de fin (style du modèle) ; `musique` : un fichier, ou `auto` / `auto:suspense` pour une musique générée.
Dans `medias`, sépare les fichiers par `|`, indique un dossier entier, ou un motif comme `images/*.jpg`.
Si la ligne contient des images et une voix off, les images sont réparties automatiquement sur la durée de la voix.

### Sous-titres
- **script** : colle le texte, il est découpé et minuté automatiquement (sur la durée de la voix off s'il y en a une).
- **srt** : fichier de sous-titres existant (par exemple exporté de ton générateur de voix).
- **whisper** : transcription automatique au mot près, après `pip install faster-whisper`.
- **vidéo** : active les sous-titres déjà intégrés au fichier vidéo (MP4, MKV), dans la langue choisie ;
  ils restent synchronisés même après coupe, changement de vitesse ou suppression des silences.
Un fichier `.srt` est toujours créé à côté de la vidéo : tu peux l'envoyer sur YouTube.

### Scènes animées
**Créer → Scènes animées** : **carte titre**, **téléphone** (ta vidéo dans un téléphone), **écran final** (bouton
« S'abonner » qui se fait cliquer), **liste** à cocher, **chiffres clés** qui défilent, **avant / après** avec balayage
et **question choc** mot par mot. Remplis les textes (un mot entre \\*étoiles\\* prend la couleur d'accent), regarde
l'aperçu, puis « Créer la scène » et « Ajouter à la timeline ». Avec « Utiliser comme intro / fin du projet », la
scène est ajoutée automatiquement à chaque rendu, au format du projet (et dans les modèles de série).

### Musique générée
Réglages → Audio → **Musique générée** : calme, inspirant, énergique, suspense ou épique et mystérieuse. Libre de droits, composée sur ton
PC à la durée exacte de la vidéo, avec la musique qui baisse quand on parle. « Écouter 12 s » donne un extrait.

### Calques et photos animées
- **Image ou vidéo incrustée** (section 4) : capture d'écran, sticker, logo ou vidéo par-dessus le montage
  (picture-in-picture). Choisis le média dans la médiathèque, les heures d'apparition, la position (centre en %),
  la largeur et l'entrée animée : **fondu**, **montée** ou **zoom** (avec un léger rebond). Les images opaques et les
  vidéos ont des coins arrondis ; la vidéo incrustée est muette et bouclée si elle est trop courte.
- **Texte animé** : autant de textes que tu veux, chacun avec ses heures, sa position, sa taille, sa couleur et son
  entrée. Les tableaux restent modifiables (animation en toutes lettres, « fin » vide = jusqu'à la fin).
- **Sticker** : clique sur un sticker de la bibliothèque (bouton S'abonner, cœur, flèches, WOW, coche…), choisis un
  emoji en couleur ou importe le tien (PNG, GIF ou WebP animé, WebM transparent). Animations **pulsation**,
  **rebond** et **balancement** : le sticker bouge tant qu'il est à l'écran. Il s'ajoute au tableau des incrustations.
- **Effets spéciaux** (section 5) : sur un passage de la vidéo, **secousse**, **zoom punch** (zoom rapide sur un
  moment fort), **zoom progressif**, **flash** blanc ou noir, **glitch** et filtres (noir et blanc, vintage, couleurs
  vives, cinéma, chaud, froid, vignette, flou, négatif), avec une intensité de 0,1 à 1. Les stickers et les textes
  restent nets par-dessus.
- **Rythme et effets sonores** (section 6) : FilCutPush trouve le tempo de la musique (BPM) et place un effet tous les 1, 2,
  4 ou 8 temps ; les images fixes peuvent finir pile sur un temps. **À chaque coupe** : « zoom alterné » (un plan sur
  deux resserré, style jump cut) ou un effet bref, et un son (whoosh, pop, ding, boom, montée…). Les 11 sons sont
  fabriqués par FilCutPush, libres de droits ; tu peux aussi en placer un à un moment précis ou importer le tien.
- **Mode viral** (en haut à droite) : un clic règle tout façon Short : 9:16, accroche animée, sous-titres karaoké,
  silences coupés, zoom alterné + whoosh, musique énergique au rythme, sticker S'abonner les 3 dernières secondes.
  Dans le tableau des incrustations, un début négatif (-3) compte depuis la fin de la vidéo.
- **Mouvement des photos** (Réglages → Images fixes) : zoom avant ou arrière, panoramique, ou **Ken Burns** (zoom lent
  et déplacement, avec un trajet différent à chaque photo). La colonne « mouvement » de la timeline règle une photo
  précise.

### Studio audio
Espace **🎚️ Audio** (fond noir). Chaque outil range ses fichiers dans son dossier : `sorties/audio/enchainements`,
`sorties/audio/decoupes`, `sorties/audio/superpositions`, `sorties/audio/platine_dj` et `sorties/audio/effets_micro` ;
**📁 Mes fichiers** les liste (filtre « Dossier »), les fait écouter et ouvre chaque dossier.
- **Enchaîner** : autant de morceaux que tu veux (« Ajouter des morceaux » en prend plusieurs d'un coup, ou les sons
  de la médiathèque). Dans le tableau : début et fin (remplis tout seuls avec le morceau entier, à modifier pour
  couper), volume et **transition** vers le morceau suivant. Pads :
  **fondu**, **coupe sèche**, **isolateur (bass swap)** (les basses s'échangent d'un coup au milieu du fondu), et
  effets de relâchement : **écho** (le dernier temps se répète en s'éteignant), **back spin** (rembobinage du
  vinyle), **freinage** (le vinyle ralentit jusqu'à l'arrêt). **Transitions sur le rythme** : tout tombe sur les
  temps. Clique sur une ligne pour l'écouter.
- **Découper** : charge une musique (ou le dernier fichier du Studio), sa forme d'onde s'affiche. Glisse dessus pour
  choisir un passage, fais glisser les poignées de début et de fin, touche la forme d'onde pour y placer la lecture,
  ou tape les temps exacts. **Repères** : coupe le morceau en plusieurs fichiers. Trois choix : **garder la
  sélection**, **couper aux repères** (un fichier par morceau), **enlever la sélection** (le reste est recollé sans
  clic). **Aimant sur le temps** : les poignées tombent sur les temps. Clavier : I = début, O = fin, M = repère,
  flèches = ajuster. **Envoyer dans Enchaîner** ajoute les morceaux au tableau d'Enchaîner.
- **Superposer** : autant de pistes que tu veux en même temps (musique, voix, ambiance), décalage, boucle ;
  **ducking** : la musique baisse d'environ 13 dB quand la voix parle.
- **Platine DJ** : choisis une musique (ou le résultat d'Enchaîner ou de Superposer), lance la lecture et joue des
  pads. **Instruments** (on touche) : corne de stade, sirène, scratch, laser, grosse caisse, clap, roulement,
  montée, impact. **Effets** (on maintient) : filtre grave, filtre aigu, flanger, écho, roll (répétition du temps),
  hachoir. Chaque coup s'inscrit dans un tableau, modifiable à la main. **Caler sur le temps** : tout tombe pile sur
  le temps. Clavier : 1 à 9 pour les instruments, Q W E R T Y pour les effets, Espace = lecture/pause.
  **Textures sonores** (touches A à L) : espace, shimmer, dub, crush, gel (tirées de ta musique) ; vinyle, vent,
  pluie, bruit montant (ajoutées). **Bus d'effets** : Send/Return (l'original reste intact, l'effet s'ajoute avec ses
  niveaux Send et Return, sa queue résonne après le relâchement), Master (l'effet traite tout le mix, dosé par
  Dry/Wet) ou Auto (chaque effet sur son bus). **Fondu des effets** : entrée et sortie en douceur (0,01 à 2 s).
- **Isolateur 3 bandes** (enchaîner et superposer) : trois faders tactiles, graves, médiums, aigus, de -26 à +6 dB.
  Glisse au doigt ou à la souris, double-tap = 0 dB, **KILL** coupe une bande ; au clavier : flèches, 0 = remise à zéro.
- **Effets micro et mixage** : enregistre ta voix dans le navigateur ou importe un fichier, puis choisis un effet
  (voix studio, radio, téléphone, mégaphone, robot, écho, grande salle, voix grave, voix aiguë, monstre, chorale,
  alien) et règle la console : graves, médiums, aigus, compresseur, gain, réduction du bruit, vitesse.
- Fondus d'entrée et de sortie, volume normalisé (-14 LUFS), MP3 ou WAV ; **Utiliser comme musique / voix off du
  projet** envoie le résultat dans l'onglet Montage.

### Classement
**Créer → Classement** : un Short 9:16 « Top N ». Importe 2 à 10 clips (le n° 1 est la première ligne), donne un titre à chaque rang et, si tu veux, le crédit de la source. Écris le titre et coche les mots à surligner, puis choisis un préréglage (Néon sombre, Clair, Brut rouge, Podium), une mise en page (liste à gauche, liste en haut, plein écran, bandeau) et l'ordre (décroissant : compte à rebours, le n° 1 passe en dernier). Entrée dans le titre passe à la ligne. « Police, tailles et couleurs » règle aussi une deuxième couleur de surlignage, la position du badge (coin du clip, à côté du titre, aucun), le panneau derrière la liste, les numéros colorés (or, argent, bronze) et les libellés (taille, majuscules, italique). Le curseur « Rang affiché » montre chaque étape ; « Aperçu rapide » fait une vidéo légère, « Exporter » la version finale dans `sorties/classements`. Enregistre le classement (`.json`) pour le reprendre plus tard, ou pour le rendre en ligne de commande : `python cli.py classement fichier.json`.
**Droits** : n'utilise que des clips dont tu as les droits ou l'autorisation, et crédite toujours la source.

### Voix off
**Audio → Voix off** : écris le texte (scènes séparées par `---`), choisis **Piper** (gratuit, hors ligne) ou
**ElevenLabs** (ta clé API, voix très naturelles et minutage exact des sous-titres), puis « Utiliser dans l'onglet Montage ».
En série, coche « Créer la voix off à partir de la colonne texte ». Une scène générée avec la mauvaise voix se corrige
dans **Audio → Doublage**.
**Audio → Doublage** : ① « Séparer la voix et le fond » (Demucs, sur ton PC : la voix seule d'un côté, la musique et l'ambiance de l'autre, plus la vidéo sans la voix) ; « Transcrire la voix » donne le texte, que tu corriges ou traduis avant de l'envoyer dans Voix off. ② « Poser la nouvelle voix » : la vidéo est déjà remplie, la nouvelle voix est posée sur le fond au moment choisi. La première séparation installe Demucs (≈ 100 Mo si le clonage de voix est installé, sinon ≈ 3 Go). N'utilise que des vidéos dont tu as les droits.
**Audio → Voix d'interprète** : une voix off traduite, comme à la télévision : la voix d'origine reste audible, plus bas, et une voix de synthèse lit la traduction phrase par phrase, au moment où elle est dite. Dépose la vidéo et ses sous-titres traduits `.srt` du même nom (`clip.srt` ou `clip.en.srt` ; plusieurs vidéos à la fois si tu veux), choisis une **voix locale** (gratuite, sur ton PC) ou **ElevenLabs** (ta clé ; une seule requête par phrase, resserrée ensuite sur ton PC sans crédit en plus ; seul moteur de FilCutPush Pro). Règle le décalage de l'interprète (0,4 s), le volume de la voix d'origine (0,2) et l'accélération maximale (×1,3) pour les phrases traduites plus longues ; « Prononciation des noms » corrige un nom mal lu (`Faso = Fasso`). Le résultat (`…_voix_interprete.mp4` et son `.srt`) arrive dans `sorties/voix_interprete`, le son à -14 LUFS ; le journal signale les phrases qui débordent. Signale la voix de synthèse dans la description.
**Ma voix (clonage local)** : enregistre 30 à 60 s de ta voix (pièce calme, ton naturel), crée la voix une fois, puis choisis-la comme n'importe quelle autre. Tout reste sur ton PC ; la première utilisation installe environ 5 Go. Ne clone que ta voix, ou avec l'accord de la personne.
**Voix plus naturelles** : chaque phrase est lue séparément avec une pause adaptée à sa ponctuation ; `[pause 1s]` force une pause. Nombres, heures, prix et sigles sont lus en lettres, et le **dictionnaire de prononciation** (« Pauses et prononciation ») corrige un mot mal dit (`FilCutPush = fil-keutt-pouch`). « Son studio » donne à toutes les voix un son plus chaud et plus net. Pour Ma voix, choisis un **style de lecture** (Narration calme, Conversation, Promo énergique) ; avec **2 ou 3 prises par phrase**, chaque phrase est réécoutée par une transcription automatique et refaite si un mot manque ou si un mot inventé s'ajoute. Le modèle imite le ton de ton enregistrement : pour une promo, enregistre-toi avec le ton d'une promo. Le menu **Ton** remplit tout d'un coup : « Grave, documentaire, passionné » met la vitesse à 1,07×, une lecture plus expressive, une voix plus grave et une musique épique et mystérieuse à −24 dB sous la voix (piste « avec musique » en plus de la voix seule). Écris pour l'oreille : phrases courtes, ponctuation soignée.

### Scènes et écran partagé
**Vidéo → Découper en scènes** : ajoute une vidéo, choisis « changements de plan » (l'image change), « pauses dans la parole » (tutoriel, podcast, discours filmé d'un seul plan) ou « toutes les N secondes » (morceaux de durée fixe, chaque coupure placée sur la pause la plus proche), puis « Trouver les scènes ». « Unir les scènes plus courtes que » ne découpe pas : il regroupe les scènes trop courtes. Clique sur une scène pour la garder (✓) ou l'exclure ; ▶ la lit. **Clic droit** (ou ⋯, ou Maj + F10 au clavier) ouvre toutes les options : garder seulement celle-ci, fusionner avec la précédente ou la suivante, couper en deux, exporter cette scène seule, tout garder, inverser, annuler. « Créer la vidéo » met bout à bout les scènes gardées.
**Créer → Écran partagé** : 2 à 4 vidéos dans la même image (côte à côte, haut / bas, grille, une grande + petites), en 16:9, 9:16 ou 1:1. L'aperçu se met à jour à chaque réglage. Choisis la durée (la plus courte, ou la plus longue : les autres se figent) et le son (mélange ou une seule vidéo).

### Petits outils
- **Convertisseur de temps** (Montage → Inspecteur) : tape `90`, `1:30`, `1h 2m 3s` ou `2,5 min`, puis « → Début » / « → Fin ».
- **Vidéo → Vidéo → Short** : transforme une vidéo en Short 9:16 (fond flou, rognée ou bandes), silences coupés.
- **Vidéo → Sous-titres** : transcrit un audio ou une vidéo en `.srt` et en texte, avec Whisper.
- **Vidéo → Fond vert et détourage** : retire le fond vert (ou bleu, ou une couleur choisie) avec FFmpeg, ou détoure une personne sans fond vert (détourage IA sur ton PC : RobustVideoMatting, ou MODNet dans FilCutPush Pro). Nouveau fond : transparent (WebM ou PNG, à ajouter à la médiathèque puis à utiliser comme calque), couleur, image, vidéo, ou flou (détourage IA). « Aperçu » montre le résultat au moment choisi (damier = transparent).
- **Vidéo → Stabiliser** : pour une vidéo filmée à la main qui tremble ; force légère, moyenne ou forte (comme sur un pied), bords sans noir grâce à un léger zoom, et une vidéo « avant / après » pour comparer.
- **Vidéo → Effacer un logo** : choisis la zone (coin rapide + curseurs), vérifie avec « Aperçu », puis efface sur toute la vidéo.
- **Vidéo → Logo FilCutPush** : ajoute le logo FilCutPush ; sa position est mémorisée dans la vidéo pour l'enlever ensuite exactement.
- **Créer → Miniature YouTube** : une image de la vidéo avec un grand texte, en 16:9 ou 9:16.
- **Audio → Réduire le bruit** : choisis le niveau, écoute 10 s avant / après, puis nettoie le fichier (l'image d'une vidéo est copiée sans perte). Dans un montage : Réglages → Audio → « Réduction du bruit ».
- **Audio → Extraire l'audio** : la bande son d'une vidéo en MP3.

### Screen Record (Windows, Linux X11, Mac)
**Vidéo → Enregistrer l'écran**.
1. Choisis un écran ou une fenêtre, le micro (et sa **réduction du bruit**), le son de l'ordinateur et, si tu veux,
   la webcam.
2. « Démarrer l'enregistrement » : tu as 3 secondes pour afficher la page à filmer.
3. **Pause** : bouton « Pause » ou **Ctrl + Shift + F8** ; rien n'est capturé pendant la pause. « Reprendre » repart
   après 3 secondes, le raccourci repart tout de suite.
4. Arrête avec le bouton « Arrêter » ou **Ctrl + Shift + F9** depuis n'importe quelle fenêtre.
5. FilCutPush coupe les passages dans FilCutPush, raccourcit les longues pauses et zoome sur chaque clic.
   La vidéo est rangée dans `sorties/screen_record`. Version 9:16 au choix : **suivre le curseur**, **écran entier
   + fond flou**, ou **écran en haut + webcam en bas**.
6. « Créer un lien de partage » : le lien s'ouvre sur les appareils du même Wi-Fi, tant que FilCutPush est ouvert.

**Barre sur le bureau** (« Afficher la barre sur le bureau ») : une petite barre bronze, toujours au premier plan. › la replie. 📷 et 🎥 assombrissent l'écran : **fais glisser pour choisir une zone, ou clique sur un écran pour le prendre entier** (pratique avec plusieurs écrans). 📷 enregistre la photo **et la copie** : colle-la tout de suite avec Ctrl+V. 🎥 enregistre (avec les derniers réglages choisis dans FilCutPush) puis ■ arrête, ⏸ met en pause. ▭ choisit un écran, une fenêtre ou une zone dessinée, puis « Photo » ou « Enregistrer ». ⚙ ouvre FilCutPush ou le dossier. Fais-la glisser où tu veux. Sous Windows 10 / 11, elle n'apparaît ni dans les vidéos ni dans les photos.

Linux : session X11 (Xorg), écrans entiers ; micro et son de l'ordinateur par PulseAudio / PipeWire. Mac : écrans entiers ; autorise « Enregistrement de l'écran », « Micro », « Caméra » et « Surveillance de l'entrée » ; pour le son de l'ordinateur, installe BlackHole (gratuit). Le choix d'une seule fenêtre existe seulement sous Windows.

### Conseils de performance
Les rendus « aperçu » sont 3 à 5 fois plus rapides. Si tu as une carte NVIDIA, choisis l'encodeur « nvidia (nvenc) ».
En cas d'échec de l'encodeur GPU, le logiciel repasse automatiquement sur le CPU.
""",
    "en": """
### Where to find what
The menu (on the left, or at the top on a phone) groups everything into 6 spaces:
- **🎬 Editor**: your video project (media library, timeline, layers, effects, settings and export).
- **✨ Create**: animated scenes, “Top N” ranking, split screen, YouTube thumbnail, Batch Shorts.
- **🎚️ Audio**: voice-over and cloning of your voice, chain, cut, layer, DJ deck, mic effects, dubbing (separate
  voice and background), reduce noise, extract the audio of a video.
- **🎥 Video**: screen recording, split into scenes, green screen and cut-out, stabilise, video → 9:16 Short, subtitles (Whisper), remove a logo, FilCutPush logo.
- **📁 My files**: everything FilCutPush has created (`sorties` folder), newest first. Filter by type, folder or name, watch
  or listen, open the folder, add the file to the Editor media library, or use a sound as the project's music or
  voice-over.
- **❓ Help**: this page.

**🏠 Home** (opened at start-up): pick an activity (viral Short, voice-over, screen recording, dubbing a
video…) and FilCutPush opens the right tool; your latest creations open in “My files” with one click.
**All settings are shown** (special effects, rhythm, effect buses, encoder, fine voice settings…); the default
values are already good.

### Quick start
1. **Media library**: import your videos and images (or enter a folder on your PC).
2. **Inspector**: choose a file, move the cursor, set the start and end, then add the clip to the timeline.
   “Crop the frame” removes edges (in %) or keeps a 9:16, 1:1, 4:5 or 16:9 area.
3. **Timeline**: edit the cells directly (order, speed 0.5 to 4, volume 0 to 2, crop_x 0 = left, 1 = right).
4. **Settings** on the right, then **Quick preview** (half resolution, very fast) and **Export video**.

Editing happens in **4 steps** (① Media and timeline, ② Layers and effects, ③ Texts, ④ Sound and rhythm): the
“Next step” button at the bottom of each step moves on. On a computer, the right-hand column (viral mode, format,
preview, “Export video”) stays on screen while you scroll.

**Visual timeline** (above the steps): each clip is a block with its frames on a track; texts, layers, effects, sounds, the voice-over and the music have their own tracks. Drag a clip to change the order, pull an edge to shorten it, click to place the playhead (the preview shows that moment), “✂ Split” or the S key splits at the playhead, Delete removes it. Drag a text, layer or sound to change its time, pull its edges for its length. − / + zoom, ⤢ shows the whole video. The step ① table follows every change (and vice versa).

### Batch Shorts
**Create → Batch Shorts**. Prepare a template (Editor tab → “Save settings as batch template”, or one of the bundled templates), then a CSV table
where **one row = one video**. Columns: `id; medias; titre; texte; srt; voix_off; musique; debut; fin; recadrage; intro; outro`. `intro` and `outro`: “Title | subtitle” of an opening and closing animated scene (template style); `musique`: a file, or `auto` / `auto:suspense` for generated music
(column names stay in French). In `medias`, separate files with `|`, give a whole folder, or a pattern like `images/*.jpg`.
If a row contains images and a voice-over, the images are spread automatically over the length of the voice.

### Subtitles
- **script**: paste the text; it is split and timed automatically (over the voice-over length if there is one).
- **srt**: an existing subtitle file (for example exported from your voice generator).
- **whisper**: automatic word-level transcription, after `pip install faster-whisper`.
- **video track**: turns on the subtitles already embedded in the video file (MP4, MKV), in the chosen language;
  they stay in sync even after trimming, speed changes or silence removal.
A `.srt` file is always created next to the video: you can upload it to YouTube.

### Animated scenes
**Create → Animated scenes**: **title card**, **phone** (your video inside a phone), **end screen** (a “Subscribe” button
that gets clicked), check **list**, counting **key figures**, **before / after** with a wipe and a word-by-word **hook
question**. Fill in the texts (a word between \\*asterisks\\* takes the accent color), check the preview, then
“Create the scene” and “Add to timeline”. With “Use as project intro / ending”, the scene is added automatically to
every render, in the project format (and in batch templates).

### Generated music
Settings → Audio → **Generated music**: calm, inspiring, energetic, suspense or epic and mysterious. Royalty-free, composed on your PC to
the exact length of the video, and lowered while someone speaks. “Listen 12 s” plays a sample.

### Layers and animated photos
- **Image or video overlay** (section 4): screenshot, sticker, logo or video on top of the edit (picture-in-picture).
  Pick the media from the library, when it appears, its position (center in %), width and entrance animation:
  **fade**, **rise** or **zoom** (with a slight bounce). Opaque images and videos get rounded corners; the overlay
  video is muted and looped if it is too short.
- **Animated text**: as many texts as you like, each with its own times, position, size, color and entrance.
  The tables stay editable (animation written out in full, empty “end” = until the end).
- **Sticker**: click a sticker from the library (Subscribe button, heart, arrows, WOW, check mark…), pick a color
  emoji or import your own (PNG, animated GIF or WebP, transparent WebM). **Pulse**, **bounce** and **swing**
  animations keep the sticker moving while it is on screen. It is added to the overlay table.
- **Special effects** (section 5): on part of the video, **shake**, **punch zoom** (quick zoom on a key moment),
  **slow zoom**, white or black **flash**, **glitch** and filters (black and white, vintage, vivid colors, cinematic,
  warm, cool, vignette, blur, negative), with an intensity from 0.1 to 1. Stickers and text stay sharp on top.
- **Rhythm and sound effects** (section 6): FilCutPush finds the music's tempo (BPM) and places an effect every 1, 2, 4 or
  8 beats; still images can end exactly on a beat. **On every cut**: “alternating zoom” (every other shot tighter,
  jump-cut style) or a brief effect, plus a sound (whoosh, pop, ding, boom, riser…). The 11 sounds are made by FilCutPush,
  royalty-free; you can also place one at a given moment or import your own.
- **Viral mode** (top right): one click sets everything up like a Short: 9:16, animated hook, karaoke subtitles,
  silences cut, alternating zoom + whoosh, energetic music on the beat, Subscribe sticker for the last 3 seconds.
  In the overlay table, a negative start (-3) counts from the end of the video.
- **Photo motion** (Settings → Still images): zoom in or out, pan, or **Ken Burns** (slow zoom and drift, with a
  different path for each photo). The timeline's “motion” column sets the motion of a single photo.

### Audio studio
**🎚️ Audio** space (black background). Each tool saves its files in its own folder: `sorties/audio/enchainements`,
`sorties/audio/decoupes`, `sorties/audio/superpositions`, `sorties/audio/platine_dj` and `sorties/audio/effets_micro`;
**📁 My files** lists them (“Folder” filter), plays them and opens each folder.
- **Chain**: as many tracks as you like (“Add tracks” takes several at once, or use the media library sounds). In the
  table: start and end (filled in automatically with the whole track, edit them to trim), volume and **transition** to
  the next track. Pads: **fade**, **hard cut**, **isolator (bass
  swap)** (the bass swaps at once in the middle of the fade), and release effects: **echo** (the last beat repeats as
  it fades), **back spin** (vinyl rewind), **vinyl brake** (the record slows to a stop). **Beat-matched transitions**:
  everything lands on the beats. Click a row to listen to it.
- **Cut**: load a song (or the latest Studio file) and its waveform appears. Drag across it to choose a part, drag
  the start and end handles, tap the waveform to move playback there, or type the exact times. **Markers** split the
  track into several files. Three choices: **keep the selection**, **split at markers** (one file per piece),
  **remove the selection** (the rest is joined back without a click). **Snap to the beat**: the handles land on the
  beats. Keyboard: I = start, O = end, M = marker, arrows = adjust. **Send to Chain** adds the pieces to the Chain
  table.
- **Layer**: as many tracks as you like at the same time (music, voice, ambience), offset, loop; **ducking**: the
  music dips by about 13 dB when the voice speaks.
- **DJ deck**: pick a song (or the Chain or Layer result), press play and hit the pads. **Instruments** (tap): stadium
  horn, siren, scratch, laser, kick drum, clap, snare roll, riser, impact. **Effects** (hold): low filter, high filter,
  flanger, echo, roll (beat repeat), chopper. Every hit is written into a table you can edit by hand. **Snap to the
  beat**: everything lands right on the beat. Keyboard: 1 to 9 for instruments, Q W E R T Y for effects, Space =
  play/pause. **Sound textures** (keys A to L): space, shimmer, dub, crush, freeze (made from your song); vinyl,
  wind, rain, noise riser (added on top). **Effects bus**: Send/Return (the original stays intact, the effect is
  added with its Send and Return levels and its tail rings after release), Master (the effect processes the whole
  mix, set with Dry/Wet) or Auto (each effect on its own bus). **Effect fade**: smooth in and out (0.01 to 2 s).
- **3-band isolator** (chain and layer): three touch faders, bass, mids, treble, from -26 to +6 dB. Slide with your
  finger or mouse, double-tap = 0 dB, **KILL** cuts a band; with the keyboard: arrows, 0 = reset.
- **Mic effects and mixing**: record your voice in the browser or import a file, then pick an effect (studio voice,
  radio, telephone, megaphone, robot, echo, large hall, deep voice, high voice, monster, choir, alien) and adjust the
  console: bass, mids, treble, compressor, gain, noise reduction, speed.
- Fade in and out, normalized volume (-14 LUFS), MP3 or WAV; **Use as project music / voice-over** sends the result
  to the Editor tab.

### Ranking
**Create → Ranking**: a 9:16 “Top N” Short. Import 2 to 10 clips (No. 1 is the first row), give each rank a title and, if you like, the source credit. Write the title and tick the words to highlight, then pick a preset (Dark neon, Light, Raw red, Podium), a layout (list on the left, list at the top, full screen, banner) and the order (descending: countdown, No. 1 comes last). Enter in the title starts a new line. “Font, sizes and colours” also sets a second highlight colour, the badge position (clip corner, next to the title, none), the panel behind the list, coloured numbers (gold, silver, bronze) and the labels (size, capitals, italics). The “Rank shown” slider previews each step; “Quick preview” makes a light video, “Export” the final version in `sorties/classements`. Save the ranking (`.json`) to resume it later, or to render it from the command line: `python cli.py classement file.json`.
**Rights**: only use clips you have the rights or permission to use, and always credit the source.

### Voice-over
**Audio → Voice-over**: write the text (scenes separated by `---`), choose **Piper** (free, offline) or
**ElevenLabs** (your API key, very natural voices and exact subtitle timing), then “Use in the Editor tab”.
In batch mode, tick “Create the voice-over from the texte column”. A scene generated with the wrong voice can be fixed
in **Audio → Dubbing**.
**Audio → Dubbing**: ① “Separate voice and background” (Demucs, on your PC: the voice alone on one side, the music and ambience on the other, plus the video without the voice); “Transcribe the voice” gives the text, which you correct or translate before sending it to Voice-over. ② “Lay down the new voice”: the video is already filled in, the new voice is laid over the background at the chosen time. The first separation installs Demucs (≈ 100 MB if voice cloning is installed, otherwise ≈ 3 GB). Only use videos you have the rights to.
**Audio → Interpreter voice**: a translated voice-over, like on TV: the original voice stays audible, lower, and a synthetic voice reads the translation sentence by sentence, as it is spoken. Drop the video and its translated `.srt` subtitles with the same name (`clip.srt` or `clip.en.srt`; several videos at once if you like), choose a **local voice** (free, on your PC) or **ElevenLabs** (your key; one request per sentence, then tightened on your PC at no extra credit; the only engine in FilCutPush Pro). Set the interpreter delay (0.4 s), the original voice volume (0.2) and the maximum speed-up (×1.3) for longer translated sentences; “Pronunciation of names” fixes a misread name (`Faso = Fasso`). The result (`…_voix_interprete.mp4` and its `.srt`) goes to `sorties/voix_interprete`, with sound at -14 LUFS; the log flags sentences that overflow. Mention the synthetic voice in the description.
**My voice (local cloning)**: record 30 to 60 s of your voice (quiet room, natural tone), create the voice once, then pick it like any other. Everything stays on your PC; first use installs about 5 GB. Only clone your own voice, or with the person's consent.
**More natural voices**: each sentence is read separately with a pause that matches its punctuation; `[pause 1s]` forces a pause. Numbers, times, prices and acronyms are read out in full, and the **pronunciation dictionary** ("Pauses and pronunciation") fixes a mispronounced word (`FilCutPush = fill-cut-push`). "Studio sound" gives every voice a warmer, cleaner sound. For My voice, pick a **reading style** (Calm narration, Conversation, Energetic promo); with **2 or 3 takes per sentence**, each sentence is checked by automatic transcription and redone if a word is missing or an invented word is added. The model copies the tone of your recording: for a promo, record yourself in a promo tone. The **Tone** menu fills everything in at once: "Deep, documentary, passionate" sets the speed to 1.07×, a more expressive reading, a deeper voice and epic, mysterious music at −24 dB below the voice (a track "with music" as well as the voice alone). Write for the ear: short sentences, careful punctuation.

### Scenes & split screen
**Video → Split into scenes**: add a video, choose “shot changes” (the picture changes), “pauses in speech” (tutorial, podcast, speech filmed in a single shot) or “every N seconds” (fixed-length pieces, each cut moved to the nearest pause), then “Find the scenes”. “Merge scenes shorter than” does not split: it groups scenes that are too short. Click a scene to keep it (✓) or exclude it; ▶ plays it. **Right-click** (or ⋯, or Shift + F10 on the keyboard) opens all options: keep only this one, merge with the previous or next one, split in two, export this scene only, keep all, invert, undo. “Create the video” joins the kept scenes.
**Create → Split screen**: 2 to 4 videos in the same frame (side by side, top / bottom, grid, one large + small ones), in 16:9, 9:16 or 1:1. The preview updates with every setting. Choose the length (shortest, or longest: the others freeze) and the sound (mixed or a single video).

### Small tools
- **Time converter** (Editor → Inspector): type `90`, `1:30`, `1h 2m 3s` or `2.5 min`, then “→ Start” / “→ End”.
- **Video → Video → Short**: turns a video into a 9:16 Short (blurred background, cropped or bars), silences removed.
- **Video → Subtitles**: transcribes an audio or video file to `.srt` and to text, with Whisper.
- **Video → Green screen and cut-out**: removes a green (or blue, or chosen colour) screen with FFmpeg, or cuts out a person without a green screen (AI cut-out on your PC: RobustVideoMatting, or MODNet in FilCutPush Pro). New background: transparent (WebM or PNG, to add to the media library and use as a layer), colour, image, video, or blur (AI cut-out). “Preview” shows the result at the chosen time (checkerboard = transparent).
- **Video → Stabilise**: for a shaky hand-held video; light, medium or strong (as if on a tripod), no black edges thanks to a slight zoom, and a “before / after” video to compare.
- **Video → Remove a logo**: choose the area (quick corner + sliders), check with “Preview”, then remove it from the whole video.
- **Video → FilCutPush logo**: add the FilCutPush logo; its position is stored in the video so it can be removed exactly later.
- **Create → YouTube thumbnail**: a frame of the video with large text, in 16:9 or 9:16.
- **Audio → Reduce noise**: choose the level, listen to 10 s before / after, then clean the file (a video's picture is copied losslessly). In an edit: Settings → Audio → “Noise reduction”.
- **Audio → Extract audio**: the soundtrack of a video as an MP3.

### Screen Record (Windows, Linux X11, Mac)
**Video → Screen Record**.
1. Choose a screen or a window, the microphone (and its **noise reduction**), the computer audio and, if you like,
   the webcam.
2. “Start recording”: you have 3 seconds to bring up the page you want to record.
3. **Pause**: “Pause” button or **Ctrl + Shift + F8**; nothing is captured during the pause. “Resume” restarts after
   3 seconds, the shortcut restarts right away.
4. Stop with the “Stop” button or **Ctrl + Shift + F9** from any window.
5. FilCutPush cuts the moments spent in FilCutPush, shortens long pauses and zooms in on every click.
   The video is saved in `sorties/screen_record`. 9:16 version of your choice: **follow the cursor**, **full screen
   + blurred background**, or **screen on top + webcam below**.
6. “Create a share link”: the link opens on devices on the same Wi-Fi, as long as FilCutPush is open.

**Desktop bar** (“Show the bar on the desktop”): a small bronze bar, always on top. › collapses it. 📷 and 🎥 dim the screen: **drag to choose an area, or click a screen to take all of it** (handy with several screens). 📷 saves the screenshot **and copies it**: paste it right away with Ctrl+V. 🎥 records (with the last settings chosen in FilCutPush) then ■ stops, ⏸ pauses. ▭ chooses a screen, a window or a drawn area, then “Screenshot” or “Record”. ⚙ opens FilCutPush or the folder. Drag it wherever you like. On Windows 10 / 11 it appears neither in videos nor in screenshots.

Linux: X11 (Xorg) session, whole screens; microphone and computer audio through PulseAudio / PipeWire. Mac: whole screens; allow “Screen Recording”, “Microphone”, “Camera” and “Input Monitoring”; for computer audio, install BlackHole (free). Recording a single window is available on Windows only.

### Performance tips
“Preview” renders are 3 to 5 times faster. If you have an NVIDIA card, choose the “nvidia (nvenc)” encoder.
If the GPU encoder fails, the software automatically falls back to the CPU.
""",
    "it": """
### Dove trovare cosa
Il menu (a sinistra, oppure in alto sul telefono) raccoglie tutto in 6 spazi:
- **🎬 Montaggio**: il tuo progetto video (libreria media, timeline, livelli, effetti, impostazioni ed esportazione).
- **✨ Crea**: scene animate, classifica «Top N», schermo diviso, miniatura YouTube, Shorts in serie.
- **🎚️ Audio**: voce fuori campo e clonazione della tua voce, concatena, taglia, sovrapponi, console DJ, effetti
  microfono, doppiaggio (separare voce e sfondo), riduci il rumore, estrai l'audio di un video.
- **🎥 Video**: registra schermo, dividi in scene, green screen e scontorno, stabilizza, video → Short 9:16, sottotitoli (Whisper), rimuovi un logo, logo FilCutPush.
- **📁 I miei file**: tutto ciò che FilCutPush ha creato (cartella `sorties`), dal più recente al più vecchio. Filtra per tipo,
  cartella o nome, guarda o ascolta, apri la cartella, aggiungi il file alla libreria media del Montaggio, oppure usa
  un suono come musica o voce fuori campo del progetto.
- **❓ Aiuto**: questa pagina.

**🏠 Home** (aperta all'avvio): scegli un'attività (Short virale, voce fuori campo, registrare lo schermo,
doppiare un video…) e FilCutPush apre lo strumento giusto; le ultime creazioni si aprono con un clic in «I miei file».
**Tutte le impostazioni sono visibili** (effetti speciali, ritmo, bus effetti, encoder, regolazioni fini delle
voci…); i valori predefiniti sono già buoni.

### Avvio rapido
1. **Libreria media**: importa i tuoi video e immagini (oppure indica una cartella del tuo PC).
2. **Ispettore**: scegli un file, sposta il cursore, imposta inizio e fine, poi aggiungi la clip alla timeline.
   «Ritaglia l'inquadratura» rimuove i bordi (in %) o tiene una zona in formato 9:16, 1:1, 4:5 o 16:9.
3. **Timeline**: modifica direttamente le celle (ordine, velocità da 0,5 a 4, volume da 0 a 2, inquadratura_x 0 = sinistra, 1 = destra).
4. **Impostazioni** a destra, poi **Anteprima rapida** (metà risoluzione, molto veloce) ed **Esporta il video**.

Il montaggio si fa in **4 passaggi** (① Media e timeline, ② Livelli ed effetti, ③ Testi, ④ Suono e ritmo): il
pulsante «Passaggio successivo» in fondo a ogni passaggio va avanti. Sul computer, la colonna di destra (modalità
virale, formato, anteprima, «Esporta il video») resta sullo schermo mentre scorri.

**Timeline visiva** (sopra i passaggi): ogni clip è un blocco con le sue immagini su una traccia; testi, livelli, effetti, suoni, voce fuori campo e musica hanno la propria traccia. Trascina una clip per cambiare l'ordine, tira un bordo per accorciarla, clicca per posizionare il cursore (l'anteprima mostra quel momento), «✂ Taglia» o il tasto S la taglia al cursore, Canc la elimina. Trascina un testo, un livello o un suono per cambiarne il momento, tira i bordi per la durata. − / + fanno zoom, ⤢ mostra tutto il video. La tabella del passaggio ① segue ogni modifica (e viceversa).

### Shorts in serie
**Crea → Shorts in serie**. Prepara un modello (scheda Montaggio → «Salva le impostazioni come modello di serie», oppure uno dei modelli forniti),
poi una tabella CSV in cui **una riga = un video**. Colonne: `id; medias; titre; texte; srt; voix_off; musique; debut; fin; recadrage; intro; outro`. `intro` e `outro`: « Titolo | sottotitolo » di una scena animata di apertura e di chiusura (stile del modello); `musique`: un file, oppure `auto` / `auto:suspense` per una musica generata
(i nomi delle colonne restano in francese). In `medias`, separa i file con `|`, indica un'intera cartella o un motivo come `images/*.jpg`.
Se la riga contiene immagini e una voce fuori campo, le immagini vengono distribuite automaticamente sulla durata della voce.

### Sottotitoli
- **script**: incolla il testo, viene diviso e sincronizzato automaticamente (sulla durata della voce fuori campo, se presente).
- **srt**: un file di sottotitoli esistente (ad esempio esportato dal tuo generatore di voce).
- **whisper**: trascrizione automatica parola per parola, dopo `pip install faster-whisper`.
- **traccia del video**: attiva i sottotitoli già presenti nel file video (MP4, MKV), nella lingua scelta;
  restano sincronizzati anche dopo taglio, cambio di velocità o rimozione dei silenzi.
Accanto al video viene sempre creato un file `.srt`: puoi caricarlo su YouTube.

### Scene animate
**Crea → Scene animate**: **scheda titolo**, **telefono** (il tuo video dentro un telefono), **schermata finale**
(pulsante « Iscriviti » che viene cliccato), **elenco** con spunte, **numeri chiave** che scorrono, **prima / dopo** con
tendina e **domanda shock** parola per parola. Compila i testi (una parola tra \\*asterischi\\* prende il colore
d'accento), guarda l'anteprima, poi « Crea la scena » e « Aggiungi alla timeline ». Con « Usa come intro / finale del
progetto », la scena viene aggiunta automaticamente a ogni render, nel formato del progetto (e nei modelli di serie).

### Musica generata
Impostazioni → Audio → **Musica generata**: calma, ispirante, energica, suspense o epica e misteriosa. Senza diritti, composta sul tuo PC
alla durata esatta del video, e abbassata quando qualcuno parla. « Ascolta 12 s » fa sentire un estratto.

### Livelli e foto animate
- **Immagine o video sovrapposto** (sezione 4): screenshot, sticker, logo o video sopra il montaggio
  (picture-in-picture). Scegli il media dalla libreria, quando appare, la posizione (centro in %), la larghezza e
  l'entrata animata: **dissolvenza**, **salita** o **zoom** (con un leggero rimbalzo). Le immagini opache e i video
  hanno gli angoli arrotondati; il video sovrapposto è muto e va in loop se è troppo corto.
- **Testo animato**: tutti i testi che vuoi, ognuno con i suoi tempi, posizione, dimensione, colore ed entrata.
  Le tabelle restano modificabili (animazione scritta per esteso, « fine » vuota = fino alla fine).
- **Sticker**: clicca su uno sticker della libreria (pulsante Iscriviti, cuore, frecce, WOW, spunta…), scegli
  un'emoji a colori o importa il tuo (PNG, GIF o WebP animato, WebM trasparente). Le animazioni **pulsazione**,
  **rimbalzo** e **oscillazione** fanno muovere lo sticker finché è sullo schermo. Finisce nella tabella delle
  sovrapposizioni.
- **Effetti speciali** (sezione 5): su un passaggio del video, **scossa**, **zoom punch** (zoom rapido su un momento
  forte), **zoom progressivo**, **flash** bianco o nero, **glitch** e filtri (bianco e nero, vintage, colori vivaci,
  cinema, caldo, freddo, vignettatura, sfocato, negativo), con un'intensità da 0,1 a 1. Sticker e testi restano
  nitidi sopra.
- **Ritmo ed effetti sonori** (sezione 6): FilCutPush trova il tempo della musica (BPM) e mette un effetto ogni 1, 2, 4 o
  8 battiti; le immagini fisse possono finire esattamente su un battito. **A ogni taglio**: « zoom alternato »
  (un'inquadratura su due più stretta, stile jump cut) o un effetto breve, più un suono (whoosh, pop, ding, boom,
  salita…). Gli 11 suoni sono creati da FilCutPush, senza diritti; puoi anche metterne uno in un momento preciso o
  importare il tuo.
- **Modalità virale** (in alto a destra): un clic imposta tutto come uno Short: 9:16, gancio animato, sottotitoli
  karaoke, silenzi tagliati, zoom alternato + whoosh, musica energica a tempo, sticker Iscriviti negli ultimi 3
  secondi. Nella tabella delle sovrapposizioni, un inizio negativo (-3) conta dalla fine del video.
- **Movimento delle foto** (Impostazioni → Immagini fisse): zoom avanti o indietro, panoramica, oppure **Ken Burns**
  (zoom lento e spostamento, con un percorso diverso per ogni foto). La colonna « movimento » della timeline regola
  una sola foto.

### Studio audio
Spazio **🎚️ Audio** (sfondo nero). Ogni strumento salva i suoi file nella propria cartella:
`sorties/audio/enchainements`, `sorties/audio/decoupes`, `sorties/audio/superpositions`, `sorties/audio/platine_dj`
e `sorties/audio/effets_micro`; **📁 I miei file** li elenca (filtro «Cartella»), li fa ascoltare e apre ogni cartella.
- **Concatena**: quanti brani vuoi (« Aggiungi brani » ne prende diversi insieme, oppure i suoni della libreria).
  Nella tabella: inizio e fine (compilati da soli con il brano intero, da modificare per tagliare), volume e
  **transizione** verso il brano successivo. Pad: **dissolvenza**, **taglio
  netto**, **isolatore (bass swap)** (i bassi si scambiano di colpo a metà dissolvenza) ed effetti di rilascio:
  **eco** (l'ultimo battito si ripete spegnendosi), **back spin** (riavvolgimento del vinile), **frenata vinile**
  (il disco rallenta fino a fermarsi). **Transizioni a tempo**: tutto cade sui battiti. Clicca su una riga per
  ascoltarla.
- **Taglia**: carica una musica (o l'ultimo file dello Studio) e appare la sua forma d'onda. Trascina sopra per
  scegliere un passaggio, sposta le maniglie di inizio e fine, tocca la forma d'onda per spostare lì la
  riproduzione, oppure scrivi i tempi esatti. I **segnaposto** tagliano il brano in più file. Tre scelte: **tieni
  la selezione**, **taglia ai segnaposto** (un file per pezzo), **togli la selezione** (il resto viene riunito senza
  clic). **Calamita sul battito**: le maniglie cadono sui battiti. Tastiera: I = inizio, O = fine, M = segnaposto,
  frecce = regola. **Invia a Concatena** aggiunge i pezzi alla tabella di Concatena.
- **Sovrapponi**: quante tracce vuoi insieme (musica, voce, ambiente), ritardo, loop; **ducking**: la musica si
  abbassa di circa 13 dB quando parla la voce.
- **Console DJ**: scegli una musica (o il risultato di Concatena o Sovrapponi), avvia l'ascolto e suona i pad.
  **Strumenti** (si toccano): tromba da stadio, sirena, scratch, laser, cassa, clap, rullata, salita, impatto.
  **Effetti** (si tengono premuti): filtro bassi, filtro acuti, flanger, eco, roll (ripetizione del battito),
  trancia. Ogni colpo si scrive in una tabella modificabile a mano. **Aggancia al battito**: tutto cade esattamente
  sul battito. Tastiera: da 1 a 9 per gli strumenti, Q W E R T Y per gli effetti, Spazio = play/pausa.
  **Texture sonore** (tasti da A a L): spazio, shimmer, dub, crush, congela (dalla tua musica); vinile, vento,
  pioggia, rumore in salita (aggiunte). **Bus degli effetti**: Send/Return (l'originale resta intatto, l'effetto si
  aggiunge con i livelli Send e Return e la sua coda risuona dopo il rilascio), Master (l'effetto tratta tutto il
  mix, dosato con Dry/Wet) o Auto (ogni effetto sul suo bus). **Dissolvenza degli effetti**: entrata e uscita
  morbide (da 0,01 a 2 s).
- **Isolatore a 3 bande** (concatena e sovrapponi): tre fader tattili, bassi, medi, acuti, da -26 a +6 dB. Scorri
  con il dito o il mouse, doppio tocco = 0 dB, **KILL** taglia una banda; da tastiera: frecce, 0 = azzera.
- **Effetti microfono e mixaggio**: registra la tua voce nel browser o importa un file, poi scegli un effetto (voce
  da studio, radio, telefono, megafono, robot, eco, grande sala, voce grave, voce acuta, mostro, coro, alieno) e
  regola il mixer: bassi, medi, acuti, compressore, guadagno, riduzione del rumore, velocità.
- Dissolvenze in entrata e in uscita, volume normalizzato (-14 LUFS), MP3 o WAV; **Usa come musica / voce fuori
  campo del progetto** invia il risultato alla scheda Montaggio.

### Classifica
**Crea → Classifica**: uno Short 9:16 «Top N». Importa da 2 a 10 clip (il n. 1 è la prima riga), dai un titolo a ogni posizione e, se vuoi, i crediti della fonte. Scrivi il titolo e spunta le parole da evidenziare, poi scegli una preimpostazione (Neon scuro, Chiaro, Rosso crudo, Podio), un'impaginazione (lista a sinistra, lista in alto, schermo intero, banda) e l'ordine (decrescente: conto alla rovescia, il n. 1 arriva per ultimo). Invio nel titolo va a capo. «Carattere, dimensioni e colori» regola anche un secondo colore di evidenziazione, la posizione del badge (angolo della clip, accanto al titolo, nessuno), il pannello dietro la lista, i numeri colorati (oro, argento, bronzo) e le etichette (dimensione, maiuscolo, corsivo). Il cursore «Posizione mostrata» mostra ogni passaggio; «Anteprima rapida» crea un video leggero, «Esporta» la versione finale in `sorties/classements`. Salva la classifica (`.json`) per riprenderla più tardi o per crearla da riga di comando: `python cli.py classement file.json`.
**Diritti**: usa solo clip di cui hai i diritti o l'autorizzazione, e cita sempre la fonte.

### Voce fuori campo
**Audio → Voce fuori campo**: scrivi il testo (scene separate da `---`), scegli **Piper** (gratuito, offline) o
**ElevenLabs** (la tua chiave API, voci molto naturali e sottotitoli con tempi esatti), poi «Usa nella scheda Montaggio».
In serie, spunta «Crea la voce fuori campo dalla colonna texte». Una scena generata con la voce sbagliata si corregge
in **Audio → Doppiaggio**.
**Audio → Doppiaggio**: ① «Separa voce e sfondo» (Demucs, sul tuo PC: la voce da sola da una parte, la musica e l'ambiente dall'altra, più il video senza la voce); «Trascrivi la voce» dà il testo, che correggi o traduci prima di inviarlo a Voce fuori campo. ② «Posa la nuova voce»: il video è già compilato, la nuova voce viene posata sullo sfondo al momento scelto. La prima separazione installa Demucs (≈ 100 MB se la clonazione della voce è installata, altrimenti ≈ 3 GB). Usa solo video di cui hai i diritti.
**Audio → Voce dell'interprete**: una voce fuori campo tradotta, come in TV: la voce originale resta udibile, più bassa, e una voce sintetica legge la traduzione frase per frase, nel momento in cui viene detta. Trascina il video e i suoi sottotitoli tradotti `.srt` con lo stesso nome (`clip.srt` o `clip.en.srt`; anche più video insieme), scegli una **voce locale** (gratuita, sul tuo PC) o **ElevenLabs** (la tua chiave; una sola richiesta per frase, poi compressa sul tuo PC senza crediti in più; unico motore di FilCutPush Pro). Regola il ritardo dell'interprete (0,4 s), il volume della voce originale (0,2) e l'accelerazione massima (×1,3) per le frasi tradotte più lunghe; «Pronuncia dei nomi» corregge un nome letto male (`Faso = Fasso`). Il risultato (`…_voix_interprete.mp4` e il suo `.srt`) va in `sorties/voix_interprete`, con l'audio a -14 LUFS; il registro segnala le frasi che sforano. Indica la voce sintetica nella descrizione.
**La mia voce (clonazione locale)**: registra da 30 a 60 s della tua voce (stanza silenziosa, tono naturale), crea la voce una volta, poi sceglila come le altre. Tutto resta sul tuo PC; il primo utilizzo installa circa 5 GB. Clona solo la tua voce, o con il consenso della persona.
**Voci più naturali**: ogni frase viene letta separatamente con una pausa adatta alla punteggiatura; `[pause 1s]` forza una pausa. Numeri, orari, prezzi e sigle vengono letti per esteso, e il **dizionario di pronuncia** («Pause e pronuncia») corregge una parola pronunciata male (`FilCutPush = fil-kat-pusc`). «Suono da studio» dà a tutte le voci un suono più caldo e pulito. Per La mia voce, scegli uno **stile di lettura** (Narrazione calma, Conversazione, Promo energica); con **2 o 3 riprese per frase**, ogni frase viene verificata da una trascrizione automatica e rifatta se manca una parola o se ne viene aggiunta una inventata. Il modello imita il tono della tua registrazione: per una promo, registrati con un tono da promo. Il menu **Tono** imposta tutto in un colpo: «Profondo, documentaristico, appassionato» porta la velocità a 1,07×, una lettura più espressiva, una voce più profonda e una musica epica e misteriosa a −24 dB sotto la voce (traccia «con musica» oltre alla sola voce). Scrivi per l'orecchio: frasi brevi, punteggiatura curata.

### Scene e schermo diviso
**Video → Dividi in scene**: aggiungi un video, scegli «cambi di inquadratura» (l'immagine cambia), «pause nel parlato» (tutorial, podcast, discorso ripreso con un'unica inquadratura) o «ogni N secondi» (pezzi di durata fissa, ogni taglio spostato sulla pausa più vicina), poi «Trova le scene». «Unisci le scene più corte di» non divide: raggruppa le scene troppo corte. Clicca su una scena per tenerla (✓) o escluderla; ▶ la riproduce. Il **clic destro** (o ⋯, o Maiusc + F10 da tastiera) apre tutte le opzioni: tieni solo questa, unisci alla precedente o alla successiva, dividi in due, esporta solo questa scena, tieni tutte, inverti, annulla. «Crea il video» mette in fila le scene tenute.
**Crea → Schermo diviso**: da 2 a 4 video nella stessa immagine (affiancati, sopra / sotto, griglia, uno grande + piccoli), in 16:9, 9:16 o 1:1. L'anteprima si aggiorna a ogni impostazione. Scegli la durata (più corto, oppure più lungo: gli altri restano fermi) e l'audio (mix o un solo video).

### Piccoli strumenti
- **Convertitore di tempo** (Montaggio → Ispettore): scrivi `90`, `1:30`, `1h 2m 3s` o `2,5 min`, poi «→ Inizio» / «→ Fine».
- **Video → Video → Short**: trasforma un video in uno Short 9:16 (sfondo sfocato, ritagliato o bande), silenzi tagliati.
- **Video → Sottotitoli**: trascrive un audio o un video in `.srt` e in testo, con Whisper.
- **Video → Green screen e scontorno**: toglie il green screen (o blu, o un colore scelto) con FFmpeg, oppure scontorna una persona senza green screen (scontorno IA sul tuo PC: RobustVideoMatting, o MODNet in FilCutPush Pro). Nuovo sfondo: trasparente (WebM o PNG, da aggiungere alla mediateca e usare come livello), colore, immagine, video o sfocato (scontorno IA). «Anteprima» mostra il risultato al momento scelto (scacchiera = trasparente).
- **Video → Stabilizza**: per un video girato a mano che trema; intensità leggera, media o forte (come su un treppiede), bordi mai neri grazie a un leggero zoom, e un video «prima / dopo» per confrontare.
- **Video → Rimuovi un logo**: scegli la zona (angolo rapido + cursori), controlla con «Anteprima», poi rimuovilo da tutto il video.
- **Video → Logo FilCutPush**: aggiungi il logo FilCutPush; la posizione resta memorizzata nel video per poterlo togliere con precisione.
- **Crea → Miniatura YouTube**: un fotogramma del video con un grande testo, in 16:9 o 9:16.
- **Audio → Riduci il rumore**: scegli il livello, ascolta 10 s prima / dopo, poi pulisci il file (l'immagine di un video viene copiata senza perdita). In un montaggio: Impostazioni → Audio → «Riduzione del rumore».
- **Audio → Estrai l'audio**: la colonna sonora di un video in MP3.

### Screen Record (Windows, Linux X11, Mac)
**Video → Registra schermo**.
1. Scegli uno schermo o una finestra, il microfono (e la sua **riduzione del rumore**), l'audio del computer e, se
   vuoi, la webcam.
2. «Avvia la registrazione»: hai 3 secondi per mostrare la pagina da registrare.
3. **Pausa**: pulsante «Pausa» oppure **Ctrl + Shift + F8**; durante la pausa non viene catturato niente. «Riprendi»
   riparte dopo 3 secondi, la scorciatoia riparte subito.
4. Ferma con il pulsante «Ferma» oppure con **Ctrl + Shift + F9** da qualsiasi finestra.
5. FilCutPush taglia i momenti passati in FilCutPush, accorcia le pause lunghe e fa zoom su ogni clic.
   Il video viene salvato in `sorties/screen_record`. Versione 9:16 a scelta: **segui il cursore**, **schermo intero
   + sfondo sfocato**, oppure **schermo sopra + webcam sotto**.
6. «Crea un link di condivisione»: il link si apre sui dispositivi della stessa rete Wi-Fi, finché FilCutPush è aperto.

**Barra sul desktop** («Mostra la barra sul desktop»): una piccola barra bronzo, sempre in primo piano. › la riduce. 📷 e 🎥 scuriscono lo schermo: **trascina per scegliere una zona, o clicca su uno schermo per prenderlo intero** (comodo con più schermi). 📷 salva la foto **e la copia**: incollala subito con Ctrl+V. 🎥 registra (con le ultime impostazioni scelte in FilCutPush) poi ■ ferma, ⏸ mette in pausa. ▭ sceglie uno schermo, una finestra o una zona disegnata, poi «Foto» o «Registra». ⚙ apre FilCutPush o la cartella. Trascinala dove vuoi. Su Windows 10 / 11 non compare né nei video né nelle foto.

Linux: sessione X11 (Xorg), schermi interi; microfono e audio del computer tramite PulseAudio / PipeWire. Mac: schermi interi; autorizza «Registrazione schermo», «Microfono», «Fotocamera» e «Monitoraggio input»; per l'audio del computer installa BlackHole (gratuito). La scelta di una sola finestra esiste solo su Windows.

### Consigli sulle prestazioni
I rendering «anteprima» sono da 3 a 5 volte più veloci. Se hai una scheda NVIDIA, scegli l'encoder «nvidia (nvenc)».
Se l'encoder GPU non funziona, il programma torna automaticamente alla CPU.
""",
    "es": """
### Dónde encontrar cada cosa
El menú (a la izquierda, o arriba en el teléfono) reúne todo en 6 espacios:
- **🎬 Edición**: tu proyecto de vídeo (biblioteca de medios, línea de tiempo, capas, efectos, ajustes y exportación).
- **✨ Crear**: escenas animadas, clasificación «Top N», pantalla dividida, miniatura de YouTube, Shorts en serie.
- **🎚️ Audio**: voz en off y clonación de tu voz, encadenar, cortar, superponer, mesa de DJ, efectos de micro,
  doblaje (separar voz y fondo), reducir el ruido, extraer el audio de un vídeo.
- **🎥 Vídeo**: grabar pantalla, dividir en escenas, croma y recorte, estabilizar, vídeo → Short 9:16, subtítulos (Whisper), quitar un logo, logo FilCutPush.
- **📁 Mis archivos**: todo lo que FilCutPush ha creado (carpeta `sorties`), del más reciente al más antiguo. Filtra por tipo,
  carpeta o nombre, mira o escucha, abre la carpeta, añade el archivo a la biblioteca de Edición, o usa un sonido como
  música o voz en off del proyecto.
- **❓ Ayuda**: esta página.

**🏠 Inicio** (se abre al arrancar): elige una actividad (Short viral, voz en off, grabar la pantalla, doblar
un vídeo…) y FilCutPush abre la herramienta adecuada; tus últimas creaciones se abren con un clic en «Mis archivos».
**Todos los ajustes están visibles** (efectos especiales, ritmo, buses de efectos, codificador, ajustes finos
de las voces…); los valores por defecto ya son buenos.

### Inicio rápido
1. **Biblioteca de medios**: importa tus vídeos e imágenes (o indica una carpeta de tu PC).
2. **Inspector**: elige un archivo, mueve el cursor, fija el inicio y el final, y añade el fragmento a la línea de tiempo.
   «Recortar el encuadre» quita bordes (en %) o conserva una zona en formato 9:16, 1:1, 4:5 o 16:9.
3. **Línea de tiempo**: edita las celdas directamente (orden, velocidad de 0,5 a 4, volumen de 0 a 2, encuadre_x 0 = izquierda, 1 = derecha).
4. **Ajustes** a la derecha, luego **Vista previa rápida** (media resolución, muy rápida) y **Exportar el vídeo**.

La edición se hace en **4 pasos** (① Medios y línea de tiempo, ② Capas y efectos, ③ Textos, ④ Sonido y ritmo): el
botón «Paso siguiente» al final de cada paso pasa al siguiente. En el ordenador, la columna de la derecha (modo
viral, formato, vista previa, «Exportar el vídeo») se queda en pantalla mientras te desplazas.

**Línea de tiempo visual** (encima de los pasos): cada clip es un bloque con sus imágenes en una pista; textos, capas, efectos, sonidos, la voz en off y la música tienen su propia pista. Arrastra un clip para cambiar el orden, tira de un borde para acortarlo, haz clic para colocar el cursor (la vista previa muestra ese momento), «✂ Cortar» o la tecla S lo corta en el cursor, Supr lo elimina. Arrastra un texto, una capa o un sonido para cambiar su momento y tira de sus bordes para su duración. − / + hacen zoom, ⤢ muestra todo el vídeo. La tabla del paso ① sigue cada cambio (y al revés).

### Shorts en serie
**Crear → Shorts en serie**. Prepara una plantilla (pestaña Edición → «Guardar los ajustes como plantilla de serie», o una de las plantillas incluidas),
y luego una tabla CSV donde **una fila = un vídeo**. Columnas: `id; medias; titre; texte; srt; voix_off; musique; debut; fin; recadrage; intro; outro`. `intro` y `outro`: «Título | subtítulo» de una escena animada de apertura y de cierre (estilo de la plantilla); `musique`: un archivo, o `auto` / `auto:suspense` para una música generada
(los nombres de las columnas se quedan en francés). En `medias`, separa los archivos con `|`, indica una carpeta entera o un patrón como `images/*.jpg`.
Si la fila contiene imágenes y una voz en off, las imágenes se reparten automáticamente durante la voz.

### Subtítulos
- **script**: pega el texto; se divide y se sincroniza automáticamente (con la duración de la voz en off, si la hay).
- **srt**: un archivo de subtítulos existente (por ejemplo, exportado de tu generador de voz).
- **whisper**: transcripción automática palabra por palabra, tras `pip install faster-whisper`.
- **pista del vídeo**: activa los subtítulos ya incluidos en el archivo de vídeo (MP4, MKV), en el idioma elegido;
  se mantienen sincronizados incluso tras cortar, cambiar la velocidad o quitar los silencios.
Siempre se crea un archivo `.srt` junto al vídeo: puedes subirlo a YouTube.

### Escenas animadas
**Crear → Escenas animadas**: **tarjeta de título**, **teléfono** (tu vídeo dentro de un teléfono), **pantalla final**
(botón «Suscribirse» que se pulsa), **lista** con marcas, **cifras clave** que van contando, **antes / después** con
barrido y **pregunta impactante** palabra por palabra. Rellena los textos (una palabra entre \\*asteriscos\\* toma el
color de acento), mira la vista previa y luego «Crear la escena» y «Añadir a la línea de tiempo». Con «Usar como
intro / final del proyecto», la escena se añade automáticamente a cada renderizado, en el formato del proyecto (y en
las plantillas de serie).

### Música generada
Ajustes → Audio → **Música generada**: tranquila, inspiradora, enérgica, suspense o épica y misteriosa. Libre de derechos, compuesta en tu
PC a la duración exacta del vídeo y bajada cuando alguien habla. «Escuchar 12 s» reproduce un fragmento.

### Capas y fotos animadas
- **Imagen o vídeo superpuesto** (sección 4): captura de pantalla, sticker, logo o vídeo encima del montaje
  (picture-in-picture). Elige el medio en la biblioteca, cuándo aparece, la posición (centro en %), el ancho y la
  entrada animada: **fundido**, **subida** o **zoom** (con un ligero rebote). Las imágenes opacas y los vídeos tienen
  esquinas redondeadas; el vídeo superpuesto va sin sonido y en bucle si es demasiado corto.
- **Texto animado**: todos los textos que quieras, cada uno con sus tiempos, posición, tamaño, color y entrada.
  Las tablas siguen siendo editables (animación escrita completa, «fin» vacío = hasta el final).
- **Sticker**: haz clic en un sticker de la biblioteca (botón Suscribirse, corazón, flechas, WOW, marca…), elige
  un emoji en color o importa el tuyo (PNG, GIF o WebP animado, WebM transparente). Las animaciones **pulsación**,
  **rebote** y **balanceo** mueven el sticker mientras está en pantalla. Se añade a la tabla de superposiciones.
- **Efectos especiales** (sección 5): en un tramo del vídeo, **sacudida**, **zoom punch** (zoom rápido en un
  momento clave), **zoom progresivo**, **destello** blanco o negro, **glitch** y filtros (blanco y negro, vintage,
  colores vivos, cine, cálido, frío, viñeta, desenfoque, negativo), con una intensidad de 0,1 a 1. Los stickers y
  los textos quedan nítidos encima.
- **Ritmo y efectos de sonido** (sección 6): FilCutPush encuentra el tempo de la música (BPM) y coloca un efecto cada 1, 2,
  4 u 8 tiempos; las imágenes fijas pueden terminar justo en un tiempo. **En cada corte**: «zoom alterno» (un plano
  de cada dos más cerrado, estilo jump cut) o un efecto breve, y un sonido (whoosh, pop, ding, boom, subida…). Los
  11 sonidos los crea FilCutPush, libres de derechos; también puedes colocar uno en un momento preciso o importar el tuyo.
- **Modo viral** (arriba a la derecha): un clic lo ajusta todo como un Short: 9:16, gancho animado, subtítulos
  karaoke, silencios cortados, zoom alterno + whoosh, música enérgica al ritmo, sticker Suscribirse los últimos 3
  segundos. En la tabla de superposiciones, un inicio negativo (-3) cuenta desde el final del vídeo.
- **Movimiento de las fotos** (Ajustes → Imágenes fijas): acercar o alejar, paneo, o **Ken Burns** (zoom lento y
  desplazamiento, con un recorrido distinto para cada foto). La columna «movimiento» de la línea de tiempo ajusta
  una sola foto.

### Estudio de audio
Espacio **🎚️ Audio** (fondo negro). Cada herramienta guarda sus archivos en su carpeta:
`sorties/audio/enchainements`, `sorties/audio/decoupes`, `sorties/audio/superpositions`, `sorties/audio/platine_dj`
y `sorties/audio/effets_micro`; **📁 Mis archivos** los lista (filtro «Carpeta»), los reproduce y abre cada carpeta.
- **Encadenar**: tantas pistas como quieras («Añadir pistas» acepta varias a la vez, o los sonidos de la
  biblioteca). En la tabla: inicio y fin (se rellenan solos con la pista entera, cámbialos para recortar), volumen y
  **transición** a la pista siguiente. Pads: **fundido**, **corte
  seco**, **aislador (bass swap)** (los graves se intercambian de golpe a mitad del fundido) y efectos de salida:
  **eco** (el último tiempo se repite apagándose), **back spin** (rebobinado del vinilo), **frenado de vinilo** (el
  disco se frena hasta pararse). **Transiciones al ritmo**: todo cae en los tiempos. Haz clic en una fila para
  escucharla.
- **Cortar**: carga una canción (o el último archivo del Estudio) y aparece su forma de onda. Arrastra encima para
  elegir un fragmento, mueve las asas de inicio y fin, toca la forma de onda para llevar ahí la reproducción, o
  escribe los tiempos exactos. Las **marcas** cortan la pista en varios archivos. Tres opciones: **conservar la
  selección**, **cortar en las marcas** (un archivo por trozo), **quitar la selección** (el resto se vuelve a unir sin
  chasquido). **Imán en el tiempo**: las asas caen en los tiempos. Teclado: I = inicio, O = fin, M = marca,
  flechas = ajustar. **Enviar a Encadenar** añade los trozos a la tabla de Encadenar.
- **Superponer**: tantas pistas como quieras a la vez (música, voz, ambiente), desfase, bucle; **ducking**: la
  música baja unos 13 dB cuando habla la voz.
- **Mesa de DJ**: elige una canción (o el resultado de Encadenar o Superponer), pulsa reproducir y toca los pads.
  **Instrumentos** (se tocan): bocina de estadio, sirena, scratch, láser, bombo, palmada, redoble, subida, impacto.
  **Efectos** (se mantienen pulsados): filtro de graves, filtro de agudos, flanger, eco, roll (repetición del
  tiempo), cortador. Cada golpe se anota en una tabla que puedes editar a mano. **Ajustar al tiempo**: todo cae
  justo en el tiempo. Teclado: 1 a 9 para los instrumentos, Q W E R T Y para los efectos, Espacio = reproducir/pausa.
  **Texturas sonoras** (teclas A a L): espacio, shimmer, dub, crush, congelar (de tu canción); vinilo, viento,
  lluvia, ruido ascendente (añadidas). **Bus de efectos**: Send/Return (el original queda intacto, el efecto se suma
  con sus niveles Send y Return y su cola suena tras soltar), Master (el efecto procesa toda la mezcla, dosificado
  con Dry/Wet) o Auto (cada efecto en su bus). **Fundido de los efectos**: entrada y salida suaves (0,01 a 2 s).
- **Aislador de 3 bandas** (encadenar y superponer): tres faders táctiles, graves, medios, agudos, de -26 a +6 dB.
  Desliza con el dedo o el ratón, doble toque = 0 dB, **KILL** corta una banda; con el teclado: flechas, 0 = reinicio.
- **Efectos de micro y mezcla**: graba tu voz en el navegador o importa un archivo, elige un efecto (voz de estudio,
  radio, teléfono, megáfono, robot, eco, sala grande, voz grave, voz aguda, monstruo, coro, alienígena) y ajusta la
  mesa: graves, medios, agudos, compresor, ganancia, reducción de ruido, velocidad.
- Fundidos de entrada y salida, volumen normalizado (-14 LUFS), MP3 o WAV; **Usar como música / voz en off del
  proyecto** envía el resultado a la pestaña Edición.

### Clasificación
**Crear → Clasificación**: un Short 9:16 «Top N». Importa de 2 a 10 clips (el n.º 1 es la primera fila), da un título a cada puesto y, si quieres, el crédito de la fuente. Escribe el título y marca las palabras a resaltar; luego elige un preajuste (Neón oscuro, Claro, Rojo crudo, Podio), un diseño (lista a la izquierda, lista arriba, pantalla completa, banda superior) y el orden (descendente: cuenta atrás, el n.º 1 sale el último). Intro en el título hace un salto de línea. «Fuente, tamaños y colores» también ajusta un segundo color de resaltado, la posición de la insignia (esquina del clip, junto al título, ninguno), el panel detrás de la lista, los números de colores (oro, plata, bronce) y las etiquetas (tamaño, mayúsculas, cursiva). El cursor «Puesto mostrado» muestra cada paso; «Vista previa rápida» crea un vídeo ligero y «Exportar» la versión final en `sorties/classements`. Guarda la clasificación (`.json`) para retomarla más tarde o para crearla desde la línea de comandos: `python cli.py classement archivo.json`.
**Derechos**: usa solo clips de los que tengas los derechos o la autorización, y cita siempre la fuente.

### Voz en off
**Audio → Voz en off**: escribe el texto (escenas separadas por `---`), elige **Piper** (gratis, sin conexión) o
**ElevenLabs** (tu clave API, voces muy naturales y subtítulos con tiempos exactos), y luego «Usar en la pestaña Edición».
En serie, marca «Crear la voz en off a partir de la columna texte». Una escena generada con la voz equivocada se corrige
en **Audio → Doblaje**.
**Audio → Doblaje**: ① «Separar voz y fondo» (Demucs, en tu PC: la voz sola por un lado, la música y el ambiente por otro, más el vídeo sin la voz); «Transcribir la voz» da el texto, que corriges o traduces antes de enviarlo a Voz en off. ② «Colocar la voz nueva»: el vídeo ya está rellenado y la voz nueva se coloca sobre el fondo en el momento elegido. La primera separación instala Demucs (≈ 100 MB si la clonación de voz está instalada, si no ≈ 3 GB). Usa solo vídeos de los que tengas los derechos.
**Audio → Voz de intérprete**: una voz en off traducida, como en la televisión: la voz original sigue sonando, más baja, y una voz sintética lee la traducción frase por frase, en el momento en que se dice. Arrastra el vídeo y sus subtítulos traducidos `.srt` con el mismo nombre (`clip.srt` o `clip.en.srt`; varios vídeos a la vez si quieres), elige una **voz local** (gratis, en tu PC) o **ElevenLabs** (tu clave; una sola petición por frase, luego ajustada en tu PC sin créditos extra; único motor de FilCutPush Pro). Ajusta el retraso del intérprete (0,4 s), el volumen de la voz original (0,2) y la aceleración máxima (×1,3) para las frases traducidas más largas; «Pronunciación de los nombres» corrige un nombre mal leído (`Faso = Fasso`). El resultado (`…_voix_interprete.mp4` y su `.srt`) va a `sorties/voix_interprete`, con el sonido a -14 LUFS; el registro señala las frases que se desbordan. Indica la voz sintética en la descripción.
**Mi voz (clonación local)**: graba de 30 a 60 s de tu voz (habitación tranquila, tono natural), crea la voz una vez y elígela como cualquier otra. Todo se queda en tu PC; el primer uso instala unos 5 GB. Clona solo tu voz, o con el consentimiento de la persona.
**Voces más naturales**: cada frase se lee por separado con una pausa adaptada a su puntuación; `[pause 1s]` fuerza una pausa. Números, horas, precios y siglas se leen en letras, y el **diccionario de pronunciación** («Pausas y pronunciación») corrige una palabra mal dicha (`FilCutPush = fil-kat-push`). «Sonido de estudio» da a todas las voces un sonido más cálido y limpio. Para Mi voz, elige un **estilo de lectura** (Narración tranquila, Conversación, Promo enérgica); con **2 o 3 tomas por frase**, cada frase se verifica con una transcripción automática y se rehace si falta una palabra o se añade una inventada. El modelo imita el tono de tu grabación: para una promo, grábate con tono de promo. El menú **Tono** lo rellena todo de una vez: «Grave, documental, apasionado» pone la velocidad a 1,07×, una lectura más expresiva, una voz más grave y una música épica y misteriosa a −24 dB bajo la voz (pista «con música» además de la voz sola). Escribe para el oído: frases cortas, puntuación cuidada.

### Escenas y pantalla dividida
**Vídeo → Dividir en escenas**: añade un vídeo, elige «cambios de plano» (la imagen cambia), «pausas al hablar» (tutorial, pódcast, discurso grabado en un solo plano) o «cada N segundos» (trozos de duración fija, cada corte movido a la pausa más cercana) y luego «Buscar las escenas». «Unir las escenas más cortas que» no divide: agrupa las escenas demasiado cortas. Haz clic en una escena para conservarla (✓) o excluirla; ▶ la reproduce. El **clic derecho** (o ⋯, o Mayús + F10 con el teclado) abre todas las opciones: conservar solo esta, unir con la anterior o la siguiente, cortar en dos, exportar solo esta escena, conservar todas, invertir, deshacer. «Crear el vídeo» une las escenas conservadas.
**Crear → Pantalla dividida**: de 2 a 4 vídeos en la misma imagen (lado a lado, arriba / abajo, cuadrícula, una grande + pequeñas), en 16:9, 9:16 o 1:1. La vista previa se actualiza con cada ajuste. Elige la duración (el más corto, o el más largo: los demás se congelan) y el sonido (mezcla o un solo vídeo).

### Pequeñas herramientas
- **Conversor de tiempo** (Edición → Inspector): escribe `90`, `1:30`, `1h 2m 3s` o `2,5 min`, y luego «→ Inicio» / «→ Fin».
- **Vídeo → Vídeo → Short**: convierte un vídeo en un Short 9:16 (fondo desenfocado, recortado o bandas), sin silencios.
- **Vídeo → Subtítulos**: transcribe un audio o un vídeo a `.srt` y a texto, con Whisper.
- **Vídeo → Croma y recorte**: quita el croma verde (o azul, o un color elegido) con FFmpeg, o recorta a una persona sin croma (recorte IA en tu PC: RobustVideoMatting, o MODNet en FilCutPush Pro). Nuevo fondo: transparente (WebM o PNG, para añadir a la mediateca y usar como capa), color, imagen, vídeo o desenfoque (recorte IA). «Vista previa» muestra el resultado en el momento elegido (damero = transparente).
- **Vídeo → Estabilizar**: para un vídeo grabado a mano que tiembla; intensidad ligera, media o fuerte (como en un trípode), sin bordes negros gracias a un ligero zoom, y un vídeo «antes / después» para comparar.
- **Vídeo → Quitar un logo**: elige la zona (esquina rápida + controles), compruébalo con «Vista previa» y quítalo de todo el vídeo.
- **Vídeo → Logo FilCutPush**: añade el logo de FilCutPush; su posición se guarda en el vídeo para poder quitarlo con precisión.
- **Crear → Miniatura de YouTube**: un fotograma del vídeo con un texto grande, en 16:9 o 9:16.
- **Audio → Reducir el ruido**: elige el nivel, escucha 10 s antes / después y limpia el archivo (la imagen de un vídeo se copia sin pérdida). En un montaje: Ajustes → Audio → «Reducción de ruido».
- **Audio → Extraer el audio**: la banda sonora de un vídeo en MP3.

### Screen Record (Windows, Linux X11, Mac)
**Vídeo → Grabar pantalla**.
1. Elige una pantalla o una ventana, el micrófono (y su **reducción de ruido**), el audio del ordenador y, si
   quieres, la webcam.
2. «Iniciar la grabación»: tienes 3 segundos para mostrar la página que quieres grabar.
3. **Pausa**: botón «Pausa» o **Ctrl + Shift + F8**; no se captura nada durante la pausa. «Reanudar» vuelve a empezar
   tras 3 segundos, el atajo vuelve a empezar al instante.
4. Detén con el botón «Detener» o con **Ctrl + Shift + F9** desde cualquier ventana.
5. FilCutPush recorta los momentos pasados en FilCutPush, acorta las pausas largas y hace zoom en cada clic.
   El vídeo se guarda en `sorties/screen_record`. Versión 9:16 a elegir: **seguir el cursor**, **pantalla completa
   + fondo desenfocado**, o **pantalla arriba + webcam abajo**.
6. «Crear un enlace para compartir»: el enlace se abre en los dispositivos de la misma Wi-Fi, mientras FilCutPush esté abierto.

**Barra en el escritorio** («Mostrar la barra en el escritorio»): una pequeña barra bronce, siempre en primer plano. › la reduce. 📷 y 🎥 oscurecen la pantalla: **arrastra para elegir una zona, o haz clic en una pantalla para tomarla entera** (práctico con varias pantallas). 📷 guarda la captura **y la copia**: pégala enseguida con Ctrl+V. 🎥 graba (con los últimos ajustes elegidos en FilCutPush) y luego ■ detiene, ⏸ pausa. ▭ elige una pantalla, una ventana o una zona dibujada, y luego «Captura» o «Grabar». ⚙ abre FilCutPush o la carpeta. Arrástrala donde quieras. En Windows 10 / 11 no aparece ni en los vídeos ni en las capturas.

Linux: sesión X11 (Xorg), pantallas completas; micrófono y audio del ordenador mediante PulseAudio / PipeWire. Mac: pantallas completas; autoriza «Grabación de pantalla», «Micrófono», «Cámara» y «Monitorización de entrada»; para el audio del ordenador, instala BlackHole (gratis). Grabar una sola ventana solo es posible en Windows.

### Consejos de rendimiento
Los renderizados de «vista previa» son de 3 a 5 veces más rápidos. Si tienes una tarjeta NVIDIA, elige el codificador «nvidia (nvenc)».
Si el codificador GPU falla, el programa vuelve automáticamente a la CPU.
""",
}

_TABLES: dict[str, dict[str, str]] = {code: {} for code in LANGS if code != DEFAULT_LANG}
for _fr, *_others in _STRINGS:
    for _code, _txt in zip(("en", "it", "es"), _others):
        _TABLES[_code][_fr] = _txt


def _(text: str, /, **kw) -> str:   # « / » : un champ {text} reste possible
    """Traduit `text` (français) dans la langue active, puis remplit les champs {nom}."""
    lang = LANG.get()
    out = _TABLES.get(lang, {}).get(text, text)
    return out.format(**kw) if kw else out


def translations(text: str) -> list[str]:
    """Toutes les traductions d'un texte français (pour relire une valeur saisie dans n'importe quelle langue)."""
    return [t[text] for t in _TABLES.values() if text in t]


def opts(values) -> list[tuple[str, str]]:
    """Choix traduits pour Radio/Dropdown : on affiche la traduction, la valeur reste en français."""
    return [(_(v), v) for v in values]


def help_text() -> str:
    return HELP.get(LANG.get(), HELP[DEFAULT_LANG])


def help_sections(lang: str | None = None) -> list[tuple[str, str]]:
    """L'aide découpée en sections (titre, texte Markdown), dans le même ordre pour toutes les langues."""
    text = HELP.get(lang or LANG.get(), HELP[DEFAULT_LANG])
    out = []
    for block in text.split("\n### ")[1:]:
        title, _sep, body = block.partition("\n")
        out.append((title.strip(), body.strip()))
    return out


def pick_lang(accept_language: str | None) -> str:
    """Choisit la langue d'après l'en-tête Accept-Language du navigateur."""
    for part in (accept_language or "").split(","):
        code = part.split(";")[0].strip().lower()[:2]
        if code in LANGS:
            return code
    return "en"
