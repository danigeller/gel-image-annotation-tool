# Gel Image Annotation Tool

## About the Project

As part of my biological research, I frequently use gel electrophoresis to analyze protein samples.

After imaging the gels, I usually annotate them manually using PowerPoint by adding sample names and molecular weight markers.

The goal of this project is to create a simple desktop application that makes this process easier and faster.

## Main Features

The application should allow users to:

- Upload a gel image in PNG or JPG format.
- Select the gel type: DNA or protein.
- Display the uploaded image within the application.
- Add sample names above the gel lanes.
- Add molecular weight labels (kDa) for protein gels or DNA size labels (bp or kb) for DNA gels.
- Manually select the position of each label by clicking on the image.
- Preview the annotated image.
- Save the annotated image as a PNG file without changing the original image.

## Technical Requirements

The application should use:

- Python for the main application logic.
- Tkinter to create a graphical user interface (GUI).
- Pillow for image processing and saving annotated images.
- A requirements.txt file listing the required external Python libraries.

The application should run locally on the computer without requiring a web browser or an internet connection.

## Project Goal

The goal is to create a simple and user-friendly tool that researchers can use to annotate gel images without needing additional image editing software.

The first version will focus on manual annotation without automatic lane or band detection. Additional features may be added later based on testing and user feedback.
