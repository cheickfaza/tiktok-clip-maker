# 🎬 TikTok Clip Maker v2.0

Transformez vos vidéos longues (films d'horreur, documentaires true crime, etc.) en clips TikTok viraux automatiquement !

## ✨ Fonctionnalités

- 📱 **Format vertical TikTok** (9:16 - 1080x1920)
- ✂️ **Découpe automatique** en segments de 15s à 120s
- 📝 **Sous-titres stylisés** (texte blanc avec contour noir)
- 🎵 **Musique de fond** avec ducking automatique
- 🎞️ **Transitions** (zoom in au début, fondu à la fin)
- 📊 **Overlay texte** "Partie X/Y" et titre accrocheur
- 🏷️ **Génération automatique** de descriptions avec hashtags
- 🖥️ **Interface graphique** intuitive (tkinter)
- ⚡ **Mode ligne de commande** pour automatisation

## 📋 Pré-requis

### Obligatoires
- **Python 3.7** or supérieur
- **FFmpeg** installé et accessible dans le PATH

### Optionnels (pour transcription audio)
- `SpeechRecognition`
- `pydub`

## 🚀 Installation

### 1. Installer FFmpeg

**Linux (Debian/Ubuntu) :**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS :**
```bash
brew install ffmpeg
```

**Windows :**
1. Téléchargez FFmpeg depuis [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extrayez l'archive
3. Ajoutez le dossier `bin` au PATH système

### 2. Vérifier l'installation
```bash
ffmpeg -version
ffprobe -version
```

### 3. (Optionnel) Installer les dépendances pour la transcription
```bash
pip install SpeechRecognition pydub
```

## 💻 Utilisation

### Mode Interface Graphique (Recommandé)

```bash
python tiktok_clip_maker.py
```

L'interface vous guide étape par étape :
1. Sélectionnez votre vidéo source
2. Choisissez la durée des clips (15s, 30s, 60s, etc.)
3. Sélectionnez le format (9:16, 4:5)
4. Choisissez la catégorie (horror, truecrime)
5. Personnalisez le titre accrocheur
6. (Optionnel) Ajoutez une musique de fond
7. Cliquez sur "Démarrer la création"

### Mode Ligne de Commande

```bash
python tiktok_clip_maker.py -i video.mp4 -d 60 -o output/
```

#### Options complètes :

| Option | Description | Défaut |
|--------|-------------|--------|
| `-i, --input` | Chemin de la vidéo source | Requis |
| `-o, --output` | Dossier de sortie | `output_tiktok` |
| `-d, --duration` | Durée par clip (15/30/45/60/90/120) | `60` |
| `-f, --format` | Format de sortie | `9:16 (1080x1920)` |
| `-c, --category` | Catégorie (horror/truecrime) | `horror` |
| `-t, --title` | Titre accrocheur | Titre par défaut |
| `-m, --music` | Musique de fond (optionnel) | Aucun |
| `--no-subtitles` | Désactive les sous-titres | Activé |
| `--remove-silence` | Supprime les parties silencieuses | Désactivé |

#### Exemples :

```bash
# Clip de 30 secondes avec musique de fond
python tiktok_clip_maker.py -i film_horreur.mp4 -d 30 -m musique.mp3

# Format 720x1280 pour économie d'espace
python tiktok_clip_maker.py -i documentary.mkv -d 60 -f "9:16 (720x1280)"

# Catégorie true crime
python tiktok_clip_maker.py -i crime_story.mp4 -c truecrime -d 45
```

## 📁 Structure des fichiers générés

```
output_tiktok/
├── nom_video_part001_TIKTOK.mp4
├── nom_video_part002_TIKTOK.mp4
├── nom_video_part003_TIKTOK.mp4
└── description.txt
```

### Fichier `description.txt`

Contient pour chaque clip :
- Légende suggérée
- Description détaillée
- Hashtags recommandés
- Call-to-action
- Conseils de publication

## 🎨 Titres accrocheurs prédéfinis

Le script inclut 10 titres optimisés pour l'engagement :

- ⚠️ L'histoire la plus terrifiante ⚠️
- 😱 VOUS N'ÊTES PAS PRÊTS 😱
- 🔪 Le secret le plus sombre 🔪
- 💀 À ne pas regarder seul(e) 💀
- 👻 Cette histoire hante Internet 👻
- 🩸 Sang froid garanti 🩸
- 🌑 Les ténèbres vous attendent 🌑
- ⚰️ Dernier avertissement ⚰️
- 🎭 Le masque tombe... 🎭
- 🕯️ Lumière sur l'horreur 🕯️

## 🏷️ Hashtags par catégorie

### Horror
`#horror #scary #creepy #horrorstories #scarystories #paranormal #ghost #haunted #nightmare #fear`

### True Crime
`#truecrime #crime #mystery #detective #investigation #coldcase #murder #criminal #forensic #justice`

### Généraux (toujours inclus)
`#fyp #foryou #viral #trending #tiktok #storytime #mustwatch`

## ⚙️ Paramètres techniques

### Format vidéo de sortie
- **Codec** : H.264 (libx264)
- **CRF** : 23 (qualité moyenne)
- **Preset** : fast
- **Audio** : AAC 128k
- **Faststart** : activé (lecture progressive)

### Filtres appliqués
1. **Crop** : Recadrage intelligent au centre
2. **Scale** : Redimensionnement vers le format cible
3. **Zoompan** : Effet de zoom progressif
4. **Subtitles** : Incrustation des sous-titres
5. **Drawtext** : Overlay texte (partie et titre)
6. **Fade** : Fondu de fin (2 secondes)

## 🛠️ Dépannage

### FFmpeg n'est pas trouvé
```bash
# Linux
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows - vérifier le PATH
echo $PATH  # Linux/macOS
echo %PATH%  # Windows
```

### Erreur de transcription audio
Si la transcription automatique échoue, le script utilise des sous-titres de démonstration. Pour activer la transcription :
```bash
pip install SpeechRecognition pydub
```

### Clips trop longs à générer
Réduisez la durée des clips ou utilisez un preset plus rapide :
- Modifiez `-crf 23` en `-crf 28` dans le code (qualité inférieure, plus rapide)
- Modifiez `-preset fast` en `-preset ultrafast`

### Qualité insuffisante
Augmentez la qualité :
- Modifiez `-crf 23` en `-crf 18` (qualité supérieure, fichier plus lourd)

## 📝 Licence

MIT License - Utilisez librement !

## 🤝 Contribution

Les améliorations sont les bienvenues :
- Support de nouveaux formats
- Transcription audio améliorée
- Détection automatique des scènes
- Templates de sous-titres personnalisables

## 📧 Contact

Pour toute question ou suggestion, ouvrez une issue sur le dépôt.

---

**⚠️ Important** : Assurez-vous d'avoir les droits nécessaires pour modifier et redistribuer le contenu vidéo que vous traitez.