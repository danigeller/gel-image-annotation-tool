# Gel Image Annotation Tool

## About the Project

As part of my biological research, I frequently use gel electrophoresis to analyze protein samples.

After imaging the gels, I usually annotate them manually using PowerPoint by adding sample names and molecular weight markers.

The goal of this project is to create a simple desktop application that makes this process easier and faster.

## Main Features

The application allows users to:

- Upload a gel image in PNG or JPG format.
- Select the gel type: DNA or protein.
- Display the uploaded image within the application.
- Add sample names above the gel lanes.
- Add molecular weight labels (kDa) for protein gels or DNA size labels (bp or kb) for DNA gels.
- Place marker sizes one at a time from a comma-separated list.
- Manually select the position of each label by clicking on the image.
- Select and drag existing labels, edit or delete them, and undo the last change.
- Change label font size, rotation, and text color.
- Crop the image manually and add a black or white margin above and beside it.
- Draw multiple transparent rectangles with colored borders around bands.
- Select, move, resize, recolor, and delete rectangles, and change their border thickness.
- Preview the annotated image.
- Save the annotated image as a PNG file without changing the original image.

## Technical Requirements

The application uses:

- Python for the main application logic.
- Tkinter to create a graphical user interface (GUI).
- Pillow for image processing and saving annotated images.
- A requirements.txt file listing the required external Python libraries.

The application should run locally on the computer without requiring a web browser or an internet connection.

## Project Goal

The goal is to create a simple and user-friendly tool that researchers can use to annotate gel images without needing additional image editing software.

The first version focuses on manual gel image annotation. Additional features may be added later based on testing and user feedback.

## Installation

Python 3.9 or later is recommended. Tkinter is included with most standard Python installations. Pillow is installed from `requirements.txt`.

On Windows, open PowerShell in the project folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux, run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Running the Application

From the project folder on Windows, run:

```powershell
.\.venv\Scripts\python.exe main.py
```

On macOS or Linux, run:

```bash
.venv/bin/python main.py
```

Use **Open image** to select a PNG or JPG image. Choose the gel type and label type, enter the label text, then click where it should appear on the image. For unrotated sample names, click above the corresponding lane to center the name there. Rotated sample names start at the click position and extend upwards. For protein sizes, include kDa in the label; for DNA sizes, include bp or kb.

For a marker ladder, enter comma-separated values such as `100, 75, 50, 37, 25, 20, 15`. Optionally choose a unit heading (`kDa`, `bp`, or `kb`), then select **Start marker labeling**. Click beside each marker band in order; the next value is shown in the status line and every value uses the first click's horizontal position. The optional unit heading is placed above the first value. Select **Cancel marker labeling** to stop placing values; labels already placed remain and can be edited or deleted individually.

Click an existing label to select it, then drag to move it. To edit it, change the controls and choose **Update selected**; **Delete selected** removes it. **Undo** reverses the last placement, edit, move, crop, spacing change, or deletion. Sample names can be rotated by 0, 45, or 90 degrees. Text color can be chosen automatically from the image brightness or set to black or white.

Choose **Start crop**, drag a rectangle around the part of the image to keep, then select **Apply crop**. To add space, enter the desired top, left, and right margins in pixels, choose a black or white background, and select **Apply space**. The gel pixels are copied without resampling; the original image remains unchanged. Use **Preview** to check the annotations, and **Save as PNG** to save a separate annotated copy that matches the preview.

In **Band Highlighting**, choose a border color (red, black, white, blue, green, or yellow) and thickness, then select **Draw rectangle** and drag around a band. Repeat to add more rectangles. Click a rectangle to select it, drag its body to move it, or drag a corner handle to resize it. Change the selected rectangle's color or thickness and choose **Apply style**. **Delete rectangle** removes the selection, and **Undo** reverses rectangle actions. Rectangles have transparent interiors and are included in both the preview and exported PNG.
