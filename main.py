import copy
import math
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageDraw, ImageFont, ImageStat, ImageTk


class GelAnnotationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gel Image Annotation Tool")
        self.root.geometry("1000x800")
        self.root.minsize(900, 600)

        self.original_image = None
        self.base_image = None
        self.image = None
        self.padding = {"top": 0, "left": 0, "right": 0}
        self.padding_color = "Black"
        self.image_path = None
        self.annotations = []
        self.rectangles = []
        self.history = []
        self.selected_index = None
        self.selected_rectangle = None
        self.drag_start = None
        self.drag_snapshot = None
        self.drawing_rectangle = False
        self.rectangle_start = None
        self.rectangle_preview = None
        self.rectangle_drag = None
        self.crop_mode = False
        self.crop_start = None
        self.crop_rect = None
        self.marker_values = []
        self.marker_index = 0
        self.marker_x = None
        self.marker_heading = "None"
        self.marker_active = False
        self.display_photo = None

        self.gel_type = tk.StringVar(value="Protein")
        self.annotation_type = tk.StringVar(value="Sample name")
        self.label_text = tk.StringVar()
        self.font_size = tk.StringVar(value="20")
        self.rotation = tk.StringVar(value="0")
        self.text_color = tk.StringVar(value="Auto")
        self.padding_top = tk.StringVar(value="0")
        self.padding_left = tk.StringVar(value="0")
        self.padding_right = tk.StringVar(value="0")
        self.padding_color_value = tk.StringVar(value="Black")
        self.rectangle_color = tk.StringVar(value="Red")
        self.rectangle_thickness = tk.StringVar(value="2")
        self.marker_sizes = tk.StringVar()
        self.marker_unit = tk.StringVar(value="None")
        self.marker_status = tk.StringVar(
            value="Enter comma-separated sizes, then start marker labeling."
        )
        self.file_description = tk.StringVar(value="No image selected")

        self.create_widgets()

    def create_widgets(self):
        controls = ttk.Frame(self.root, padding=10)
        controls.pack(fill="x")

        ttk.Button(controls, text="Open image", command=self.open_image).grid(
            row=0, column=0, padx=(0, 8), pady=4
        )
        ttk.Label(controls, textvariable=self.file_description).grid(
            row=0, column=1, columnspan=5, sticky="w", pady=4
        )

        ttk.Label(controls, text="Gel type:").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Combobox(
            controls,
            textvariable=self.gel_type,
            values=("Protein", "DNA"),
            state="readonly",
            width=12,
        ).grid(row=1, column=1, sticky="w", pady=4)

        ttk.Label(controls, text="Label type:").grid(
            row=1, column=2, sticky="w", padx=(16, 8), pady=4
        )
        ttk.Combobox(
            controls,
            textvariable=self.annotation_type,
            values=("Sample name", "Size (kDa, bp, or kb)"),
            state="readonly",
            width=24,
        ).grid(row=1, column=3, sticky="w", pady=4)

        ttk.Label(controls, text="Label text:").grid(
            row=2, column=0, sticky="w", padx=(0, 8), pady=4
        )
        label_entry = ttk.Entry(controls, textvariable=self.label_text, width=30)
        label_entry.grid(row=2, column=1, columnspan=3, sticky="we", pady=4)
        label_entry.bind("<Return>", self.focus_image)

        ttk.Label(controls, text="Font size (image px):").grid(
            row=2, column=4, sticky="w", padx=(16, 8), pady=4
        )
        ttk.Spinbox(
            controls,
            textvariable=self.font_size,
            from_=8,
            to=200,
            width=6,
        ).grid(row=2, column=5, sticky="w", pady=4)

        ttk.Label(controls, text="Rotation:").grid(
            row=3, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Combobox(
            controls,
            textvariable=self.rotation,
            values=("0", "45", "90"),
            state="readonly",
            width=12,
        ).grid(row=3, column=1, sticky="w", pady=4)

        ttk.Label(controls, text="Text color:").grid(
            row=3, column=2, sticky="w", padx=(16, 8), pady=4
        )
        ttk.Combobox(
            controls,
            textvariable=self.text_color,
            values=("Auto", "Black", "White"),
            state="readonly",
            width=12,
        ).grid(row=3, column=3, sticky="w", pady=4)

        self.update_button = ttk.Button(
            controls, text="Update selected", command=self.update_selected
        )
        self.update_button.grid(row=3, column=4, padx=(16, 4), pady=4)
        self.delete_button = ttk.Button(
            controls, text="Delete selected", command=self.delete_selected
        )
        self.delete_button.grid(row=3, column=5, padx=4, pady=4)
        self.undo_button = ttk.Button(
            controls, text="Undo", command=self.undo, state="disabled"
        )
        self.undo_button.grid(row=4, column=5, sticky="e", padx=4, pady=4)
        controls.columnconfigure(3, weight=1)

        layout_controls = ttk.LabelFrame(
            self.root, text="Crop and extra space", padding=(10, 6)
        )
        layout_controls.pack(fill="x", padx=10, pady=(0, 6))
        self.start_crop_button = ttk.Button(
            layout_controls, text="Start crop", command=self.start_crop
        )
        self.start_crop_button.grid(row=0, column=0, padx=(0, 4), pady=3)
        self.apply_crop_button = ttk.Button(
            layout_controls,
            text="Apply crop",
            command=self.apply_crop,
            state="disabled",
        )
        self.apply_crop_button.grid(row=0, column=1, padx=4, pady=3)
        self.cancel_crop_button = ttk.Button(
            layout_controls,
            text="Cancel crop",
            command=self.cancel_crop,
            state="disabled",
        )
        self.cancel_crop_button.grid(row=0, column=2, padx=4, pady=3)

        ttk.Label(layout_controls, text="Top").grid(
            row=0, column=3, padx=(16, 3), pady=3
        )
        ttk.Spinbox(
            layout_controls, textvariable=self.padding_top, from_=0, to=5000, width=6
        ).grid(row=0, column=4, padx=3, pady=3)
        ttk.Label(layout_controls, text="Left").grid(row=0, column=5, padx=3, pady=3)
        ttk.Spinbox(
            layout_controls, textvariable=self.padding_left, from_=0, to=5000, width=6
        ).grid(row=0, column=6, padx=3, pady=3)
        ttk.Label(layout_controls, text="Right").grid(row=0, column=7, padx=3, pady=3)
        ttk.Spinbox(
            layout_controls, textvariable=self.padding_right, from_=0, to=5000, width=6
        ).grid(row=0, column=8, padx=3, pady=3)
        ttk.Label(layout_controls, text="Background").grid(
            row=0, column=9, padx=(12, 3), pady=3
        )
        ttk.Combobox(
            layout_controls,
            textvariable=self.padding_color_value,
            values=("Black", "White"),
            state="readonly",
            width=8,
        ).grid(row=0, column=10, padx=3, pady=3)
        self.apply_spacing_button = ttk.Button(
            layout_controls, text="Apply space", command=self.apply_spacing
        )
        self.apply_spacing_button.grid(row=0, column=11, padx=(8, 0), pady=3)

        marker_controls = ttk.LabelFrame(
            self.root, text="Marker Labeling", padding=(10, 6)
        )
        marker_controls.pack(fill="x", padx=10, pady=(0, 6))
        ttk.Label(marker_controls, text="Sizes (comma-separated)").grid(
            row=0, column=0, padx=(0, 4), pady=3
        )
        ttk.Entry(marker_controls, textvariable=self.marker_sizes, width=30).grid(
            row=0, column=1, padx=4, pady=3
        )
        ttk.Label(marker_controls, text="Unit heading").grid(
            row=0, column=2, padx=(8, 3), pady=3
        )
        ttk.Combobox(
            marker_controls,
            textvariable=self.marker_unit,
            values=("None", "kDa", "bp", "kb"),
            state="readonly",
            width=8,
        ).grid(row=0, column=3, padx=3, pady=3)
        self.start_marker_button = ttk.Button(
            marker_controls,
            text="Start marker labeling",
            command=self.start_marker_labeling,
        )
        self.start_marker_button.grid(row=0, column=4, padx=(8, 3), pady=3)
        self.cancel_marker_button = ttk.Button(
            marker_controls,
            text="Cancel marker labeling",
            command=self.cancel_marker_labeling,
            state="disabled",
        )
        self.cancel_marker_button.grid(row=0, column=5, padx=3, pady=3)
        ttk.Label(
            marker_controls, textvariable=self.marker_status, anchor="w"
        ).grid(row=1, column=0, columnspan=6, sticky="w", pady=3)

        band_controls = ttk.LabelFrame(
            self.root, text="Band Highlighting", padding=(10, 6)
        )
        band_controls.pack(fill="x", padx=10, pady=(0, 6))
        self.draw_rectangle_button = ttk.Button(
            band_controls,
            text="Draw rectangle",
            command=self.start_rectangle_drawing,
        )
        self.draw_rectangle_button.grid(row=0, column=0, padx=(0, 8), pady=3)
        ttk.Label(band_controls, text="Border color").grid(
            row=0, column=1, padx=(8, 3), pady=3
        )
        ttk.Combobox(
            band_controls,
            textvariable=self.rectangle_color,
            values=("Red", "Black", "White", "Blue", "Green", "Yellow"),
            state="readonly",
            width=10,
        ).grid(row=0, column=2, padx=3, pady=3)
        ttk.Label(band_controls, text="Border thickness (px)").grid(
            row=0, column=3, padx=(8, 3), pady=3
        )
        ttk.Spinbox(
            band_controls,
            textvariable=self.rectangle_thickness,
            from_=1,
            to=20,
            width=5,
        ).grid(row=0, column=4, sticky="w", padx=3, pady=3)
        ttk.Button(
            band_controls,
            text="Apply style",
            command=self.apply_rectangle_style,
        ).grid(row=0, column=5, padx=3, pady=3)
        ttk.Button(
            band_controls,
            text="Delete rectangle",
            command=self.delete_selected_rectangle,
        ).grid(row=0, column=6, padx=3, pady=3)

        self.instruction_label = ttk.Label(
            self.root,
            text=(
                "Enter a label and click to place it. Click a label to select or drag it."
            ),
            padding=(10, 0, 10, 8),
        )
        self.instruction_label.pack(anchor="w")

        self.canvas = tk.Canvas(self.root, background="#333333", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.canvas.bind("<Configure>", self.draw_image)
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)

        buttons = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Preview", command=self.preview_image).pack(
            side="left"
        )
        ttk.Button(buttons, text="Save as PNG", command=self.save_image).pack(
            side="right"
        )

    def open_image(self):
        path = filedialog.askopenfilename(
            title="Open gel image",
            filetypes=(
                ("Image files", "*.png *.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
            ),
        )
        if not path:
            return

        try:
            with Image.open(path) as opened_image:
                image = opened_image.convert("RGB")
        except (OSError, ValueError) as error:
            messagebox.showerror("Could not open image", str(error))
            return

        self.original_image = image.copy()
        self.base_image = image
        self.padding = {"top": 0, "left": 0, "right": 0}
        self.padding_color = "Black"
        self.image = self.build_working_image()
        self.image_path = path
        self.annotations = []
        self.rectangles = []
        self.history = []
        self.selected_index = None
        self.selected_rectangle = None
        self.rectangle_start = None
        self.rectangle_preview = None
        self.rectangle_drag = None
        self.drawing_rectangle = False
        self.crop_mode = False
        self.crop_start = None
        self.crop_rect = None
        self.label_text.set("")
        self.font_size.set(str(min(200, max(14, round(image.width * 0.02)))))
        self.padding_top.set("0")
        self.padding_left.set("0")
        self.padding_right.set("0")
        self.padding_color_value.set("Black")
        self.rectangle_thickness.set("2")
        self.rectangle_color.set("Red")
        self.marker_sizes.set("")
        self.marker_unit.set("None")
        self.marker_values = []
        self.marker_index = 0
        self.marker_x = None
        self.marker_heading = "None"
        self.marker_active = False
        self.marker_status.set(
            "Enter comma-separated sizes, then start marker labeling."
        )
        self.file_description.set(path)
        self.instruction_label.configure(
            text="Enter a label and click to place it. Click a label to select or drag it."
        )
        self.update_undo_button()
        self.update_crop_buttons()
        self.update_marker_buttons()
        self.draw_image()

    def build_working_image(self):
        if self.base_image is None:
            return None

        width = self.base_image.width + self.padding["left"] + self.padding["right"]
        height = self.base_image.height + self.padding["top"]
        image = Image.new("RGB", (width, height), self.padding_color)
        image.paste(self.base_image, (self.padding["left"], self.padding["top"]))
        return image

    def snapshot_state(self):
        return {
            "base_image": self.base_image,
            "padding": self.padding.copy(),
            "padding_color": self.padding_color,
            "annotations": copy.deepcopy(self.annotations),
            "rectangles": copy.deepcopy(self.rectangles),
            "marker_values": self.marker_values.copy(),
            "marker_index": self.marker_index,
            "marker_x": self.marker_x,
            "marker_heading": self.marker_heading,
            "marker_active": self.marker_active,
        }

    def restore_state(self, state):
        self.base_image = state["base_image"]
        self.padding = state["padding"].copy()
        self.padding_color = state["padding_color"]
        self.annotations = copy.deepcopy(state["annotations"])
        self.rectangles = copy.deepcopy(state["rectangles"])
        self.marker_values = state["marker_values"].copy()
        self.marker_index = state["marker_index"]
        self.marker_x = state["marker_x"]
        self.marker_heading = state["marker_heading"]
        self.marker_active = state["marker_active"]
        self.image = self.build_working_image()
        self.padding_top.set(str(self.padding["top"]))
        self.padding_left.set(str(self.padding["left"]))
        self.padding_right.set(str(self.padding["right"]))
        self.padding_color_value.set(self.padding_color)
        self.marker_sizes.set(", ".join(self.marker_values))
        self.marker_unit.set(self.marker_heading)
        self.update_marker_status()
        self.update_marker_buttons()
        self.update_crop_buttons()

    @staticmethod
    def shift_rectangle(rectangle, dx, dy):
        shifted = copy.deepcopy(rectangle)
        shifted["x1"] += dx
        shifted["x2"] += dx
        shifted["y1"] += dy
        shifted["y2"] += dy
        return shifted

    @staticmethod
    def clip_rectangle(rectangle, image_size):
        width, height = image_size
        clipped = copy.deepcopy(rectangle)
        clipped["x1"] = max(0, clipped["x1"])
        clipped["y1"] = max(0, clipped["y1"])
        clipped["x2"] = min(width - 1, clipped["x2"])
        clipped["y2"] = min(height - 1, clipped["y2"])
        if clipped["x1"] >= clipped["x2"] or clipped["y1"] >= clipped["y2"]:
            return None
        return clipped

    def save_history(self):
        self.history.append(self.snapshot_state())
        self.update_undo_button()

    def apply_spacing(self):
        if self.image is None:
            messagebox.showinfo("Open an image", "Open a gel image before adding space.")
            return
        try:
            new_padding = {
                "top": int(self.padding_top.get()),
                "left": int(self.padding_left.get()),
                "right": int(self.padding_right.get()),
            }
        except ValueError:
            messagebox.showerror("Invalid spacing", "Spacing values must be whole numbers.")
            return
        if any(value < 0 or value > 5000 for value in new_padding.values()):
            messagebox.showerror(
                "Invalid spacing", "Spacing values must be between 0 and 5000 pixels."
            )
            return

        new_color = self.padding_color_value.get()
        if new_padding == self.padding and new_color == self.padding_color:
            return

        old_state = self.snapshot_state()
        shift_x = new_padding["left"] - self.padding["left"]
        shift_y = new_padding["top"] - self.padding["top"]
        self.padding = new_padding
        self.padding_color = new_color
        self.image = self.build_working_image()

        annotations = []
        for existing in self.annotations:
            shifted = copy.deepcopy(existing)
            shifted["x"] += shift_x
            shifted["y"] += shift_y
            fitted = self.fit_annotation(shifted)
            if fitted is None:
                self.restore_state(old_state)
                messagebox.showerror(
                    "Label does not fit",
                    "The new image space is too small for an existing label.",
                )
                return
            annotations.append(fitted)

        self.history.append(old_state)
        self.annotations = annotations
        rectangles = []
        for rectangle in self.rectangles:
            shifted = self.shift_rectangle(rectangle, shift_x, shift_y)
            clipped = self.clip_rectangle(shifted, self.image.size)
            if clipped is not None:
                rectangles.append(clipped)
        self.rectangles = rectangles
        self.selected_index = None
        self.selected_rectangle = None
        self.draw_image()
        self.update_undo_button()

    def start_crop(self):
        if self.image is None:
            messagebox.showinfo("Open an image", "Open a gel image before cropping.")
            return
        self.crop_mode = True
        self.crop_start = None
        self.crop_rect = None
        self.selected_index = None
        self.selected_rectangle = None
        self.drag_start = None
        self.drag_snapshot = None
        self.instruction_label.configure(
            text="Drag a rectangle around the area to keep, then choose Apply crop."
        )
        self.update_crop_buttons()
        self.draw_image()

    def cancel_crop(self):
        self.crop_mode = False
        self.crop_start = None
        self.crop_rect = None
        self.instruction_label.configure(
            text="Enter a label and click to place it. Click a label to select or drag it."
        )
        self.update_crop_buttons()
        self.draw_image()

    def update_crop_buttons(self):
        if not hasattr(self, "start_crop_button"):
            return
        tool_active = self.crop_mode or self.drawing_rectangle or self.marker_active
        self.start_crop_button.configure(state="disabled" if tool_active else "normal")
        self.cancel_crop_button.configure(state="normal" if self.crop_mode else "disabled")
        has_crop = self.crop_rect is not None
        self.apply_crop_button.configure(state="normal" if has_crop else "disabled")
        self.apply_spacing_button.configure(
            state="disabled" if tool_active else "normal"
        )
        self.draw_rectangle_button.configure(
            state="disabled" if tool_active else "normal"
        )

    def start_rectangle_drawing(self):
        if self.image is None:
            messagebox.showinfo("Open an image", "Open a gel image before drawing rectangles.")
            return
        self.drawing_rectangle = True
        self.rectangle_start = None
        self.rectangle_preview = None
        self.selected_index = None
        self.selected_rectangle = None
        self.instruction_label.configure(
            text="Drag on the image to draw a rectangle in the selected border color."
        )
        self.update_crop_buttons()
        self.draw_image()

    def get_rectangle_thickness(self):
        try:
            thickness = int(self.rectangle_thickness.get())
        except ValueError:
            messagebox.showerror(
                "Invalid border thickness", "Choose a thickness from 1 to 20 pixels."
            )
            return None
        if not 1 <= thickness <= 20:
            messagebox.showerror(
                "Invalid border thickness", "Choose a thickness from 1 to 20 pixels."
            )
            return None
        return thickness

    def apply_rectangle_style(self):
        if self.selected_rectangle is None:
            messagebox.showinfo("Select a rectangle", "Select a rectangle first.")
            return
        thickness = self.get_rectangle_thickness()
        if thickness is None:
            return
        color = self.rectangle_color.get()
        rectangle = self.rectangles[self.selected_rectangle]
        if rectangle["thickness"] == thickness and rectangle["color"] == color:
            return
        self.save_history()
        rectangle["thickness"] = thickness
        rectangle["color"] = color
        self.draw_image()

    def update_marker_status(self):
        if self.marker_active and self.marker_index < len(self.marker_values):
            self.marker_status.set(
                f"Next marker: {self.marker_values[self.marker_index]}"
            )
        elif self.marker_values and self.marker_index == len(self.marker_values):
            self.marker_status.set("All marker values placed.")
        else:
            self.marker_status.set(
                "Enter comma-separated sizes, then start marker labeling."
            )

    def update_marker_buttons(self):
        if not hasattr(self, "start_marker_button"):
            return
        self.start_marker_button.configure(
            state="disabled" if self.marker_active else "normal"
        )
        self.cancel_marker_button.configure(
            state="normal" if self.marker_active else "disabled"
        )

    def start_marker_labeling(self):
        if self.image is None:
            messagebox.showinfo("Open an image", "Open a gel image before labeling markers.")
            return
        if self.crop_mode or self.drawing_rectangle:
            messagebox.showinfo(
                "Finish the active tool",
                "Finish or cancel the current tool before labeling markers.",
            )
            return

        values = [value.strip() for value in self.marker_sizes.get().split(",")]
        if not values or any(not value for value in values):
            messagebox.showerror(
                "Invalid marker list",
                "Enter marker sizes separated by commas, for example: 100, 75, 50.",
            )
            return
        try:
            size = int(self.font_size.get())
        except ValueError:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return
        if not 8 <= size <= 200:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return

        self.marker_values = values
        self.marker_index = 0
        self.marker_x = None
        self.marker_heading = self.marker_unit.get()
        self.marker_active = True
        self.selected_index = None
        self.selected_rectangle = None
        self.instruction_label.configure(
            text="Click beside each marker band to place the next value."
        )
        self.update_marker_status()
        self.update_marker_buttons()
        self.update_crop_buttons()
        self.draw_image()

    def cancel_marker_labeling(self):
        self.marker_active = False
        self.marker_values = []
        self.marker_index = 0
        self.marker_x = None
        self.marker_heading = self.marker_unit.get()
        self.instruction_label.configure(
            text="Enter a label and click to place it. Click a label to select or drag it."
        )
        self.update_marker_status()
        self.update_marker_buttons()
        self.update_crop_buttons()
        self.draw_image()

    def place_next_marker(self, x, y):
        try:
            size = int(self.font_size.get())
        except ValueError:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return
        if not 8 <= size <= 200:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return

        marker_x = x if self.marker_x is None else self.marker_x
        color = self.text_color.get()
        kind = "Size (kDa, bp, or kb)"
        value_annotation = {
            "text": self.marker_values[self.marker_index],
            "kind": kind,
            "x": marker_x,
            "y": y,
            "font_size": size,
            "rotation": 0,
            "color": color,
        }
        fitted_value = self.fit_annotation(value_annotation)
        if fitted_value is None or fitted_value["x"] != marker_x:
            messagebox.showerror(
                "Marker label does not fit",
                "Click farther from the right edge or use a smaller font size.",
            )
            return

        new_annotations = []
        if self.marker_index == 0 and self.marker_heading != "None":
            heading = copy.deepcopy(value_annotation)
            heading["text"] = self.marker_heading
            heading["y"] = max(0, y - size - 4)
            fitted_heading = self.fit_annotation(heading)
            if fitted_heading is None or fitted_heading["x"] != marker_x:
                messagebox.showerror(
                    "Unit heading does not fit",
                    "Click farther from the right edge or use a smaller font size.",
                )
                return
            new_annotations.append(fitted_heading)

        new_annotations.append(fitted_value)
        self.save_history()
        self.annotations.extend(new_annotations)
        self.marker_x = marker_x
        self.marker_index += 1
        if self.marker_index == len(self.marker_values):
            self.marker_active = False
            self.instruction_label.configure(
                text="All marker values placed. Click a label to edit or move it."
            )
        self.update_marker_status()
        self.update_marker_buttons()
        self.update_crop_buttons()
        self.draw_image()

    def delete_selected_rectangle(self):
        if self.selected_rectangle is None:
            messagebox.showinfo("Select a rectangle", "Select a rectangle first.")
            return
        self.save_history()
        del self.rectangles[self.selected_rectangle]
        self.selected_rectangle = None
        self.draw_image()

    def apply_crop(self):
        if self.crop_rect is None:
            messagebox.showinfo("Select a crop", "Drag a rectangle over the image first.")
            return

        left, top, right, bottom = self.crop_rect
        if right - left < 2 or bottom - top < 2:
            messagebox.showinfo("Select a larger area", "The crop area is too small.")
            return

        old_state = self.snapshot_state()
        cropped = self.image.crop((left, top, right + 1, bottom + 1))
        self.base_image = cropped
        self.padding = {"top": 0, "left": 0, "right": 0}
        self.image = self.build_working_image()

        annotations = []
        for existing in self.annotations:
            shifted = copy.deepcopy(existing)
            shifted["x"] -= left
            shifted["y"] -= top
            fitted = self.fit_annotation(shifted)
            if fitted is None:
                self.restore_state(old_state)
                messagebox.showerror(
                    "Crop is too small",
                    "The crop must be large enough to contain all labels.",
                )
                return
            annotations.append(fitted)

        self.history.append(old_state)
        self.annotations = annotations
        rectangles = []
        for rectangle in self.rectangles:
            shifted = self.shift_rectangle(rectangle, -left, -top)
            clipped = self.clip_rectangle(shifted, self.image.size)
            if clipped is not None:
                rectangles.append(clipped)
        self.rectangles = rectangles
        self.selected_index = None
        self.selected_rectangle = None
        self.padding_top.set("0")
        self.padding_left.set("0")
        self.padding_right.set("0")
        self.crop_mode = False
        self.crop_start = None
        self.crop_rect = None
        self.instruction_label.configure(
            text="Enter a label and click to place it. Click a label to select or drag it."
        )
        self.update_crop_buttons()
        self.update_undo_button()
        self.draw_image()

    def focus_image(self, _event):
        self.canvas.focus_set()

    def get_font(self, size):
        try:
            return ImageFont.truetype("arial.ttf", size)
        except OSError:
            try:
                return ImageFont.truetype("DejaVuSans.ttf", size)
            except OSError:
                return ImageFont.load_default()

    def get_label_image(self, annotation):
        size = annotation["font_size"]
        font = self.get_font(size)
        text = annotation["text"]
        measure_image = Image.new("RGBA", (1, 1))
        measure_draw = ImageDraw.Draw(measure_image)
        bounds = measure_draw.textbbox((0, 0), text, font=font)
        width = max(1, bounds[2] - bounds[0])
        height = max(1, bounds[3] - bounds[1])
        color = self.get_text_color(annotation)
        label = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(label)
        draw.text(
            (-bounds[0], -bounds[1]),
            text,
            font=font,
            fill=color,
        )
        if annotation["kind"] == "Sample name":
            label, anchor_x, anchor_y = self.rotate_sample_label(
                label, annotation["rotation"]
            )
            return label, anchor_x, anchor_y
        if annotation["rotation"]:
            label = label.rotate(
                annotation["rotation"],
                expand=True,
                resample=Image.Resampling.BICUBIC,
            )
        return label, 0, 0

    @staticmethod
    def rotate_sample_label(label, angle):
        width, height = label.size
        if angle == 0:
            return label, width // 2, height

        radians = math.radians(angle)
        cosine = math.cos(radians)
        sine = math.sin(radians)
        corners = (
            (0, -height),
            (width, -height),
            (width, 0),
            (0, 0),
        )
        rotated_corners = [
            (x * cosine + y * sine, -x * sine + y * cosine)
            for x, y in corners
        ]
        min_x = min(point[0] for point in rotated_corners)
        min_y = min(point[1] for point in rotated_corners)
        max_x = max(point[0] for point in rotated_corners)
        max_y = max(point[1] for point in rotated_corners)
        output_size = (
            max(1, math.ceil(max_x - min_x - 1e-9)),
            max(1, math.ceil(max_y - min_y - 1e-9)),
        )
        transform = (
            cosine,
            -sine,
            min_x * cosine - min_y * sine,
            sine,
            cosine,
            height + min_x * sine + min_y * cosine,
        )
        rotated = label.transform(
            output_size,
            Image.Transform.AFFINE,
            transform,
            resample=Image.Resampling.BICUBIC,
        )
        return rotated, round(-min_x), round(-min_y)

    def get_text_color(self, annotation):
        if annotation["color"] != "Auto":
            return annotation["color"].lower()

        x, y = annotation["x"], annotation["y"]
        left = max(0, x - 5)
        top = max(0, y - 5)
        right = min(self.image.width, x + 6)
        bottom = min(self.image.height, y + 6)
        patch = self.image.crop((left, top, right, bottom)).convert("RGB")
        red, green, blue = ImageStat.Stat(patch).mean
        brightness = 0.2126 * red + 0.7152 * green + 0.0722 * blue
        return "black" if brightness >= 128 else "white"

    def get_label_bounds(self, annotation):
        label, anchor_x, anchor_y = self.get_label_image(annotation)
        left = annotation["x"] - anchor_x
        top = annotation["y"] - anchor_y
        return left, top, label.width, label.height

    def fit_annotation(self, annotation):
        annotation = copy.deepcopy(annotation)
        label, anchor_x, anchor_y = self.get_label_image(annotation)
        if label.width > self.image.width or label.height > self.image.height:
            return None

        annotation["x"] = min(
            max(annotation["x"], anchor_x),
            self.image.width - (label.width - anchor_x),
        )
        annotation["y"] = min(
            max(annotation["y"], anchor_y),
            self.image.height - (label.height - anchor_y),
        )
        return annotation

    def annotation_at(self, x, y):
        for index in range(len(self.annotations) - 1, -1, -1):
            left, top, width, height = self.get_label_bounds(self.annotations[index])
            if left <= x < left + width and top <= y < top + height:
                return index
        return None

    def rectangle_at(self, x, y):
        for index in range(len(self.rectangles) - 1, -1, -1):
            rectangle = self.rectangles[index]
            if (
                rectangle["x1"] <= x <= rectangle["x2"]
                and rectangle["y1"] <= y <= rectangle["y2"]
            ):
                return index
        return None

    def rectangle_corner_at(self, x, y):
        layout = self.get_image_layout()
        if layout is None:
            return None
        _left, _top, display_width, _display_height = layout
        scale = display_width / self.image.width
        radius = max(4, round(8 / scale))
        corners = ("top-left", "top-right", "bottom-left", "bottom-right")
        for index in range(len(self.rectangles) - 1, -1, -1):
            rectangle = self.rectangles[index]
            points = (
                (rectangle["x1"], rectangle["y1"]),
                (rectangle["x2"], rectangle["y1"]),
                (rectangle["x1"], rectangle["y2"]),
                (rectangle["x2"], rectangle["y2"]),
            )
            for corner, (corner_x, corner_y) in zip(corners, points):
                if abs(x - corner_x) <= radius and abs(y - corner_y) <= radius:
                    return index, corner
        return None

    def on_mouse_down(self, event):
        if self.image is None:
            messagebox.showinfo("Open an image", "Open a gel image before adding labels.")
            return

        image_position = self.canvas_to_image(event.x, event.y)
        if image_position is None:
            return

        image_x, image_y = image_position
        if self.crop_mode:
            self.crop_start = image_position
            self.crop_rect = (image_x, image_y, image_x, image_y)
            self.draw_image()
            return

        if self.marker_active:
            self.place_next_marker(image_x, image_y)
            return

        if self.drawing_rectangle:
            self.rectangle_start = image_position
            self.rectangle_preview = (image_x, image_y, image_x, image_y)
            self.draw_image()
            return

        corner = self.rectangle_corner_at(image_x, image_y)
        rectangle_index = corner[0] if corner is not None else self.rectangle_at(
            image_x, image_y
        )
        if rectangle_index is not None:
            self.selected_rectangle = rectangle_index
            self.selected_index = None
            rectangle = self.rectangles[rectangle_index]
            self.rectangle_thickness.set(str(rectangle["thickness"]))
            self.rectangle_color.set(rectangle["color"])
            self.rectangle_drag = {
                "index": rectangle_index,
                "operation": "resize" if corner is not None else "move",
                "corner": corner[1] if corner is not None else None,
                "start": image_position,
                "original": copy.deepcopy(rectangle),
                "snapshot": self.snapshot_state(),
            }
            self.draw_image()
            return

        self.selected_rectangle = None
        selected = self.annotation_at(image_x, image_y)
        if selected is not None:
            self.selected_index = selected
            self.drag_start = image_position
            self.drag_snapshot = self.snapshot_state()
            self.load_selected_fields()
            self.draw_image()
            return

        self.selected_index = None
        self.drag_start = None
        self.drag_snapshot = None
        text = self.label_text.get().strip()
        if not text:
            self.draw_image()
            return

        try:
            size = int(self.font_size.get())
        except ValueError:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return
        if not 8 <= size <= 200:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return

        annotation = {
            "text": text,
            "kind": self.annotation_type.get(),
            "x": image_x,
            "y": image_y,
            "font_size": size,
            "rotation": int(self.rotation.get()),
            "color": self.text_color.get(),
        }
        fitted = self.fit_annotation(annotation)
        if fitted is None:
            messagebox.showerror(
                "Label does not fit",
                "Reduce the font size or shorten the label so it fits on the image.",
            )
            return

        self.save_history()
        self.annotations.append(fitted)
        self.label_text.set("")
        self.draw_image()

    def canvas_to_image(self, canvas_x, canvas_y):
        layout = self.get_image_layout()
        if layout is None:
            return None
        left, top, width, height = layout
        if not (left <= canvas_x < left + width and top <= canvas_y < top + height):
            return None
        x = int((canvas_x - left) * self.image.width / width)
        y = int((canvas_y - top) * self.image.height / height)
        return x, y

    def on_mouse_drag(self, event):
        if self.crop_mode and self.crop_start is not None:
            image_position = self.canvas_to_image(event.x, event.y)
            if image_position is None:
                return
            start_x, start_y = self.crop_start
            current_x, current_y = image_position
            self.crop_rect = (
                min(start_x, current_x),
                min(start_y, current_y),
                max(start_x, current_x),
                max(start_y, current_y),
            )
            self.draw_image()
            return

        if self.drawing_rectangle and self.rectangle_start is not None:
            image_position = self.canvas_to_image(event.x, event.y)
            if image_position is None:
                return
            start_x, start_y = self.rectangle_start
            current_x, current_y = image_position
            self.rectangle_preview = (
                min(start_x, current_x),
                min(start_y, current_y),
                max(start_x, current_x),
                max(start_y, current_y),
            )
            self.draw_image()
            return

        if self.rectangle_drag is not None:
            self.drag_rectangle(event)
            return

        if self.selected_index is None or self.drag_start is None:
            return
        image_position = self.canvas_to_image(event.x, event.y)
        if image_position is None:
            return

        start_x, start_y = self.drag_start
        current_x, current_y = image_position
        annotation = self.annotations[self.selected_index]
        moved = copy.deepcopy(annotation)
        moved["x"] += current_x - start_x
        moved["y"] += current_y - start_y
        fitted = self.fit_annotation(moved)
        if fitted is not None:
            self.annotations[self.selected_index] = fitted
            self.drag_start = image_position
            self.draw_image()

    def drag_rectangle(self, event):
        image_position = self.canvas_to_image(event.x, event.y)
        if image_position is None:
            return

        action = self.rectangle_drag
        original = action["original"]
        current_x, current_y = image_position
        start_x, start_y = action["start"]
        moved = copy.deepcopy(original)
        if action["operation"] == "move":
            width = original["x2"] - original["x1"]
            height = original["y2"] - original["y1"]
            moved["x1"] = min(
                max(original["x1"] + current_x - start_x, 0),
                self.image.width - width - 1,
            )
            moved["x2"] = moved["x1"] + width
            moved["y1"] = min(
                max(original["y1"] + current_y - start_y, 0),
                self.image.height - height - 1,
            )
            moved["y2"] = moved["y1"] + height
        else:
            corner = action["corner"]
            if corner in ("top-left", "bottom-left"):
                moved["x1"] = current_x
            else:
                moved["x2"] = current_x
            if corner in ("top-left", "top-right"):
                moved["y1"] = current_y
            else:
                moved["y2"] = current_y
            moved["x1"], moved["x2"] = sorted((moved["x1"], moved["x2"]))
            moved["y1"], moved["y2"] = sorted((moved["y1"], moved["y2"]))

        if moved["x2"] > moved["x1"] and moved["y2"] > moved["y1"]:
            self.rectangles[action["index"]] = moved
            self.draw_image()

    def on_mouse_release(self, _event):
        if self.crop_mode:
            self.crop_start = None
            if self.crop_rect is not None:
                self.instruction_label.configure(
                    text="Crop selected. Apply it, or start another crop selection."
                )
            self.update_crop_buttons()
            self.draw_image()
            return

        if self.drawing_rectangle:
            self.rectangle_start = None
            if self.rectangle_preview is not None:
                left, top, right, bottom = self.rectangle_preview
                if right - left >= 2 and bottom - top >= 2:
                    thickness = self.get_rectangle_thickness()
                    if thickness is not None:
                        self.save_history()
                        self.rectangles.append(
                            {
                                "x1": left,
                                "y1": top,
                                "x2": right,
                                "y2": bottom,
                                "color": self.rectangle_color.get(),
                                "thickness": thickness,
                            }
                        )
                        self.selected_rectangle = len(self.rectangles) - 1
                        self.rectangle_color.set(self.rectangles[-1]["color"])
                        self.rectangle_thickness.set(str(thickness))
                self.drawing_rectangle = False
                self.rectangle_preview = None
                self.instruction_label.configure(
                    text="Click a rectangle to select it; drag its body to move or a corner to resize."
                )
            self.update_crop_buttons()
            self.draw_image()
            return

        if self.rectangle_drag is not None:
            action = self.rectangle_drag
            if self.rectangles != action["snapshot"]["rectangles"]:
                self.history.append(action["snapshot"])
                self.update_undo_button()
            self.rectangle_drag = None
            return

        if (
            self.drag_snapshot is not None
            and self.annotations != self.drag_snapshot["annotations"]
        ):
            self.history.append(self.drag_snapshot)
            self.update_undo_button()
        self.drag_start = None
        self.drag_snapshot = None

    def load_selected_fields(self):
        if self.selected_index is None:
            return
        annotation = self.annotations[self.selected_index]
        self.label_text.set(annotation["text"])
        self.annotation_type.set(annotation["kind"])
        self.font_size.set(str(annotation["font_size"]))
        self.rotation.set(str(annotation["rotation"]))
        self.text_color.set(annotation["color"])

    def update_selected(self):
        if self.selected_index is None:
            messagebox.showinfo("Select a label", "Click a label before updating it.")
            return

        text = self.label_text.get().strip()
        if not text:
            messagebox.showinfo("Enter label text", "Label text cannot be empty.")
            return
        try:
            size = int(self.font_size.get())
        except ValueError:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return
        if not 8 <= size <= 200:
            messagebox.showerror("Invalid font size", "Enter a font size from 8 to 200.")
            return

        updated = copy.deepcopy(self.annotations[self.selected_index])
        updated.update(
            {
                "text": text,
                "kind": self.annotation_type.get(),
                "font_size": size,
                "rotation": int(self.rotation.get()),
                "color": self.text_color.get(),
            }
        )
        fitted = self.fit_annotation(updated)
        if fitted is None:
            messagebox.showerror(
                "Label does not fit",
                "Reduce the font size or shorten the label so it fits on the image.",
            )
            return

        if fitted != self.annotations[self.selected_index]:
            self.save_history()
            self.annotations[self.selected_index] = fitted
        self.load_selected_fields()
        self.draw_image()

    def delete_selected(self):
        if self.selected_index is None:
            messagebox.showinfo("Select a label", "Click a label before deleting it.")
            return

        self.save_history()
        del self.annotations[self.selected_index]
        self.selected_index = None
        self.label_text.set("")
        self.draw_image()

    def undo(self):
        if self.crop_mode or self.crop_rect is not None:
            self.cancel_crop()
            return
        if self.drawing_rectangle:
            self.drawing_rectangle = False
            self.rectangle_start = None
            self.rectangle_preview = None
            self.update_crop_buttons()
            self.draw_image()
            return
        if not self.history:
            return
        state = self.history.pop()
        self.restore_state(state)
        self.selected_index = None
        self.selected_rectangle = None
        self.drag_start = None
        self.drag_snapshot = None
        self.rectangle_drag = None
        self.label_text.set("")
        self.update_undo_button()
        self.draw_image()

    def update_undo_button(self):
        self.undo_button.configure(state="normal" if self.history else "disabled")

    def get_image_layout(self):
        if self.image is None:
            return None

        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        scale = min(
            canvas_width / self.image.width,
            canvas_height / self.image.height,
            1,
        )
        display_width = max(1, round(self.image.width * scale))
        display_height = max(1, round(self.image.height * scale))
        left = (canvas_width - display_width) // 2
        top = (canvas_height - display_height) // 2
        return left, top, display_width, display_height

    def make_annotated_image(self):
        if self.image is None:
            return None

        annotated = self.image.convert("RGBA")
        for annotation in self.annotations:
            label, _, _ = self.get_label_image(annotation)
            left, top, _, _ = self.get_label_bounds(annotation)
            annotated.alpha_composite(label, (left, top))
        draw = ImageDraw.Draw(annotated)
        for rectangle in self.rectangles:
            draw.rectangle(
                (
                    rectangle["x1"],
                    rectangle["y1"],
                    rectangle["x2"],
                    rectangle["y2"],
                ),
                outline=rectangle["color"].lower(),
                width=rectangle["thickness"],
            )
        return annotated.convert("RGB")

    def draw_image(self, _event=None):
        self.canvas.delete("all")
        if self.image is None:
            return

        layout = self.get_image_layout()
        if layout is None:
            return

        left, top, width, height = layout
        image = self.make_annotated_image()
        image = image.resize((width, height), Image.Resampling.LANCZOS)
        self.display_photo = ImageTk.PhotoImage(image)
        self.canvas.create_image(left, top, anchor="nw", image=self.display_photo)

        if self.selected_index is not None:
            box_left, box_top, box_width, box_height = self.get_label_bounds(
                self.annotations[self.selected_index]
            )
            scale_x = width / self.image.width
            scale_y = height / self.image.height
            self.canvas.create_rectangle(
                left + box_left * scale_x,
                top + box_top * scale_y,
                left + (box_left + box_width) * scale_x,
                top + (box_top + box_height) * scale_y,
                outline="#00ff00",
                width=2,
            )
        if self.selected_rectangle is not None:
            rectangle = self.rectangles[self.selected_rectangle]
            scale_x = width / self.image.width
            scale_y = height / self.image.height
            handle_size = 5
            corners = (
                (rectangle["x1"], rectangle["y1"]),
                (rectangle["x2"], rectangle["y1"]),
                (rectangle["x1"], rectangle["y2"]),
                (rectangle["x2"], rectangle["y2"]),
            )
            for corner_x, corner_y in corners:
                screen_x = left + corner_x * scale_x
                screen_y = top + corner_y * scale_y
                self.canvas.create_rectangle(
                    screen_x - handle_size,
                    screen_y - handle_size,
                    screen_x + handle_size,
                    screen_y + handle_size,
                    fill="white",
                    outline="#00aa00",
                    width=2,
                )
        if self.crop_rect is not None:
            crop_left, crop_top, crop_right, crop_bottom = self.crop_rect
            scale_x = width / self.image.width
            scale_y = height / self.image.height
            self.canvas.create_rectangle(
                left + crop_left * scale_x,
                top + crop_top * scale_y,
                left + crop_right * scale_x,
                top + crop_bottom * scale_y,
                outline="#00ffff",
                width=2,
                dash=(6, 4),
            )
        if self.rectangle_preview is not None:
            rect_left, rect_top, rect_right, rect_bottom = self.rectangle_preview
            scale_x = width / self.image.width
            scale_y = height / self.image.height
            self.canvas.create_rectangle(
                left + rect_left * scale_x,
                top + rect_top * scale_y,
                left + rect_right * scale_x,
                top + rect_bottom * scale_y,
                outline=self.rectangle_color.get().lower(),
                width=2,
                dash=(5, 3),
            )

    def preview_image(self):
        image = self.make_annotated_image()
        if image is None:
            messagebox.showinfo("Open an image", "Open a gel image to preview it.")
            return

        window = tk.Toplevel(self.root)
        window.title("Annotated image preview")
        window.geometry("900x700")
        canvas = tk.Canvas(window, background="#333333", highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        preview_photo = [None]

        def draw_preview(_event=None):
            canvas.delete("all")
            canvas_width = canvas.winfo_width()
            canvas_height = canvas.winfo_height()
            scale = min(
                canvas_width / image.width,
                canvas_height / image.height,
                1,
            )
            width = max(1, round(image.width * scale))
            height = max(1, round(image.height * scale))
            left = (canvas_width - width) // 2
            top = (canvas_height - height) // 2
            preview_photo[0] = ImageTk.PhotoImage(
                image.resize((width, height), Image.Resampling.LANCZOS)
            )
            canvas.create_image(left, top, anchor="nw", image=preview_photo[0])

        canvas.bind("<Configure>", draw_preview)

    def save_image(self):
        image = self.make_annotated_image()
        if image is None:
            messagebox.showinfo("Open an image", "Open a gel image before saving.")
            return

        initial_name = "annotated_gel.png"
        if self.image_path:
            initial_name = f"{Path(self.image_path).stem}_annotated.png"

        path = filedialog.asksaveasfilename(
            title="Save annotated image",
            defaultextension=".png",
            initialfile=initial_name,
            filetypes=(("PNG files", "*.png"),),
        )
        if not path:
            return

        try:
            image.save(path, format="PNG")
        except OSError as error:
            messagebox.showerror("Could not save image", str(error))
            return
        messagebox.showinfo("Image saved", f"Annotated image saved to:\n{path}")


def main():
    root = tk.Tk()
    GelAnnotationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
