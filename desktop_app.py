from __future__ import annotations

import math
import sys
import threading
import time
from pathlib import Path
from tkinter import filedialog

try:
    import customtkinter as ctk
    from PIL import Image, ImageOps
except ImportError as exc:
    missing = getattr(exc, "name", "customtkinter / pillow")
    print(
        f"Missing dependency: {missing}.\n"
        "Install desktop GUI dependencies with:\n"
        "    pip install customtkinter pillow"
    )
    sys.exit(1)

from i18n import get_crops, get_ui_strings
from predictor import (
    FormattedPrediction,
    PlantDiseasePredictor,
    format_prediction,
    reference_check,
)

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "static" / "images" / "jncu_logo.jpg"
MIN_ANALYSIS_SECONDS = 2.8
UNIVERSITY_NAME = "Jananayak Chandrashekhar University, Ballia"

PALETTE = {
    "bg": ("#F6F7F5", "#111512"),
    "surface": ("#FFFFFF", "#181D19"),
    "surface_subtle": ("#F1F3EF", "#202621"),
    "border": ("#E3E7E0", "#2A312C"),
    "border_strong": ("#CBD2C6", "#39423B"),
    "text_primary": ("#141A15", "#F0F3F1"),
    "text_secondary": ("#535E56", "#B2BDB5"),
    "text_muted": ("#768279", "#7F8B82"),
    "accent": ("#1B6E3F", "#258750"),
    "accent_hover": ("#145731", "#1E7042"),
    "accent_soft": ("#EAF5EE", "#162C1F"),
    "healthy_bg": ("#EAF5EE", "#162C1F"),
    "healthy_fg": ("#145731", "#6EE7A0"),
    "alert_bg": ("#FEF2F0", "#2E1916"),
    "alert_fg": ("#B43C2A", "#F28B7D"),
    "neutral_bg": ("#EEF0EE", "#242A25"),
    "neutral_fg": ("#4B554E", "#B8C2BA"),
}

LANG_LABEL_TO_CODE = {"EN": "en", "हिन्दी": "hi"}


def _format_bytes(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def _lerp_hex(color_a: str, color_b: str, t: float) -> str:
    ar, ag, ab = _hex_to_rgb(color_a)
    br, bg, bb = _hex_to_rgb(color_b)
    r = round(ar + (br - ar) * t)
    g = round(ag + (bg - ag) * t)
    b = round(ab + (bb - ab) * t)
    return f"#{r:02X}{g:02X}{b:02X}"


class PhasalDesktopApp(ctk.CTk):
    """Modern minimal bilingual (EN/HI) desktop interface for AgroVision AI."""

    def __init__(self) -> None:
        super().__init__()

        ctk.set_appearance_mode("light")
        self.current_lang = "en"
        self.geometry("1080x760")
        self.minsize(820, 600)
        self.configure(fg_color=PALETTE["bg"])

        self.predictor = PlantDiseasePredictor()
        self.model_ready = False
        self.model_error: str | None = None
        self.is_analyzing = False

        self.selected_image_path: Path | None = None
        self._source_pil_image: Image.Image | None = None
        self._ctk_preview_image: ctk.CTkImage | None = None
        self._resize_after_id: str | None = None
        self._wrappable_labels: list[tuple[ctk.CTkLabel, int]] = []

        self._last_raw_result: tuple[dict[str, str], float | None] | None = None
        self._last_error_state: tuple[str, str, bool] | None = None

        # Loading / shimmer animation state
        self._shimmer_frames: list[ctk.CTkFrame] = []
        self._shimmer_phase = 0
        self._shimmer_after_id: str | None = None
        self._loading_step_label: ctk.CTkLabel | None = None
        self._loading_step_index = 0
        self._loading_step_after_id: str | None = None

        self._build_layout()
        self._apply_static_strings()
        self._bind_shortcuts()
        self._start_model_loader()

    def _t(self) -> dict[str, str]:
        return get_ui_strings(self.current_lang)

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_university_banner()
        self._build_header()
        self._build_workspace()
        self._build_footer()

    def _build_university_banner(self) -> None:
        banner = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=PALETTE["accent_soft"],
            border_width=0,
        )
        banner.grid(row=0, column=0, sticky="ew")
        banner.grid_columnconfigure(0, weight=1)

        banner_inner = ctk.CTkFrame(banner, fg_color="transparent")
        banner_inner.grid(row=0, column=0, pady=8)

        logo = None
        for candidate in (LOGO_PATH, BASE_DIR / "templates" / "logo.jpg"):
            if candidate.exists():
                try:
                    with Image.open(candidate) as img:
                        logo = img.convert("RGBA")
                    break
                except Exception:
                    logo = None

        if logo is not None:
            logo_size = 42
            self._university_logo_image = ctk.CTkImage(
                light_image=logo, dark_image=logo, size=(logo_size, logo_size)
            )
            ctk.CTkLabel(
                banner_inner,
                image=self._university_logo_image,
                text="",
                width=logo_size,
                height=logo_size,
            ).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            banner_inner,
            text=UNIVERSITY_NAME,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=PALETTE["accent"],
        ).pack(side="left")

        ctk.CTkFrame(banner, height=1, fg_color=PALETTE["border"]).grid(
            row=1, column=0, sticky="ew"
        )

    def _build_header(self) -> None:
        header = ctk.CTkFrame(
            self,
            height=60,
            corner_radius=0,
            fg_color=PALETTE["surface"],
            border_width=0,
        )
        header.grid(row=1, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        brand_frame = ctk.CTkFrame(header, fg_color="transparent")
        brand_frame.grid(row=0, column=0, padx=28, pady=14, sticky="w")

        ctk.CTkLabel(
            brand_frame,
            text="AgroVision AI",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=PALETTE["text_primary"],
        ).pack(side="left")

        self.header_subtitle_label = ctk.CTkLabel(
            brand_frame,
            text="",
            font=ctk.CTkFont(size=13),
            text_color=PALETTE["text_muted"],
        )
        self.header_subtitle_label.pack(side="left")

        controls_frame = ctk.CTkFrame(header, fg_color="transparent")
        controls_frame.grid(row=0, column=2, padx=28, pady=12, sticky="e")

        self.model_status_pill = ctk.CTkFrame(
            controls_frame,
            corner_radius=999,
            fg_color=PALETTE["neutral_bg"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        self.model_status_pill.pack(side="left", padx=(0, 10))

        self.model_status_label = ctk.CTkLabel(
            self.model_status_pill,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=PALETTE["neutral_fg"],
            padx=12,
            pady=4,
        )
        self.model_status_label.pack()

        self.lang_switch = ctk.CTkSegmentedButton(
            controls_frame,
            values=["EN", "हिन्दी"],
            command=self._on_language_change,
            width=110,
            height=30,
            corner_radius=8,
            fg_color=PALETTE["surface_subtle"],
            selected_color=PALETTE["accent"],
            selected_hover_color=PALETTE["accent_hover"],
            unselected_color=PALETTE["surface_subtle"],
            unselected_hover_color=PALETTE["border"],
            text_color=PALETTE["text_primary"],
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.lang_switch.set("EN")
        self.lang_switch.pack(side="left", padx=(0, 10))

        self.theme_switch = ctk.CTkSegmentedButton(
            controls_frame,
            values=["Light", "Dark"],
            command=self._on_theme_change,
            width=110,
            height=30,
            corner_radius=8,
            fg_color=PALETTE["surface_subtle"],
            selected_color=PALETTE["accent"],
            selected_hover_color=PALETTE["accent_hover"],
            unselected_color=PALETTE["surface_subtle"],
            unselected_hover_color=PALETTE["border"],
            text_color=PALETTE["text_primary"],
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.theme_switch.set("Light")
        self.theme_switch.pack(side="left")

        divider = ctk.CTkFrame(header, height=1, fg_color=PALETTE["border"])
        divider.grid(row=1, column=0, columnspan=3, sticky="ew")

    def _build_workspace(self) -> None:
        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.grid(row=2, column=0, padx=28, pady=20, sticky="nsew")
        workspace.grid_columnconfigure(0, weight=5, minsize=310)
        workspace.grid_columnconfigure(1, weight=6, minsize=360)
        workspace.grid_rowconfigure(0, weight=1)

        self._build_upload_card(workspace)
        self._build_result_card(workspace)

        workspace.bind("<Configure>", self._on_workspace_resize)

    def _build_footer(self) -> None:
        footer = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=PALETTE["surface"],
            border_width=0,
        )
        footer.grid(row=3, column=0, sticky="ew")
        footer.grid_columnconfigure(0, weight=1)
        footer.grid_columnconfigure(1, weight=1)

        ctk.CTkFrame(footer, height=1, fg_color=PALETTE["border"]).grid(
            row=0, column=0, columnspan=2, sticky="ew"
        )

        authors = ctk.CTkFrame(footer, fg_color="transparent")
        authors.grid(row=1, column=0, columnspan=2, padx=28, pady=(12, 4), sticky="ew")
        authors.grid_columnconfigure(0, weight=1)
        authors.grid_columnconfigure(1, weight=1)

        # Coded by card
        coded_card = ctk.CTkFrame(
            authors,
            corner_radius=12,
            fg_color=PALETTE["surface_subtle"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        coded_card.grid(row=0, column=0, padx=(0, 6), sticky="ew")
        self.footer_coded_role_label = ctk.CTkLabel(
            coded_card,
            text="",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=PALETTE["text_muted"],
            anchor="w",
        )
        self.footer_coded_role_label.pack(anchor="w", padx=14, pady=(6, 0))
        self.footer_coded_name_label = ctk.CTkLabel(
            coded_card,
            text="",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=PALETTE["text_primary"],
            anchor="w",
        )
        self.footer_coded_name_label.pack(anchor="w", padx=14, pady=(0, 7))

        # Guided by card
        guided_card = ctk.CTkFrame(
            authors,
            corner_radius=12,
            fg_color=PALETTE["surface_subtle"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        guided_card.grid(row=0, column=1, padx=(6, 0), sticky="ew")
        self.footer_guided_role_label = ctk.CTkLabel(
            guided_card,
            text="",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=PALETTE["text_muted"],
            anchor="w",
        )
        self.footer_guided_role_label.pack(anchor="w", padx=14, pady=(6, 0))
        self.footer_guided_name_label = ctk.CTkLabel(
            guided_card,
            text="",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=PALETTE["text_primary"],
            anchor="w",
        )
        self.footer_guided_name_label.pack(anchor="w", padx=14, pady=(0, 7))

        self.footer_brand_label = ctk.CTkLabel(
            footer,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=PALETTE["text_muted"],
            pady=4,
        )
        self.footer_brand_label.grid(row=2, column=0, columnspan=2, padx=28, pady=(0, 10))

    def _build_upload_card(self, parent: ctk.CTkFrame) -> None:
        card = ctk.CTkFrame(
            parent,
            corner_radius=18,
            fg_color=PALETTE["surface"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        card.grid(row=0, column=0, padx=(0, 12), sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=22, pady=(20, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        self.leaf_card_title_label = ctk.CTkLabel(
            top_row,
            text="",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=PALETTE["text_primary"],
            anchor="w",
        )
        self.leaf_card_title_label.grid(row=0, column=0, sticky="w")

        self.leaf_card_formats_label = ctk.CTkLabel(
            top_row,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["text_muted"],
            anchor="e",
        )
        self.leaf_card_formats_label.grid(row=0, column=1, sticky="e")

        self.preview_box = ctk.CTkFrame(
            card,
            corner_radius=14,
            fg_color=PALETTE["bg"],
            border_width=1,
            border_color=PALETTE["border_strong"],
        )
        self.preview_box.grid(row=1, column=0, padx=22, pady=4, sticky="nsew")
        self.preview_box.grid_columnconfigure(0, weight=1)
        self.preview_box.grid_rowconfigure(0, weight=1)

        # Empty upload prompt
        self.empty_prompt = ctk.CTkFrame(self.preview_box, fg_color="transparent")
        self.empty_prompt.grid(row=0, column=0, padx=20, pady=20)

        icon_badge = ctk.CTkFrame(
            self.empty_prompt,
            width=48,
            height=48,
            corner_radius=12,
            fg_color=PALETTE["accent_soft"],
        )
        icon_badge.pack(pady=(0, 12))
        icon_badge.pack_propagate(False)
        ctk.CTkLabel(
            icon_badge,
            text="+",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=PALETTE["accent"],
        ).place(relx=0.5, rely=0.5, anchor="center")

        self.select_prompt_title = ctk.CTkLabel(
            self.empty_prompt,
            text="",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=PALETTE["text_primary"],
        )
        self.select_prompt_title.pack()

        self.select_prompt_sub = ctk.CTkLabel(
            self.empty_prompt,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["text_muted"],
            wraplength=240,
            justify="center",
        )
        self.select_prompt_sub.pack(pady=(4, 14))

        self.browse_btn = ctk.CTkButton(
            self.empty_prompt,
            text="",
            command=self._choose_image,
            height=36,
            corner_radius=9,
            fg_color=PALETTE["surface"],
            hover_color=PALETTE["surface_subtle"],
            text_color=PALETTE["text_primary"],
            border_width=1,
            border_color=PALETTE["border_strong"],
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.browse_btn.pack()

        # Loaded image preview container
        self.image_preview_frame = ctk.CTkFrame(self.preview_box, fg_color="transparent")
        self.image_preview_frame.grid_columnconfigure(0, weight=1)
        self.image_preview_frame.grid_rowconfigure(0, weight=1)

        self.preview_image_label = ctk.CTkLabel(
            self.image_preview_frame,
            text="",
            fg_color="transparent",
        )
        self.preview_image_label.grid(row=0, column=0, padx=12, pady=(12, 8), sticky="nsew")

        file_bar = ctk.CTkFrame(
            self.image_preview_frame,
            corner_radius=10,
            fg_color=PALETTE["surface"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        file_bar.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="ew")
        file_bar.grid_columnconfigure(0, weight=1)

        self.file_meta_label = ctk.CTkLabel(
            file_bar,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["text_secondary"],
            anchor="w",
            padx=12,
            pady=8,
        )
        self.file_meta_label.grid(row=0, column=0, sticky="ew")

        actions_inline = ctk.CTkFrame(file_bar, fg_color="transparent")
        actions_inline.grid(row=0, column=1, padx=8, pady=5, sticky="e")

        self.change_btn = ctk.CTkButton(
            actions_inline,
            text="",
            command=self._choose_image,
            width=64,
            height=26,
            corner_radius=6,
            fg_color=PALETTE["surface_subtle"],
            hover_color=PALETTE["border"],
            text_color=PALETTE["text_primary"],
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.change_btn.pack(side="left", padx=(0, 6))

        self.clear_btn = ctk.CTkButton(
            actions_inline,
            text="",
            command=self._clear_image,
            width=58,
            height=26,
            corner_radius=6,
            fg_color="transparent",
            hover_color=PALETTE["alert_bg"],
            text_color=PALETTE["text_muted"],
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.clear_btn.pack(side="left")

        self.empty_prompt.bind("<Button-1>", lambda _e: self._choose_image())
        self.preview_box.bind("<Button-1>", self._on_preview_box_click)

        self.analyze_btn = ctk.CTkButton(
            card,
            text="",
            command=self._run_analysis,
            height=42,
            corner_radius=10,
            fg_color=PALETTE["accent"],
            hover_color=PALETTE["accent_hover"],
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled",
        )
        self.analyze_btn.grid(row=2, column=0, padx=22, pady=(14, 22), sticky="ew")

    def _build_result_card(self, parent: ctk.CTkFrame) -> None:
        self.result_card = ctk.CTkFrame(
            parent,
            corner_radius=18,
            fg_color=PALETTE["surface"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        self.result_card.grid(row=0, column=1, padx=(12, 0), sticky="nsew")
        self.result_card.grid_columnconfigure(0, weight=1)
        self.result_card.grid_rowconfigure(1, weight=1)

        top_row = ctk.CTkFrame(self.result_card, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=24, pady=(20, 12), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        self.diagnosis_title_label = ctk.CTkLabel(
            top_row,
            text="",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=PALETTE["text_primary"],
            anchor="w",
        )
        self.diagnosis_title_label.grid(row=0, column=0, sticky="w")

        self.diagnosis_meta_label = ctk.CTkLabel(
            top_row,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["text_muted"],
            anchor="e",
        )
        self.diagnosis_meta_label.grid(row=0, column=1, sticky="e")

        self.result_scroll = ctk.CTkScrollableFrame(
            self.result_card,
            fg_color="transparent",
            corner_radius=0,
        )
        self.result_scroll.grid(row=1, column=0, padx=16, pady=(0, 18), sticky="nsew")
        self.result_scroll.grid_columnconfigure(0, weight=1)

        self._render_empty_result()

    def _apply_static_strings(self) -> None:
        t = self._t()
        self.title(t["app_title"])
        self.header_subtitle_label.configure(text=f"  ·  {t['desktop_subtitle']}")
        self.leaf_card_title_label.configure(text=t["leaf_image_title"])
        self.leaf_card_formats_label.configure(text=t["leaf_image_formats"])
        self.select_prompt_title.configure(text=t["select_leaf_prompt"])
        self.select_prompt_sub.configure(text=t["select_leaf_sub"])
        self.browse_btn.configure(text=t["browse_btn"])
        self.change_btn.configure(text=t["change_btn"])
        self.clear_btn.configure(text=t["clear_btn"])
        self.diagnosis_title_label.configure(text=t["diagnosis_title"])
        self.diagnosis_meta_label.configure(text=t["diagnosis_meta"])
        self.footer_coded_role_label.configure(text=t["footer_coded_by"])
        self.footer_coded_name_label.configure(text=t["footer_coded_name"])
        self.footer_guided_role_label.configure(text=t["footer_guided_by"])
        self.footer_guided_name_label.configure(text=t["footer_guided_name"])
        self.footer_brand_label.configure(text=t["footer_brand"])
        self._sync_model_status_pill()
        self._sync_analyze_button()

    def _sync_model_status_pill(self) -> None:
        t = self._t()
        if self.model_ready:
            self.model_status_pill.configure(fg_color=PALETTE["healthy_bg"])
            self.model_status_label.configure(
                text=f"●  {t['status_model_ready']}",
                text_color=PALETTE["healthy_fg"],
            )
        elif self.model_error:
            self.model_status_pill.configure(fg_color=PALETTE["alert_bg"])
            self.model_status_label.configure(
                text=f"●  {t['status_model_unavailable']}",
                text_color=PALETTE["alert_fg"],
            )
        else:
            self.model_status_pill.configure(fg_color=PALETTE["neutral_bg"])
            self.model_status_label.configure(
                text=f"●  {t['status_loading_model']}",
                text_color=PALETTE["neutral_fg"],
            )

    def _stop_loading_animation(self) -> None:
        if self._shimmer_after_id is not None:
            try:
                self.after_cancel(self._shimmer_after_id)
            except Exception:
                pass
            self._shimmer_after_id = None
        if self._loading_step_after_id is not None:
            try:
                self.after_cancel(self._loading_step_after_id)
            except Exception:
                pass
            self._loading_step_after_id = None
        self._shimmer_frames = []
        self._loading_step_label = None

    def _make_shimmer_block(
        self, parent: ctk.CTkFrame, height: int, corner_radius: int = 8
    ) -> ctk.CTkFrame:
        block = ctk.CTkFrame(
            parent,
            height=height,
            corner_radius=corner_radius,
            fg_color=PALETTE["surface_subtle"],
            border_width=0,
        )
        block.pack_propagate(False)
        self._shimmer_frames.append(block)
        return block

    def _animate_shimmer(self) -> None:
        self._shimmer_after_id = None
        if not self.is_analyzing or not self._shimmer_frames:
            return
        for index, frame in enumerate(self._shimmer_frames):
            if not frame.winfo_exists():
                continue
            wave = 0.5 - 0.5 * math.cos(
                2 * math.pi * ((self._shimmer_phase + index) % 12) / 12
            )
            light = _lerp_hex("#E7ECE7", "#FFFFFF", wave)
            dark = _lerp_hex("#242B26", "#3C463E", wave)
            frame.configure(fg_color=(light, dark))
        self._shimmer_phase += 1
        self._shimmer_after_id = self.after(100, self._animate_shimmer)

    def _advance_loading_step(self) -> None:
        self._loading_step_after_id = None
        if not self.is_analyzing or self._loading_step_label is None:
            return
        keys = (
            "loading_step_1",
            "loading_step_2",
            "loading_step_3",
            "loading_step_4",
        )
        self._loading_step_index = min(
            self._loading_step_index + 1, len(keys) - 1
        )
        if self._loading_step_label.winfo_exists():
            self._loading_step_label.configure(
                text=self._t()[keys[self._loading_step_index]]
            )
        if self._loading_step_index < len(keys) - 1:
            self._loading_step_after_id = self.after(700, self._advance_loading_step)

    def _clear_result_area(self) -> None:
        self._stop_loading_animation()
        self._wrappable_labels.clear()
        for child in self.result_scroll.winfo_children():
            child.destroy()

    def _register_wrappable(self, label: ctk.CTkLabel, inset: int = 0) -> ctk.CTkLabel:
        self._wrappable_labels.append((label, inset))
        return label

    def _current_wrap_width(self) -> int:
        width = self.result_card.winfo_width()
        if width <= 100:
            return 420
        return max(260, width - 84)

    def _render_empty_result(self) -> None:
        self._last_raw_result = None
        self._last_error_state = None
        self._clear_result_area()
        t = self._t()
        wrap = self._current_wrap_width()
        crops_text = ", ".join(get_crops(self.current_lang))

        container = ctk.CTkFrame(
            self.result_scroll,
            corner_radius=14,
            fg_color=PALETTE["bg"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        container.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        container.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            container,
            text=t["ready_title"],
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=PALETTE["text_primary"],
            anchor="w",
        ).grid(row=0, column=0, padx=20, pady=(20, 6), sticky="w")

        desc_label = ctk.CTkLabel(
            container,
            text=t["ready_desc"],
            font=ctk.CTkFont(size=13),
            text_color=PALETTE["text_secondary"],
            justify="left",
            wraplength=wrap,
            anchor="w",
        )
        desc_label.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="ew")
        self._register_wrappable(desc_label, inset=0)

        crops_box = ctk.CTkFrame(
            container,
            corner_radius=10,
            fg_color=PALETTE["surface"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        crops_box.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        crops_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            crops_box,
            text=t["crops_title"].upper(),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["text_muted"],
            anchor="w",
        ).grid(row=0, column=0, padx=14, pady=(12, 4), sticky="w")

        crops_label = ctk.CTkLabel(
            crops_box,
            text=crops_text,
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["text_secondary"],
            justify="left",
            wraplength=max(220, wrap - 36),
            anchor="w",
        )
        crops_label.grid(row=1, column=0, padx=14, pady=(0, 12), sticky="ew")
        self._register_wrappable(crops_label, inset=36)

    def _render_loading_result(self) -> None:
        self._clear_result_area()
        t = self._t()
        self._loading_step_index = 0
        self._shimmer_phase = 0

        container = ctk.CTkFrame(
            self.result_scroll,
            corner_radius=14,
            fg_color=PALETTE["bg"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        container.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        container.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            container,
            text=t["loading_title"],
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=PALETTE["text_primary"],
            anchor="w",
        ).grid(row=0, column=0, padx=20, pady=(20, 2), sticky="w")

        self._loading_step_label = ctk.CTkLabel(
            container,
            text=t["loading_step_1"],
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=PALETTE["accent"],
            anchor="w",
        )
        self._loading_step_label.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="w")

        progress = ctk.CTkProgressBar(
            container,
            mode="indeterminate",
            height=6,
            corner_radius=999,
            progress_color=PALETTE["accent"],
            fg_color=PALETTE["surface_subtle"],
        )
        progress.grid(row=2, column=0, padx=20, pady=(0, 18), sticky="ew")
        progress.start()

        # Shimmer skeleton blocks
        shimmer_wrap = ctk.CTkFrame(container, fg_color="transparent")
        shimmer_wrap.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="ew")
        shimmer_wrap.grid_columnconfigure(0, weight=1)

        self._make_shimmer_block(shimmer_wrap, 132, 12).grid(
            row=0, column=0, pady=(0, 14), sticky="ew"
        )

        tags_row = ctk.CTkFrame(shimmer_wrap, fg_color="transparent")
        tags_row.grid(row=1, column=0, pady=(0, 12), sticky="w")
        for width in (96, 70):
            pill = self._make_shimmer_block(tags_row, 22, 999)
            pill.configure(width=width)
            pill.pack_propagate(False)
            pill.pack(side="left", padx=(0, 8))

        self._make_shimmer_block(shimmer_wrap, 26, 8).grid(
            row=2, column=0, pady=(0, 12), sticky="ew"
        )
        for row_idx, fraction in ((3, 1.0), (4, 0.82), (5, 0.62)):
            line = self._make_shimmer_block(shimmer_wrap, 12, 6)
            line.configure(width=int(300 * fraction))
            line.pack_propagate(False)
            line.grid(row=row_idx, column=0, pady=(0, 10), sticky="w")

        self._animate_shimmer()
        if self.is_analyzing:
            self._loading_step_after_id = self.after(700, self._advance_loading_step)

    def _render_error_result(
        self, title_key: str, detail: str, allow_retry: bool = False
    ) -> None:
        self._last_raw_result = None
        self._last_error_state = (title_key, detail, allow_retry)
        self._clear_result_area()
        t = self._t()
        wrap = self._current_wrap_width()

        container = ctk.CTkFrame(
            self.result_scroll,
            corner_radius=14,
            fg_color=PALETTE["alert_bg"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        container.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        container.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            container,
            text=t.get(title_key, title_key),
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=PALETTE["alert_fg"],
            anchor="w",
        ).grid(row=0, column=0, padx=20, pady=(18, 6), sticky="w")

        err_label = ctk.CTkLabel(
            container,
            text=detail,
            font=ctk.CTkFont(size=13),
            text_color=PALETTE["text_secondary"],
            justify="left",
            wraplength=wrap,
            anchor="w",
        )
        err_label.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="ew")
        self._register_wrappable(err_label, inset=0)

        if allow_retry:
            ctk.CTkButton(
                container,
                text=t["retry_model_btn"],
                command=self._start_model_loader,
                height=34,
                corner_radius=8,
                fg_color=PALETTE["surface"],
                hover_color=PALETTE["surface_subtle"],
                text_color=PALETTE["text_primary"],
                border_width=1,
                border_color=PALETTE["border_strong"],
                font=ctk.CTkFont(size=12, weight="bold"),
            ).grid(row=2, column=0, padx=20, pady=(0, 18), sticky="w")

    def _render_prediction_result(
        self, pred: FormattedPrediction, reference: dict | None = None
    ) -> None:
        self._last_error_state = None
        self._clear_result_area()
        t = self._t()
        wrap = self._current_wrap_width()

        status_colors = {
            "healthy": (PALETTE["healthy_bg"], PALETTE["healthy_fg"]),
            "alert": (PALETTE["alert_bg"], PALETTE["alert_fg"]),
            "neutral": (PALETTE["neutral_bg"], PALETTE["neutral_fg"]),
        }
        badge_bg, badge_fg = status_colors.get(
            pred.status, (PALETTE["neutral_bg"], PALETTE["neutral_fg"])
        )

        body = ctk.CTkFrame(self.result_scroll, fg_color="transparent")
        body.grid(row=0, column=0, padx=8, pady=4, sticky="ew")
        body.grid_columnconfigure(0, weight=1)

        badges_row = ctk.CTkFrame(body, fg_color="transparent")
        badges_row.grid(row=0, column=0, pady=(4, 12), sticky="w")

        status_pill = ctk.CTkFrame(badges_row, corner_radius=999, fg_color=badge_bg)
        status_pill.pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            status_pill,
            text=f"●  {pred.status_label}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=badge_fg,
            padx=12,
            pady=4,
        ).pack()

        crop_pill = ctk.CTkFrame(
            badges_row,
            corner_radius=999,
            fg_color=PALETTE["surface_subtle"],
        )
        crop_pill.pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            crop_pill,
            text=pred.plant,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=PALETTE["text_secondary"],
            padx=12,
            pady=4,
        ).pack()

        if pred.confidence is not None:
            conf_pill = ctk.CTkFrame(
                badges_row,
                corner_radius=999,
                fg_color=PALETTE["surface_subtle"],
            )
            conf_pill.pack(side="left")
            ctk.CTkLabel(
                conf_pill,
                text=f"{pred.confidence:.1f}{t['confidence_suffix']}",
                font=ctk.CTkFont(size=12),
                text_color=PALETTE["text_muted"],
                padx=12,
                pady=4,
            ).pack()

        title_label = ctk.CTkLabel(
            body,
            text=pred.condition,
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=PALETTE["text_primary"],
            justify="left",
            wraplength=wrap,
            anchor="w",
        )
        title_label.grid(row=1, column=0, pady=(0, 14), sticky="ew")
        self._register_wrappable(title_label, inset=0)

        ctk.CTkFrame(body, height=1, fg_color=PALETTE["border"]).grid(
            row=2, column=0, pady=(0, 16), sticky="ew"
        )

        self._add_detail_card(
            body, row=3, title=t["cause_label"].upper(), text=pred.cause, wrap=wrap
        )
        self._add_detail_card(
            body, row=4, title=t["cure_label"].upper(), text=pred.cure, wrap=wrap
        )
        next_row = 5
        if reference is not None:
            self._add_reference_check(body, row=5, reference=reference, t=t)
            next_row = 6

        ctk.CTkButton(
            body,
            text=t["scan_another_btn"],
            command=self._reset_for_next_scan,
            height=36,
            corner_radius=9,
            fg_color=PALETTE["surface_subtle"],
            hover_color=PALETTE["border"],
            text_color=PALETTE["text_primary"],
            border_width=1,
            border_color=PALETTE["border"],
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=next_row, column=0, pady=(8, 4), sticky="w")

    def _add_reference_check(
        self,
        parent: ctk.CTkFrame,
        row: int,
        reference: dict,
        t: dict[str, str],
    ) -> None:
        verdict = reference.get("verdict", "review")
        if verdict in ("match", "consistent"):
            badge_bg, badge_fg = PALETTE["healthy_bg"], PALETTE["healthy_fg"]
        else:
            badge_bg, badge_fg = PALETTE["alert_bg"], PALETTE["alert_fg"]

        panel = ctk.CTkFrame(
            parent,
            corner_radius=12,
            fg_color=PALETTE["bg"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        panel.grid(row=row, column=0, pady=(0, 12), sticky="ew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)

        header = ctk.CTkFrame(panel, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, padx=14, pady=(12, 10), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=t["ref_title"].upper(),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["text_muted"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        verdict_pill = ctk.CTkFrame(header, corner_radius=999, fg_color=badge_bg)
        verdict_pill.grid(row=0, column=1, sticky="e")
        ctk.CTkLabel(
            verdict_pill,
            text=reference.get("verdict_label", ""),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=badge_fg,
            padx=10,
            pady=3,
        ).pack()

        actual_box = ctk.CTkFrame(
            panel,
            corner_radius=10,
            fg_color=PALETTE["surface"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        actual_box.grid(row=1, column=0, padx=(14, 5), pady=(0, 14), sticky="nsew")
        actual_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            actual_box,
            text=t["ref_actual_label"].upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=PALETTE["text_muted"],
            anchor="w",
        ).grid(row=0, column=0, padx=12, pady=(10, 2), sticky="w")
        ctk.CTkLabel(
            actual_box,
            text=reference.get("actual_condition", ""),
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=PALETTE["text_primary"],
            justify="left",
            anchor="w",
            wraplength=190,
        ).grid(row=1, column=0, padx=12, pady=(0, 2), sticky="ew")
        if reference.get("actual_plant"):
            ctk.CTkLabel(
                actual_box,
                text=reference["actual_plant"],
                font=ctk.CTkFont(size=11),
                text_color=PALETTE["text_secondary"],
                justify="left",
                anchor="w",
                wraplength=190,
            ).grid(row=2, column=0, padx=12, pady=(0, 10), sticky="ew")

        predicted_box = ctk.CTkFrame(
            panel,
            corner_radius=10,
            fg_color=PALETTE["accent_soft"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        predicted_box.grid(row=1, column=1, padx=(5, 14), pady=(0, 14), sticky="nsew")
        predicted_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            predicted_box,
            text=t["ref_predicted_label"].upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=PALETTE["text_muted"],
            anchor="w",
        ).grid(row=0, column=0, padx=12, pady=(10, 2), sticky="w")
        ctk.CTkLabel(
            predicted_box,
            text=reference.get("predicted_condition", ""),
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=PALETTE["text_primary"],
            justify="left",
            anchor="w",
            wraplength=190,
        ).grid(row=1, column=0, padx=12, pady=(0, 2), sticky="ew")
        if reference.get("predicted_plant"):
            ctk.CTkLabel(
                predicted_box,
                text=reference["predicted_plant"],
                font=ctk.CTkFont(size=11),
                text_color=PALETTE["text_secondary"],
                justify="left",
                anchor="w",
                wraplength=190,
            ).grid(row=2, column=0, padx=12, pady=(0, 10), sticky="ew")

    def _add_detail_card(
        self, parent: ctk.CTkFrame, row: int, title: str, text: str, wrap: int
    ) -> None:
        block = ctk.CTkFrame(
            parent,
            corner_radius=12,
            fg_color=PALETTE["bg"],
            border_width=1,
            border_color=PALETTE["border"],
        )
        block.grid(row=row, column=0, pady=(0, 12), sticky="ew")
        block.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            block,
            text=title,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["text_muted"],
            anchor="w",
        ).grid(row=0, column=0, padx=16, pady=(14, 4), sticky="w")

        detail_label = ctk.CTkLabel(
            block,
            text=text,
            font=ctk.CTkFont(size=14),
            text_color=PALETTE["text_secondary"],
            justify="left",
            wraplength=max(220, wrap - 32),
            anchor="w",
        )
        detail_label.grid(row=1, column=0, padx=16, pady=(0, 14), sticky="ew")
        self._register_wrappable(detail_label, inset=32)

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-o>", lambda _e: self._choose_image())
        self.bind("<Command-o>", lambda _e: self._choose_image())
        self.bind("<Return>", lambda _e: self._run_analysis())

    def _on_theme_change(self, mode: str) -> None:
        ctk.set_appearance_mode(mode.lower())

    def _on_language_change(self, label: str) -> None:
        new_lang = LANG_LABEL_TO_CODE.get(label, "en")
        if new_lang == self.current_lang:
            return
        self.current_lang = new_lang
        self._apply_static_strings()

        if self.is_analyzing:
            self._render_loading_result()
        elif self._last_raw_result is not None:
            raw_label, confidence = self._last_raw_result
            self._render_localized_prediction(raw_label, confidence)
        elif self._last_error_state is not None:
            title_key, detail, allow_retry = self._last_error_state
            self._render_error_result(title_key, detail, allow_retry=allow_retry)
        else:
            self._render_empty_result()

    def _on_preview_box_click(self, _event) -> None:
        if self.selected_image_path is None:
            self._choose_image()

    def _on_workspace_resize(self, _event) -> None:
        if self._resize_after_id is not None:
            self.after_cancel(self._resize_after_id)
        self._resize_after_id = self.after(70, self._refresh_scaled_elements)

    def _refresh_scaled_elements(self) -> None:
        self._resize_after_id = None
        if self._source_pil_image is not None:
            self._update_preview_image()
        wrap = self._current_wrap_width()
        for label, inset in self._wrappable_labels:
            if label.winfo_exists():
                label.configure(wraplength=max(220, wrap - inset))

    def _start_model_loader(self) -> None:
        self.model_ready = False
        self.model_error = None
        self._sync_model_status_pill()
        self._sync_analyze_button()

        def worker() -> None:
            try:
                self.predictor.load_model()
                self.after(0, self._on_model_loaded)
            except Exception as exc:
                self.after(0, lambda err=str(exc): self._on_model_failed(err))

        threading.Thread(target=worker, daemon=True).start()

    def _on_model_loaded(self) -> None:
        self.model_ready = True
        self.model_error = None
        self._sync_model_status_pill()
        self._sync_analyze_button()
        if not self.is_analyzing and self.selected_image_path is None:
            self._render_empty_result()

    def _on_model_failed(self, error_message: str) -> None:
        self.model_ready = False
        self.model_error = error_message
        self._sync_model_status_pill()
        self._sync_analyze_button()
        self._render_error_result(
            "err_model_load_title", error_message, allow_retry=True
        )

    def _choose_image(self) -> None:
        if self.is_analyzing:
            return
        file_path = filedialog.askopenfilename(
            title=self._t()["select_leaf_prompt"],
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png"),
                ("JPEG images", "*.jpg *.jpeg"),
                ("PNG images", "*.png"),
            ],
        )
        if not file_path:
            return
        self._load_selected_image(Path(file_path))

    def _load_selected_image(self, path: Path) -> None:
        try:
            with Image.open(path) as img:
                normalized = ImageOps.exif_transpose(img).convert("RGB")
            size_bytes = path.stat().st_size
        except Exception as exc:
            self._render_error_result("err_open_image_title", str(exc))
            return

        self.selected_image_path = path
        self._source_pil_image = normalized

        self.empty_prompt.grid_remove()
        self.image_preview_frame.grid(row=0, column=0, sticky="nsew")
        self.preview_box.configure(border_color=PALETTE["border"])

        name_display = path.name if len(path.name) <= 26 else path.name[:23] + "..."
        self.file_meta_label.configure(text=f"{name_display}  ·  {_format_bytes(size_bytes)}")

        self.after(20, self._update_preview_image)
        self._sync_analyze_button()

    def _update_preview_image(self) -> None:
        if self._source_pil_image is None:
            return
        box_w = max(220, self.preview_box.winfo_width() - 32)
        box_h = max(180, self.preview_box.winfo_height() - 88)
        contained = ImageOps.contain(self._source_pil_image, (box_w, box_h))
        self._ctk_preview_image = ctk.CTkImage(
            light_image=contained,
            dark_image=contained,
            size=contained.size,
        )
        self.preview_image_label.configure(image=self._ctk_preview_image)

    def _clear_image(self) -> None:
        if self.is_analyzing:
            return
        self.selected_image_path = None
        self._source_pil_image = None
        self._ctk_preview_image = None
        self.preview_image_label.configure(image=None)
        self.image_preview_frame.grid_remove()
        self.empty_prompt.grid(row=0, column=0, padx=20, pady=20)
        self.preview_box.configure(border_color=PALETTE["border_strong"])
        self._sync_analyze_button()
        if not self.model_error:
            self._render_empty_result()

    def _reset_for_next_scan(self) -> None:
        self._clear_image()
        self._choose_image()

    def _sync_analyze_button(self) -> None:
        t = self._t()
        if self.is_analyzing:
            self.analyze_btn.configure(state="disabled", text=t["analyzing_btn"])
            return
        if not self.model_ready:
            label = (
                t["btn_model_unavailable"]
                if self.model_error
                else t["btn_model_loading"]
            )
            self.analyze_btn.configure(state="disabled", text=label)
            return
        if self.selected_image_path is None:
            self.analyze_btn.configure(state="disabled", text=t["analyze_btn"])
            return
        self.analyze_btn.configure(state="normal", text=t["analyze_btn"])

    def _run_analysis(self) -> None:
        if self.is_analyzing or not self.model_ready or self.selected_image_path is None:
            return

        image_path = self.selected_image_path
        self.is_analyzing = True
        self._sync_analyze_button()
        self._render_loading_result()

        def worker() -> None:
            started_at = time.monotonic()
            try:
                raw_label, confidence = self.predictor.predict_raw(image_path)
                remaining = MIN_ANALYSIS_SECONDS - (time.monotonic() - started_at)
                delay_ms = max(0, int(remaining * 1000))
                self.after(
                    delay_ms,
                    lambda raw=raw_label, conf=confidence: self._on_analysis_success(
                        raw, conf
                    ),
                )
            except Exception as exc:
                self.after(0, lambda err=str(exc): self._on_analysis_error(err))

        threading.Thread(target=worker, daemon=True).start()

    def _render_localized_prediction(
        self, raw_label: dict[str, str], confidence: float | None
    ) -> None:
        localized = format_prediction(
            raw_label, confidence=confidence, lang=self.current_lang
        )
        image_path = self.selected_image_path
        reference = reference_check(
            image_path if image_path is not None else "",
            image_path.name if image_path is not None else None,
            raw_label,
            localized,
            self.predictor.labels,
            lang=self.current_lang,
        )
        self._render_prediction_result(localized, reference)

    def _on_analysis_success(
        self, raw_label: dict[str, str], confidence: float | None
    ) -> None:
        self.is_analyzing = False
        self._last_raw_result = (raw_label, confidence)
        self._sync_analyze_button()
        self._render_localized_prediction(raw_label, confidence)

    def _on_analysis_error(self, error_message: str) -> None:
        self.is_analyzing = False
        self._sync_analyze_button()
        self._render_error_result("err_analysis_failed_title", error_message)


def main() -> None:
    app = PhasalDesktopApp()
    app.mainloop()


if __name__ == "__main__":
    main()
