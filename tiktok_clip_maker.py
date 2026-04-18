#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
                    TIKTOK CLIP MAKER PRO - Version 5.0
═══════════════════════════════════════════════════════════════════════════════

Application professionnelle de création de clips TikTok
Interface moderne, fullscreen, design sombre avec accents rouge/orange

PRÉ-REQUIS : Python 3.10+ | FFmpeg | customtkinter | Pillow
═══════════════════════════════════════════════════════════════════════════════
"""

import os
import sys
import subprocess
import json
import math
import threading
import queue
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageDraw, ImageFont


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION - DESIGN SYSTEM
# ═══════════════════════════════════════════════════════════════════════════════

# Configuration customtkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# Couleurs personnalisées
class Colors:
    BG_PRIMARY = "#0F0F0F"       # Fond principal
    BG_SECONDARY = "#1A1A1A"     # Fond secondaire
    BG_CARD = "#252525"          # Fond des cartes
    BG_INPUT = "#2A2A2A"         # Fond des inputs
    BG_HOVER = "#333333"         # Hover

    ACCENT_PRIMARY = "#FF3B30"   # Rouge TikTok
    ACCENT_SECONDARY = "#FF9500" # Orange
    ACCENT_GRADIENT = ("#FF3B30", "#FF9500")

    TEXT_PRIMARY = "#FFFFFF"
    TEXT_SECONDARY = "#B0B0B0"
    TEXT_MUTED = "#666666"

    SUCCESS = "#34C759"
    WARNING = "#FF9500"
    ERROR = "#FF3B30"
    INFO = "#0A84FF"

    BORDER = "#333333"
    BORDER_FOCUS = "#FF3B30"

# Durées disponibles
CLIP_DURATIONS = [15, 30, 45, 60, 90, 120]

# Catégories
CATEGORIES = {
    "👻 Horreur": "horror",
    "🔪 True Crime": "truecrime",
    "🧠 Psychologie": "psychology",
    "👽 Paranormal": "paranormal",
    "🎨 Dessins Animés": "cartoon",
    "🤣 Humour": "funny",
}

# Titres accrocheurs
HOOK_TITLES = [
    # Horreur
    "⚠️ L'histoire la plus terrifiante ⚠️",
    "😱 VOUS N'ÊTES PAS PRÊTS 😱",
    "🔪 Le secret le plus sombre 🔪",
    "💀 À ne pas regarder seul(e) 💀",
    "👻 Cette histoire hante Internet 👻",
    "🩸 Sang froid garanti 🩸",
    "🌑 Les ténèbres vous attendent 🌑",
    "⚰️ Dernier avertissement ⚰️",
    # Dessins Animés / Fun
    "🎨 Le dessin animé le plus DRÔLE 🎨",
    "😂 Vous allez adorer ce moment 😂",
    "🦊 Comme dans Zootopie ! 🦊",
    "✨ La scène la plus mignonne ✨",
    "🎬 Quand l'animation devient magique 🎬",
    "🤣 Fou rire garanti 🤣",
    "🎭 Le twist inattendu 🎭",
    "🌟 À partager sans modération 🌟",
]

# Hashtags
HASHTAGS = {
    "horror": ["#horror", "#scary", "#creepy", "#horrorstories", "#scarystories", "#paranormal", "#ghost", "#haunted"],
    "truecrime": ["#truecrime", "#crime", "#mystery", "#detective", "#investigation", "#coldcase", "#murder", "#criminal"],
    "psychology": ["#psychology", "#mindgames", "#psychological", "#thriller", "#suspense", "#mentalhealth", "#dark", "#manipulation"],
    "paranormal": ["#paranormal", "#supernatural", "#ghost", "#haunted", "#poltergeist", "#demon", "#spirit", "#unexplained"],
    "cartoon": ["#cartoon", "#animation", "#disney", "#pixar", "#zootopia", "#funny", "#cute", "#animated", "#movies", "#film"],
    "funny": ["#funny", "#comedy", "#humor", "#meme", "#lol", "#funnymemes", "#comedy", "#joke", "#laugh", "#viral"],
}

# Légendes
LEGENDS = [
    "🎬 {title} - Partie 1/{total}",
    "🔥 La suite est incroyable... Partie {num}/{total}",
    "😱 Ça se corse! Partie {num}/{total}",
    "⚡ Ne manquez pas la suite! Partie {num}/{total}",
]

# Descriptions
DESCRIPTIONS = {
    "horror": [
        "Préparez-vous à avoir peur... Cette histoire va vous hanter pendant des jours!",
        "Vous n'allez pas dormir cette nuit... L'ambiance est glaciale!",
        "Une des histoires les plus terrifiantes jamais racontées!",
    ],
    "truecrime": [
        "Une affaire criminelle qui défie l'entendement. La vérité est parfois plus étrange...",
        "Les détails de cette enquête vont vous choquer!",
        "Plongez dans les coulisses d'une enquête hors du commun!",
    ],
    "psychology": [
        "Les mécanismes de l'esprit humain n'ont jamais été aussi fascinants...",
        "Comprendre la psychologie derrière les actes les plus sombres!",
        "Une plongée au cœur de la psyché humaine!",
    ],
    "paranormal": [
        "Des phénomènes inexplicables qui défient la science...",
        "Témoignages troublants de rencontres surnaturelles!",
        "L'inexplicable prend vie dans cette histoire!",
    ],
    "cartoon": [
        "🎨 Plongez dans un univers d'animation magique ! Les détails sont incroyables !",
        "✨ Comme dans les meilleurs films d'animation ! Une vraie merveille visuelle !",
        "🦊 L'animation est si fluide et expressive ! On s'y croirait !",
    ],
    "funny": [
        "🤣 Attention, fou rire garanti ! Vous n'allez pas pouvoir vous arrêter !",
        "😂 Le moment le plus drôle que vous verrez aujourd'hui ! Partagez sans hésiter !",
        "💀 Je suis mort de rire ! C'est tellement inattendu !",
    ],
}


# ═══════════════════════════════════════════════════════════════════════════════
# COMPOSANTS UI PERSONNALISÉS
# ═══════════════════════════════════════════════════════════════════════════════

class ModernCard(ctk.CTkFrame):
    """Carte moderne avec ombre et bordures arrondies."""
    def __init__(self, master, **kwargs):
        # Extraire height si présent pour éviter conflit
        h = kwargs.pop('height', None)
        if h is not None:
            super().__init__(master, fg_color=Colors.BG_CARD, corner_radius=15, height=h, **kwargs)
        else:
            super().__init__(master, fg_color=Colors.BG_CARD, corner_radius=15, **kwargs)


class ModernButton(ctk.CTkButton):
    """Bouton moderne avec dégradé."""
    def __init__(self, master, text="", command=None, primary=False, **kwargs):
        # Définir height par défaut seulement si non spécifié
        if 'height' not in kwargs:
            kwargs['height'] = 45 if primary else 40
        if primary:
            super().__init__(master, text=text, command=command,
                           fg_color=Colors.ACCENT_PRIMARY,
                           hover_color=Colors.ACCENT_SECONDARY,
                           corner_radius=10,
                           font=ctk.CTkFont(size=14, weight="bold"),
                           **kwargs)
        else:
            super().__init__(master, text=text, command=command,
                           fg_color=Colors.BG_HOVER,
                           hover_color=Colors.BG_INPUT,
                           corner_radius=10,
                           font=ctk.CTkFont(size=12),
                           **kwargs)


class ModernEntry(ctk.CTkEntry):
    """Champ de saisie moderne."""
    def __init__(self, master, **kwargs):
        if 'height' not in kwargs:
            kwargs['height'] = 40
        super().__init__(master, fg_color=Colors.BG_INPUT,
                        border_color=Colors.BORDER,
                        border_width=1,
                        text_color=Colors.TEXT_PRIMARY,
                        placeholder_text_color=Colors.TEXT_MUTED,
                        corner_radius=8,
                        **kwargs)


class ModernLabel(ctk.CTkLabel):
    """Label moderne."""
    def __init__(self, master, text="", **kwargs):
        super().__init__(master, text=text,
                        text_color=Colors.TEXT_PRIMARY,
                        font=ctk.CTkFont(size=12),
                        **kwargs)


class ModernProgressBar(ctk.CTkProgressBar):
    """Barre de progression avec dégradé."""
    def __init__(self, master, **kwargs):
        if 'height' not in kwargs:
            kwargs['height'] = 8
        super().__init__(master, progress_color=Colors.ACCENT_PRIMARY,
                        fg_color=Colors.BG_INPUT,
                        corner_radius=5,
                        **kwargs)
        self.set(0)


class DurationChip(ctk.CTkButton):
    """Bouton en forme de chip pour la durée."""
    def __init__(self, master, duration, selected=False, command=None, **kwargs):
        self.duration = duration
        self.selected = selected
        self.command = command
        self.master_ref = master

        if 'height' not in kwargs:
            kwargs['height'] = 36
        if 'width' not in kwargs:
            kwargs['width'] = 70
        super().__init__(master, text=f"{duration}s",
                        command=lambda: self._on_click(),
                        corner_radius=20,
                        font=ctk.CTkFont(size=12, weight="bold" if selected else "normal"),
                        **kwargs)

        self._update_style()

    def _on_click(self):
        self.selected = True
        self._update_style()
        if self.command:
            self.command(self.duration)

    def _update_style(self):
        if self.selected:
            self.configure(fg_color=Colors.ACCENT_PRIMARY,
                          hover_color=Colors.ACCENT_SECONDARY,
                          text_color=Colors.TEXT_PRIMARY,
                          font=ctk.CTkFont(size=12, weight="bold"))
        else:
            self.configure(fg_color=Colors.BG_INPUT,
                          hover_color=Colors.BG_HOVER,
                          text_color=Colors.TEXT_SECONDARY,
                          font=ctk.CTkFont(size=12, weight="normal"))

    def deselect(self):
        self.selected = False
        self._update_style()


class DropZone(ctk.CTkFrame):
    """Zone de drag & drop."""
    def __init__(self, master, text="Glissez-déposez ici", icon="📁", command=None, height=120, **kwargs):
        super().__init__(master, fg_color=Colors.BG_INPUT,
                        corner_radius=15,
                        border_width=2,
                        border_color=Colors.BORDER,
                        height=height,
                        **kwargs)

        self.command = command
        self.hovered = False

        # Icone
        self.icon_label = ctk.CTkLabel(self, text=icon, font=ctk.CTkFont(size=36))
        self.icon_label.pack(pady=(20, 5))

        # Texte
        self.text_label = ctk.CTkLabel(self, text=text,
                                      text_color=Colors.TEXT_MUTED,
                                      font=ctk.CTkFont(size=12))
        self.text_label.pack()

        # Binding
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, event):
        self.hovered = True
        self.configure(border_color=Colors.ACCENT_PRIMARY)

    def _on_leave(self, event):
        self.hovered = False
        self.configure(border_color=Colors.BORDER)

    def set_file(self, filename):
        """Affiche le fichier sélectionné."""
        self.icon_label.configure(text="✅")
        self.text_label.configure(text=os.path.basename(filename),
                                 text_color=Colors.SUCCESS)


# ═══════════════════════════════════════════════════════════════════════════════
# UTILITAIRES FFmpeg
# ═══════════════════════════════════════════════════════════════════════════════

class FFmpegUtils:
    @staticmethod
    def check_ffmpeg() -> bool:
        try:
            result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, timeout=10)
            return result.returncode == 0
        except:
            return False

    @staticmethod
    def get_video_info(video_path: str) -> Optional[dict]:
        cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", video_path]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return json.loads(result.stdout)
            return None
        except:
            return None

    @staticmethod
    def get_duration(video_path: str) -> float:
        info = FFmpegUtils.get_video_info(video_path)
        if info and "format" in info:
            return float(info["format"].get("duration", 0))
        return 0

    @staticmethod
    def get_resolution(video_path: str) -> tuple:
        info = FFmpegUtils.get_video_info(video_path)
        if info and "streams" in info:
            for stream in info["streams"]:
                if stream.get("codec_type") == "video":
                    return stream.get("width", 0), stream.get("height", 0)
        return 0, 0

    @staticmethod
    def get_file_size(file_path: str) -> str:
        size_bytes = os.path.getsize(file_path)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    @staticmethod
    def extract_thumbnail(video_path: str, output_path: str, time_pos: float = 1.0) -> bool:
        try:
            cmd = ["ffmpeg", "-y", "-ss", str(time_pos), "-i", video_path,
                  "-vframes", "1", "-q:v", "2", output_path]
            result = subprocess.run(cmd, capture_output=True, timeout=30)
            return result.returncode == 0
        except:
            return False


# ═══════════════════════════════════════════════════════════════════════════════
# CRÉATEUR DE CLIPS
# ═══════════════════════════════════════════════════════════════════════════════

class TikTokClipCreator:
    def __init__(self, config: dict):
        self.config = config
        self.progress_queue = queue.Queue()
        self.cancel_flag = False

    def process_video(self, callback: Callable = None):
        try:
            self._log("🎬 Démarrage du traitement...", callback)

            if not os.path.exists(self.config["input_video"]):
                raise FileNotFoundError(f"Fichier introuvable: {self.config['input_video']}")

            self._log("📊 Analyse de la vidéo source...", callback)
            duration = FFmpegUtils.get_duration(self.config["input_video"])
            width, height = FFmpegUtils.get_resolution(self.config["input_video"])

            if duration == 0:
                raise ValueError("Impossible de déterminer la durée de la vidéo")

            self._log(f"   Résolution: {width}x{height} | Durée: {duration:.1f}s", callback)

            clip_duration = self.config["clip_duration"]
            total_clips = math.ceil(duration / clip_duration)
            self._log(f"📹 {total_clips} clips seront générés ({clip_duration}s chacun)", callback)

            if self.config.get("background_music"):
                self._log(f"🎵 Musique de fond: {os.path.basename(self.config['background_music'])}", callback)

            output_dir = self.config["output_dir"]
            os.makedirs(output_dir, exist_ok=True)

            for clip_num in range(1, total_clips + 1):
                if self.cancel_flag:
                    self._log("⚠️ Traitement annulé", callback)
                    break

                self._log(f"🎞️ Clip {clip_num}/{total_clips}...", callback)

                start_time = (clip_num - 1) * clip_duration
                end_time = min(clip_num * clip_duration, duration)
                actual_duration = end_time - start_time

                base_name = os.path.splitext(os.path.basename(self.config["input_video"]))[0]
                output_name = f"{base_name}_part{clip_num:03d}_TIKTOK.mp4"
                output_path = os.path.join(output_dir, output_name)

                self._create_clip(start_time, actual_duration, output_path, callback)

                if self.config.get("background_music"):
                    self._add_background_music(output_path, actual_duration, callback)

                progress = (clip_num / total_clips) * 100
                self.progress_queue.put(("progress", progress))

            self._generate_description(output_dir, base_name, total_clips, callback)

            # Envoyer le premier clip pour prévisualisation
            first_clip = os.path.join(output_dir, f"{base_name}_part001_TIKTOK.mp4")
            if os.path.exists(first_clip):
                self.progress_queue.put(("preview", first_clip))

            self._log("✅ Traitement terminé!", callback)
            self.progress_queue.put(("complete", 100))

        except Exception as e:
            self._log(f"❌ Erreur: {str(e)}", callback)
            self.progress_queue.put(("error", str(e)))

    def _create_clip(self, start_time, duration, output_path, callback):
        input_video = self.config["input_video"]

        cmd = ["ffmpeg", "-y", "-ss", str(start_time), "-i", input_video,
              "-t", str(duration), "-c", "copy", "-avoid_negative_ts", "make_zero", output_path]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode != 0:
            self._log(f"   Ré-encodage nécessaire...", callback)
            cmd = ["ffmpeg", "-y", "-ss", str(start_time), "-i", input_video,
                  "-t", str(duration), "-c:v", "libx264", "-preset", "fast", "-crf", "23",
                  "-c:a", "aac", "-b:a", "128k", output_path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode != 0:
            error = result.stderr[:200] if result.stderr else "Erreur inconnue"
            raise RuntimeError(f"Échec FFmpeg: {error}")

    def _add_background_music(self, video_path, duration, callback):
        music_path = self.config["background_music"]
        if not os.path.exists(music_path):
            return

        temp_output = video_path + ".temp.mp4"
        music_volume = self.config.get("music_volume", 0.3)

        cmd = ["ffmpeg", "-y", "-i", video_path, "-stream_loop", "-1", "-i", music_path,
              "-filter_complex",
              f"[1:a]volume={music_volume},atrim=0:{duration},afade=t=out:st={max(0, duration-3)}:d=3[audio2];"
              f"[0:a][audio2]amix=inputs=2:duration=first:dropout_transition=2[audio]",
              "-map", "0:v", "-map", "[audio]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", temp_output]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode == 0 and os.path.exists(temp_output):
            shutil.move(temp_output, video_path)
        else:
            if os.path.exists(temp_output):
                os.remove(temp_output)
            self._log(f"   ⚠️ Musique de fond non ajoutée", callback)

    def _generate_description(self, output_dir, base_name, total_clips, callback):
        desc_path = os.path.join(output_dir, "description.txt")
        category = self.config.get("category", "horror")
        title = self.config.get("title", HOOK_TITLES[0])

        with open(desc_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write(f"DESCRIPTIONS TIKTOK - {base_name}\n")
            f.write(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}\n")
            f.write("=" * 70 + "\n\n")

            for i in range(1, total_clips + 1):
                f.write(f"{'─' * 60}\n")
                f.write(f"CLIP {i}/{total_clips}\n")
                f.write(f"{'─' * 60}\n\n")
                f.write(f"📁 Fichier: {base_name}_part{i:03d}_TIKTOK.mp4\n\n")

                legend_idx = min(i - 1, len(LEGENDS) - 1)
                legend = LEGENDS[legend_idx].format(title=title, num=i, total=total_clips)
                f.write(f"💬 Légende suggérée:\n{legend}\n\n")

                desc_idx = (i - 1) % len(DESCRIPTIONS.get(category, DESCRIPTIONS["horror"]))
                f.write(f"📝 Description:\n{DESCRIPTIONS.get(category, DESCRIPTIONS['horror'])[desc_idx]}\n\n")

                hashtags = HASHTAGS.get(category, HASHTAGS["horror"])
                general_tags = ["#fyp", "#foryou", "#viral", "#trending", "#tiktok"]
                all_tags = hashtags + general_tags
                f.write(f"🏷️ Hashtags:\n{' '.join(all_tags)}\n\n")

                f.write(f"📢 Call-to-action:\n")
                if i < total_clips:
                    f.write("   ➡️ Suivez pour la partie suivante!\n")
                    f.write("   💬 Dites-moi en commentaire ce que vous en pensez!\n")
                else:
                    f.write("   ✅ Série terminée! Merci d'avoir regardé!\n")
                    f.write("   🔔 Activez les notifications pour ne rien rater!\n")
                f.write("\n")

            f.write("=" * 70 + "\n")
            f.write("CONSEILS DE PUBLICATION\n")
            f.write("=" * 70 + "\n\n")
            f.write("1. Publiez les clips à intervalles réguliers (1 par jour idéalement)\n")
            f.write("2. Répondez aux commentaires pour booster l'engagement\n")
            f.write("3. Postez aux heures de pointe (18h-22h en semaine)\n")
            f.write("4. Utilisez les sons tendances en plus de votre audio\n")
            f.write("5. Partagez en story pour maximiser la portée\n\n")
            f.write("BONNE CRÉATION! 🚀\n")

        self._log(f"📝 Description générée: {desc_path}", callback)

    def cancel(self):
        self.cancel_flag = True

    def _log(self, message, callback=None):
        if callback:
            callback(message)
        self.progress_queue.put(("log", message))


# ═══════════════════════════════════════════════════════════════════════════════
# APPLICATION PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════════

class TikTokClipMakerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuration fenêtre
        self.title("TikTok Clip Maker Pro v5.0")
        self.geometry("1400x900")
        self.minsize(1200, 800)

        # État
        self.input_video = ""
        self.output_dir = ""
        self.clip_duration = 60
        self.category = "horror"
        self.title = HOOK_TITLES[0]
        self.bg_music = ""
        self.music_volume = 0.3
        self.creator = None
        self.processing = False
        self.duration_chips = []

        # Config
        self.config_file = Path.home() / ".tiktok_clip_maker.json"
        self._load_config()

        # UI
        self._setup_ui()
        self._check_ffmpeg()
        self._bind_shortcuts()

    def _setup_ui(self):
        # Configuration grille principale - tout prend la hauteur disponible
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Header (fixe)
        self.grid_rowconfigure(1, weight=1)  # Content (prend tout l'espace)
        self.grid_rowconfigure(2, weight=0)  # Footer (fixe)

        # Header
        self._create_header()

        # Content (2 colonnes) - sans scroll, tout visible
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew", padx=30, pady=10)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        # Colonne gauche - sans scroll
        left_col = ctk.CTkFrame(content, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_col.grid_rowconfigure(0, weight=1)
        left_col.grid_rowconfigure(1, weight=1)
        left_col.grid_rowconfigure(2, weight=1)

        self._create_source_section(left_col, row=0)
        self._create_settings_section(left_col, row=1)
        self._create_music_section(left_col, row=2)

        # Colonne droite - sans scroll
        right_col = ctk.CTkFrame(content, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_col.grid_rowconfigure(0, weight=1)
        right_col.grid_rowconfigure(1, weight=2)  # Preview plus grande
        right_col.grid_rowconfigure(2, weight=1)

        self._create_output_section(right_col, row=0)
        self._create_preview_section(right_col, row=1)
        self._create_action_section(right_col, row=2)

        # Footer
        self._create_footer()

    def _create_header(self):
        header = ctk.CTkFrame(self, fg_color=Colors.BG_CARD, height=80)
        header.grid(row=0, column=0, sticky="ew", padx=40, pady=(20, 0))
        header.grid_propagate(False)

        # Logo + Titre
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=30, pady=20)

        ctk.CTkLabel(title_frame, text="🎬", font=ctk.CTkFont(size=32)).pack(side="left", padx=(0, 15))

        title_text = ctk.CTkLabel(title_frame, text="TikTok Clip Maker",
                                 font=ctk.CTkFont(size=24, weight="bold"),
                                 text_color=Colors.TEXT_PRIMARY)
        title_text.pack(side="left")

        # Badge BETA
        badge = ctk.CTkLabel(header, text="PRO", font=ctk.CTkFont(size=11, weight="bold"),
                            text_color=Colors.TEXT_PRIMARY,
                            fg_color=Colors.ACCENT_PRIMARY,
                            corner_radius=8, width=50, height=24)
        badge.pack(side="right", padx=30, pady=28)

        # Bouton aide
        help_btn = ctk.CTkButton(header, text="?", width=36, height=36, corner_radius=18,
                                font=ctk.CTkFont(size=16, weight="bold"),
                                fg_color=Colors.BG_HOVER, hover_color=Colors.BG_INPUT,
                                command=self._show_help)
        help_btn.pack(side="right", padx=10, pady=22)

    def _create_source_section(self, parent, row=0):
        card = ModernCard(parent)
        card.grid(row=row, column=0, sticky="nsew", pady=(0, 5))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=10)

        # Titre
        ctk.CTkLabel(inner, text="📁 FICHIER SOURCE",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=Colors.TEXT_PRIMARY,
                    anchor="w").pack(fill="x")

        ctk.CTkLabel(inner, text="Sélectionnez la vidéo à découper",
                    font=ctk.CTkFont(size=11),
                    text_color=Colors.TEXT_SECONDARY,
                    anchor="w").pack(fill="x", pady=(0, 15))

        # Drop zone
        self.source_drop = DropZone(inner, text="Glissez-déposez\nvotre vidéo",
                                   icon="🎬", command=self._browse_video, height=80)
        self.source_drop.pack(fill="both", expand=True, pady=(0, 5))
        self.source_drop.bind("<Button-1>", lambda e: self._browse_video())

        # Info vidéo
        self.video_info_frame = ctk.CTkFrame(inner, fg_color=Colors.BG_INPUT, corner_radius=8)
        self.video_info_frame.pack(fill="x", pady=(5, 0))
        self.video_info_label = ctk.CTkLabel(self.video_info_frame, text="Aucune vidéo",
                                            font=ctk.CTkFont(size=10),
                                            text_color=Colors.TEXT_MUTED,
                                            anchor="w")
        self.video_info_label.pack(padx=10, pady=6)

    def _create_settings_section(self, parent, row=1):
        card = ModernCard(parent)
        card.grid(row=row, column=0, sticky="nsew", pady=5)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=10)

        # Titre
        ctk.CTkLabel(inner, text="⚙️ PARAMÈTRES DES CLIPS",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=Colors.TEXT_PRIMARY,
                    anchor="w").pack(fill="x")

        ctk.CTkLabel(inner, text="Configurez la durée et le style",
                    font=ctk.CTkFont(size=11),
                    text_color=Colors.TEXT_SECONDARY,
                    anchor="w").pack(fill="x", pady=(0, 15))

        # Durée (chips)
        dur_label = ctk.CTkLabel(inner, text="Durée du clip :",
                                font=ctk.CTkFont(size=12),
                                text_color=Colors.TEXT_SECONDARY,
                                anchor="w")
        dur_label.pack(fill="x", pady=(5, 8))

        dur_frame = ctk.CTkFrame(inner, fg_color="transparent")
        dur_frame.pack(fill="x", pady=(0, 3))

        for i, dur in enumerate(CLIP_DURATIONS):
            chip = DurationChip(dur_frame, dur, selected=(dur == 60),
                               command=self._on_duration_change,
                               fg_color=Colors.BG_INPUT if dur != 60 else Colors.ACCENT_PRIMARY)
            chip.pack(side="left", padx=5)
            self.duration_chips.append(chip)

        # Catégorie
        cat_label = ctk.CTkLabel(inner, text="Catégorie :",
                                font=ctk.CTkFont(size=12),
                                text_color=Colors.TEXT_SECONDARY,
                                anchor="w")
        cat_label.pack(fill="x", pady=(5, 8))

        self.category_combo = ctk.CTkComboBox(inner, values=list(CATEGORIES.keys()),
                                             command=self._on_category_change,
                                             fg_color=Colors.BG_INPUT,
                                             border_color=Colors.BORDER,
                                             text_color=Colors.TEXT_PRIMARY,
                                             dropdown_text_color=Colors.TEXT_PRIMARY,
                                             dropdown_fg_color=Colors.BG_CARD,
                                             corner_radius=8,
                                             height=36,
                                             font=ctk.CTkFont(size=12))
        self.category_combo.pack(fill="x", pady=(0, 3))
        self.category_combo.set("👻 Horreur")

        # Titre
        title_label = ctk.CTkLabel(inner, text="Titre accrocheur :",
                                  font=ctk.CTkFont(size=12),
                                  text_color=Colors.TEXT_SECONDARY,
                                  anchor="w")
        title_label.pack(fill="x", pady=(10, 8))

        self.title_combo = ctk.CTkComboBox(inner, values=HOOK_TITLES,
                                          fg_color=Colors.BG_INPUT,
                                          border_color=Colors.BORDER,
                                          text_color=Colors.TEXT_PRIMARY,
                                          dropdown_text_color=Colors.TEXT_PRIMARY,
                                          dropdown_fg_color=Colors.BG_CARD,
                                          corner_radius=8,
                                          height=36,
                                          font=ctk.CTkFont(size=11))
        self.title_combo.pack(fill="x", pady=(3, 0))
        self.title_combo.set(HOOK_TITLES[0])

    def _create_music_section(self, parent, row=2):
        card = ModernCard(parent)
        card.grid(row=row, column=0, sticky="nsew", pady=(5, 0))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=10)

        # Titre
        ctk.CTkLabel(inner, text="🎵 MUSIQUE DE FOND",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=Colors.TEXT_PRIMARY,
                    anchor="w").pack(fill="x")

        ctk.CTkLabel(inner, text="Optionnel - Ajoutez une ambiance sonore",
                    font=ctk.CTkFont(size=11),
                    text_color=Colors.TEXT_SECONDARY,
                    anchor="w").pack(fill="x", pady=(0, 15))

        # Drop zone audio
        self.music_drop = DropZone(inner, text="Musique\n(optionnel)",
                                  icon="🎵", command=self._browse_music, height=60)
        self.music_drop.pack(fill="both", expand=True, pady=(0, 3))
        self.music_drop.bind("<Button-1>", lambda e: self._browse_music())

        # Volume slider
        vol_frame = ctk.CTkFrame(inner, fg_color="transparent")
        vol_frame.pack(fill="x", pady=(5, 0))

        ctk.CTkLabel(vol_frame, text="Volume :",
                    font=ctk.CTkFont(size=12),
                    text_color=Colors.TEXT_SECONDARY).pack(side="left")

        self.vol_label = ctk.CTkLabel(vol_frame, text="30%",
                                     font=ctk.CTkFont(size=12, weight="bold"),
                                     text_color=Colors.ACCENT_PRIMARY)
        self.vol_label.pack(side="right")

        self.vol_slider = ctk.CTkSlider(vol_frame, from_=0, to=100, number_of_steps=100,
                                       command=self._on_volume_change,
                                       button_color=Colors.ACCENT_PRIMARY,
                                       button_hover_color=Colors.ACCENT_SECONDARY)
        self.vol_slider.pack(side="left", fill="x", expand=True, padx=10)
        self.vol_slider.set(30)

    def _create_output_section(self, parent, row=0):
        card = ModernCard(parent)
        card.grid(row=row, column=0, sticky="nsew", pady=(0, 5))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=8)

        # Titre
        ctk.CTkLabel(inner, text="📂 DOSSIER DE SORTIE",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=Colors.TEXT_PRIMARY,
                    anchor="w").pack(fill="x")

        ctk.CTkLabel(inner, text="Où enregistrer les clips générés",
                    font=ctk.CTkFont(size=11),
                    text_color=Colors.TEXT_SECONDARY,
                    anchor="w").pack(fill="x", pady=(0, 15))

        # Input + boutons
        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack(fill="x")

        self.output_entry = ModernEntry(row, textvariable=tk.StringVar(value="output_tiktok"))
        self.output_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ModernButton(row, text="📂", width=45, command=self._browse_output).pack(side="left", padx=3)
        ModernButton(row, text="📁", width=45, command=self._open_output).pack(side="left", padx=3)

        # Espace disque
        self.disk_label = ctk.CTkLabel(inner, text="",
                                      font=ctk.CTkFont(size=10),
                                      text_color=Colors.TEXT_MUTED,
                                      anchor="w")
        self.disk_label.pack(fill="x", pady=(10, 0))

    def _create_preview_section(self, parent, row=1):
        card = ModernCard(parent)
        card.grid(row=row, column=0, sticky="nsew", pady=5)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=10)

        # Titre
        ctk.CTkLabel(inner, text="📺 PRÉVISUALISATION",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=Colors.TEXT_PRIMARY,
                    anchor="w").pack(fill="x")

        # Zone de prévisualisation
        preview_frame = ctk.CTkFrame(inner, fg_color=Colors.BG_INPUT, corner_radius=10)
        preview_frame.pack(fill="both", expand=True, pady=(5, 0))

        # Miniature vidéo (label pour image)
        self.preview_label = ctk.CTkLabel(preview_frame, text="🎬",
                                         font=ctk.CTkFont(size=48),
                                         text_color=Colors.TEXT_MUTED)
        self.preview_label.place(relx=0.5, rely=0.3, anchor="center")

        # Informations vidéo
        self.preview_info = ctk.CTkLabel(preview_frame, text="Aucune vidéo chargée",
                                        font=ctk.CTkFont(size=11),
                                        text_color=Colors.TEXT_SECONDARY)
        self.preview_info.place(relx=0.5, rely=0.55, anchor="center")

        # Boutons de contrôle
        controls_frame = ctk.CTkFrame(preview_frame, fg_color="transparent")
        controls_frame.place(relx=0.5, rely=0.75, anchor="center")

        self.play_btn = ctk.CTkButton(controls_frame, text="▶ Lire", width=80, height=30,
                                     fg_color=Colors.ACCENT_PRIMARY,
                                     hover_color=Colors.ACCENT_SECONDARY,
                                     corner_radius=8,
                                     font=ctk.CTkFont(size=11),
                                     command=self._play_preview,
                                     state="disabled")
        self.play_btn.pack(side="left", padx=5)

        self.open_folder_btn = ctk.CTkButton(controls_frame, text="📂 Dossier", width=80, height=30,
                                            fg_color=Colors.BG_HOVER,
                                            hover_color=Colors.BG_INPUT,
                                            corner_radius=8,
                                            font=ctk.CTkFont(size=11),
                                            command=self._open_output_folder,
                                            state="disabled")
        self.open_folder_btn.pack(side="left", padx=5)

        # Statut
        self.preview_status = ctk.CTkLabel(preview_frame, text="En attente...",
                                          font=ctk.CTkFont(size=10),
                                          text_color=Colors.TEXT_MUTED)
        self.preview_status.place(relx=0.5, rely=0.92, anchor="center")

    def _create_action_section(self, parent, row=2):
        card = ModernCard(parent)
        card.grid(row=row, column=0, sticky="nsew", pady=(5, 0))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=10)

        # Boutons
        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(fill="x")

        self.start_btn = ModernButton(btn_frame, text="▶ CRÉER LES CLIPS",
                                     primary=True, command=self._start_processing)
        self.start_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.cancel_btn = ModernButton(btn_frame, text="⏹ ANNULER",
                                      command=self._cancel_processing, state="disabled")
        self.cancel_btn.pack(side="left")

        # Barre de progression
        self.progress_bar = ModernProgressBar(inner)
        self.progress_bar.pack(fill="x", pady=(8, 3))

        self.progress_label = ctk.CTkLabel(inner, text="Prêt",
                                          font=ctk.CTkFont(size=11),
                                          text_color=Colors.TEXT_SECONDARY)
        self.progress_label.pack(fill="x")

        # Logs
        log_label = ctk.CTkLabel(inner, text="📋 JOURNAL",
                                font=ctk.CTkFont(size=12, weight="bold"),
                                text_color=Colors.TEXT_SECONDARY,
                                anchor="w")
        log_label.pack(fill="x", pady=(15, 5))

        self.log_text = ctk.CTkTextbox(inner, height=60,
                                      fg_color="#0A0A0A",
                                      border_color=Colors.BORDER,
                                      text_color=Colors.TEXT_PRIMARY,
                                      font=ctk.CTkFont(family="Consolas", size=10))
        self.log_text.pack(fill="x", pady=(3, 0))

        # Tags pour coloration
        self.log_text.tag_config("info", foreground=Colors.INFO)
        self.log_text.tag_config("success", foreground=Colors.SUCCESS)
        self.log_text.tag_config("warning", foreground=Colors.WARNING)
        self.log_text.tag_config("error", foreground=Colors.ERROR)

    def _create_footer(self):
        footer = ctk.CTkFrame(self, fg_color=Colors.BG_CARD, height=40)
        footer.grid(row=2, column=0, sticky="ew", padx=40, pady=(0, 20))
        footer.grid_propagate(False)

        # Statut
        self.status_label = ctk.CTkLabel(footer, text="Prêt",
                                        font=ctk.CTkFont(size=11),
                                        text_color=Colors.TEXT_SECONDARY)
        self.status_label.pack(side="left", padx=30)

        # FFmpeg status
        self.ffmpeg_label = ctk.CTkLabel(footer, text="",
                                        font=ctk.CTkFont(size=11))
        self.ffmpeg_label.pack(side="right", padx=30)

    def _check_ffmpeg(self):
        if FFmpegUtils.check_ffmpeg():
            self.ffmpeg_label.configure(text="● FFmpeg OK", text_color=Colors.SUCCESS)
            self.log("✅ FFmpeg détecté", "success")
        else:
            self.ffmpeg_label.configure(text="● FFmpeg manquant", text_color=Colors.ERROR)
            self.log("❌ FFmpeg n'est pas installé!", "error")
            self.log("   Téléchargez-le depuis ffmpeg.org", "warning")

    def _bind_shortcuts(self):
        self.bind("<Control-o>", lambda e: self._browse_video())
        self.bind("<Control-s>", lambda e: self._start_processing() if not self.processing else None)
        self.bind("<Control-q>", lambda e: self.quit())

    def _browse_video(self):
        filename = filedialog.askopenfilename(title="Sélectionner une vidéo",
            filetypes=[("Vidéos", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm"), ("Tous", "*.*")])
        if filename:
            self.input_video = filename
            self.source_drop.set_file(filename)

            dur = FFmpegUtils.get_duration(filename)
            w, h = FFmpegUtils.get_resolution(filename)
            size = FFmpegUtils.get_file_size(filename)

            if dur > 0:
                clips = math.ceil(dur / self.clip_duration)
                info = f"📊 {w}×{h} | ⏱ {dur:.1f}s | 💾 {size} | 📹 ~{clips} clips"
                self.video_info_label.configure(text=info, text_color=Colors.TEXT_PRIMARY)
                self.log(f"✅ Vidéo chargée: {os.path.basename(filename)}", "success")

    def _browse_music(self):
        filename = filedialog.askopenfilename(title="Musique de fond",
            filetypes=[("Audio", "*.mp3 *.wav *.ogg *.m4a *.aac"), ("Tous", "*.*")])
        if filename:
            self.bg_music = filename
            self.music_drop.set_file(filename)
            self.log(f"🎵 Musique: {os.path.basename(filename)}", "info")

    def _browse_output(self):
        directory = filedialog.askdirectory(title="Dossier de sortie")
        if directory:
            self.output_dir = directory
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, directory)

            # Espace disque
            try:
                stat = shutil.disk_usage(directory)
                free_gb = stat.free / (1024**3)
                self.disk_label.configure(text=f"💾 Espace libre: {free_gb:.1f} GB")
            except:
                pass

    def _open_output(self):
        if self.output_dir and os.path.exists(self.output_dir):
            os.startfile(self.output_dir) if sys.platform == "win32" else subprocess.run(["xdg-open", self.output_dir])

    def _open_output_folder(self):
        """Ouvre le dossier de sortie depuis le bouton de prévisualisation."""
        self._open_output()

    def _play_preview(self):
        """Lit le premier clip généré."""
        if not self.output_dir or not os.path.exists(self.output_dir):
            return

        # Trouver le premier fichier vidéo
        files = sorted([f for f in os.listdir(self.output_dir) if f.endswith(('.mp4', '.avi', '.mov'))])
        if files:
            video_path = os.path.join(self.output_dir, files[0])
            if sys.platform == "win32":
                os.startfile(video_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", video_path])
            else:
                subprocess.run(["xdg-open", video_path])

    def _update_preview(self, video_path=None):
        """Met à jour la prévisualisation avec les infos vidéo."""
        if video_path and os.path.exists(video_path):
            dur = FFmpegUtils.get_duration(video_path)
            w, h = FFmpegUtils.get_resolution(video_path)
            size = FFmpegUtils.get_file_size(video_path)

            self.preview_info.configure(
                text=f"{w}×{h} | {dur:.1f}s | {size}",
                text_color=Colors.TEXT_PRIMARY
            )
            self.preview_status.configure(text="✅ Prêt à lire", text_color=Colors.SUCCESS)
            self.play_btn.configure(state="normal")
            self.open_folder_btn.configure(state="normal")

            # Essayer d'extraire une miniature
            thumb_path = os.path.join(tempfile.gettempdir(), "preview_thumb.jpg")
            if FFmpegUtils.extract_thumbnail(video_path, thumb_path):
                try:
                    img = Image.open(thumb_path)
                    img = img.resize((200, 120), Image.Resampling.LANCZOS)
                    # Convertir pour customtkinter
                    ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(200, 120))
                    self.preview_label.configure(image=ctk_img, text="")
                    self.preview_label.image = ctk_img  # Garder référence
                except:
                    pass
        else:
            self.preview_info.configure(text="Aucune vidéo chargée", text_color=Colors.TEXT_SECONDARY)
            self.preview_status.configure(text="En attente...", text_color=Colors.TEXT_MUTED)
            self.play_btn.configure(state="disabled")
            self.open_folder_btn.configure(state="disabled")

    def _on_duration_change(self, duration):
        self.clip_duration = duration
        for chip in self.duration_chips:
            if chip.duration == duration:
                chip.selected = True
            else:
                chip.selected = False
            chip._update_style()

    def _on_category_change(self, value):
        self.category = CATEGORIES.get(value, "horror")

    def _on_volume_change(self, value):
        self.music_volume = value / 100
        self.vol_label.configure(text=f"{int(value)}%")

    def _start_processing(self):
        if not self.input_video:
            messagebox.showerror("Erreur", "Veuillez sélectionner une vidéo")
            return
        if not os.path.exists(self.input_video):
            messagebox.showerror("Erreur", "Fichier introuvable")
            return
        if not FFmpegUtils.check_ffmpeg():
            messagebox.showerror("Erreur", "FFmpeg non installé")
            return

        self.output_dir = self.output_entry.get() or "output_tiktok"
        self.title = self.title_combo.get()

        config = {
            "input_video": self.input_video,
            "output_dir": self.output_dir,
            "clip_duration": self.clip_duration,
            "category": self.category,
            "title": self.title,
            "background_music": self.bg_music if self.bg_music else None,
            "music_volume": self.music_volume,
        }

        self.processing = True
        self.start_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.log_text.delete("1.0", "end")

        self.creator = TikTokClipCreator(config)
        thread = threading.Thread(target=self._process_thread, daemon=True)
        thread.start()
        self._monitor_queue()

        # Sauvegarder config
        self._save_config()

    def _process_thread(self):
        self.creator.process_video(callback=self.log)

    def _monitor_queue(self):
        try:
            while True:
                msg_type, value = self.creator.progress_queue.get_nowait()
                if msg_type == "progress":
                    self.progress_bar.set(value / 100)
                    self.progress_label.configure(text=f"Progression: {value:.0f}%")
                elif msg_type == "complete":
                    self.progress_bar.set(1)
                    self.progress_label.configure(text="✅ Terminé!")
                    self.processing = False
                    self.start_btn.configure(state="normal")
                    self.cancel_btn.configure(state="disabled")
                    messagebox.showinfo("Succès", "Traitement terminé avec succès!")
                    return
                elif msg_type == "error":
                    self.processing = False
                    self.start_btn.configure(state="normal")
                    self.cancel_btn.configure(state="disabled")
                    messagebox.showerror("Erreur", value)
                    return
                elif msg_type == "preview":
                    self._update_preview(value)
                elif msg_type == "log":
                    if "✅" in value:
                        self.log(value, "success")
                    elif "❌" in value or "⚠️" in value:
                        self.log(value, "warning")
                    elif "🎬" in value or "📊" in value or "📹" in value:
                        self.log(value, "info")
                    else:
                        self.log(value)
        except queue.Empty:
            pass
        if self.processing:
            self.after(100, self._monitor_queue)

    def _cancel_processing(self):
        if self.creator:
            self.creator.cancel()
        self.log("⛔ Annulation demandée...", "warning")

    def log(self, message, tag=None):
        self.log_text.insert("end", message + "\n", tag)
        self.log_text.see("end")

    def _show_help(self):
        help_text = """
🎬 TikTok Clip Maker Pro v5.0

1. Sélectionnez une vidéo source
2. Choisissez la durée des clips (15s-120s)
3. Sélectionnez une catégorie et un titre
4. (Optionnel) Ajoutez une musique de fond
5. Cliquez sur "CRÉER LES CLIPS"

Raccourcis:
  Ctrl+O : Ouvrir une vidéo
  Ctrl+S : Démarrer le traitement
  Ctrl+Q : Quitter

Les clips sont générés dans le dossier de sortie
avec un fichier description.txt contenant légendes et hashtags.
        """
        messagebox.showinfo("Aide", help_text)

    def _save_config(self):
        config = {
            "last_video": self.input_video,
            "last_output": self.output_dir,
            "duration": self.clip_duration,
            "category": self.category,
            "title": self.title,
            "music": self.bg_music,
            "volume": self.music_volume,
        }
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except:
            pass

    def _load_config(self):
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                self.clip_duration = config.get("duration", 60)
                self.category = config.get("category", "horror")
                self.title = config.get("title", HOOK_TITLES[0])
                self.music_volume = config.get("volume", 0.3)
        except:
            pass


# ═══════════════════════════════════════════════════════════════════════════════
# MODE LIGNE DE COMMANDE
# ═══════════════════════════════════════════════════════════════════════════════

def run_cli_mode():
    import argparse
    parser = argparse.ArgumentParser(description="TikTok Clip Maker Pro v5.0")
    parser.add_argument("-i", "--input", required=True, help="Vidéo source")
    parser.add_argument("-o", "--output", default="output_tiktok", help="Dossier de sortie")
    parser.add_argument("-d", "--duration", type=int, default=60, choices=CLIP_DURATIONS, help="Durée par clip")
    parser.add_argument("-c", "--category", default="horror", choices=["horror", "truecrime", "psychology", "paranormal"], help="Catégorie")
    parser.add_argument("-t", "--title", default=HOOK_TITLES[0], help="Titre accrocheur")
    parser.add_argument("-m", "--music", help="Musique de fond")
    parser.add_argument("--volume", type=float, default=0.3, help="Volume musique")
    args = parser.parse_args()

    if not FFmpegUtils.check_ffmpeg():
        print("❌ FFmpeg non installé!")
        sys.exit(1)
    if not os.path.exists(args.input):
        print(f"❌ Fichier introuvable: {args.input}")
        sys.exit(1)

    config = {
        "input_video": args.input,
        "output_dir": args.output,
        "clip_duration": args.duration,
        "category": args.category,
        "title": args.title,
        "background_music": args.music,
        "music_volume": args.volume,
    }

    creator = TikTokClipCreator(config)

    def log_cb(msg): print(msg)

    thread = threading.Thread(target=creator.process_video, kwargs={"callback": log_cb}, daemon=True)
    thread.start()

    while True:
        try:
            msg_type, value = creator.progress_queue.get(timeout=1)
            if msg_type == "progress": print(f"   {value:.0f}%")
            elif msg_type == "complete": print("✅ Terminé!"); break
            elif msg_type == "error": print(f"❌ {value}"); break
            elif msg_type == "log": print(value)
        except queue.Empty:
            continue
    thread.join(timeout=3600)


# ═══════════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    if len(sys.argv) > 1:
        run_cli_mode()
    else:
        try:
            app = TikTokClipMakerApp()
            app.mainloop()
        except Exception as e:
            print(f"Erreur: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()