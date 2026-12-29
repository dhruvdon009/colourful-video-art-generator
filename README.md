# Colourful Video Art Generator

A Python-based video processing tool that transforms ordinary videos into colourful, character-based visual art while preserving the original audio when available.

## Preview

<!-- Add an approved project preview here -->

## Features

- Converts video frames into colourful character-based visual art.
- Enhances image saturation and brightness.
- Preserves the original video's frame rate.
- Retains the original audio when an audio stream is available.
- Automatically calculates output dimensions based on the input video's aspect ratio.
- Displays processing progress in the terminal.
- Uses temporary output processing to improve reliability.
- Prevents accidental overwriting of existing output files.
- Handles processing errors and temporary-file cleanup.

## Project Status

**Current Version: 1.1**

Version 1.1 introduces reliability improvements, including safe output protection, temporary processing and improved error handling.

## Project Structure

```text
project/
│
├── assets/
│
├── input/
│   └── .gitkeep
│
├── output/
│   └── .gitkeep
│
├── video_art.py
├── requirements.txt
├── README.md
└── .gitignore
```

| File / Folder | Description |
|---|---|
| `video_art.py` | Main video processing program |
| `requirements.txt` | Required Python packages |
| `input/` | Directory for the source video |
| `output/` | Directory for the generated video |
| `assets/` | Project preview and supporting assets |
| `.gitignore` | Files excluded from Git tracking |
| `README.md` | Project documentation |

## Requirements

Before running the program, make sure you have:

- Python 3.9 or newer (Python 3.13 tested).
- FFmpeg installed and accessible through system PATH.
- The Python packages listed in `requirements.txt`.

### Python Dependencies

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

### FFmpeg Installation

FFmpeg is a separate system program and is not included in `requirements.txt`.

On Windows, install FFmpeg using its official distribution instructions and add its executable directory to your system PATH.

Verify the installation:

```bash
ffmpeg -version
```

Restart your terminal after configuring PATH.

## Installation and Usage

### Step 1: Download the Project

Download the repository as a ZIP file from GitHub and extract it, or clone the repository using Git.

Open a terminal inside the extracted project directory.

### Step 2: Prepare the Input Video

Place your source video inside the `input` folder.

Rename the video to:

```text
video.mp4
```

The expected location is:

```text
input/video.mp4
```

### Step 3: Install Dependencies

Run:

```bash
python -m pip install -r requirements.txt
```

Make sure FFmpeg is also installed and available through PATH.

### Step 4: Run the Program

Execute:

```bash
python video_art.py
```

The program automatically reads the input video and begins processing its frames.

### Step 5: Access the Generated Video

After successful processing, the generated video will be available at:

```text
output/video_art.mp4
```

The output retains the original audio when an audio stream is available.

## Customization

The visual output can be customized by modifying the settings inside `video_art.py`.

| Setting | Description |
|---|---|
| `COLS` | Controls the horizontal character rendering detail |
| `CHARS` | Defines the characters used to create the visual effect |
| `SATURATION` | Controls colour intensity |
| `BRIGHTNESS` | Controls brightness |
| `BRIGHTNESS_OFFSET` | Adds an additional brightness adjustment |
| `PROGRESS_INTERVAL` | Controls how frequently processing progress is displayed |

### Customization Tips

- Increasing `COLS` can improve visual detail but also increases processing requirements.
- Adjusting `CHARS` changes the appearance of the character-based artwork.
- Increasing `SATURATION` produces more intense colours.
- Adjusting `BRIGHTNESS` changes the overall brightness of the output.

Experiment with these settings to achieve different visual styles.

## Safe Output Protection

Version 1.1 includes protection against accidental overwriting of existing output files.

When the program detects that `output/video_art.mp4` already exists, it stops instead of replacing the existing file.

To generate another video:

1. Open the `output` directory.
2. Rename or move the existing `video_art.mp4`.
3. Run the program again.

**Important:** Existing output files are not automatically deleted or replaced.

## Troubleshooting

| Problem | Possible Solution |
|---|---|
| Input video not found | Make sure `input/video.mp4` exists |
| Module not found | Run `python -m pip install -r requirements.txt` |
| FFmpeg not found | Install FFmpeg and configure system PATH |
| Cannot open video | Check the video file format and integrity |
| Output already exists | Rename or move the existing output file |
| Processing fails | Review the error message displayed in the terminal |
| Audio missing | Check whether the original video contains an audio stream |
| Processing is slow | Try reducing `COLS` or using a lower-resolution input video |

## Technology Stack

- **Python** — Main programming language
- **OpenCV** — Video frame processing
- **NumPy** — Numerical and array operations
- **Pillow** — Character rendering and image manipulation
- **FFmpeg** — Video encoding and audio handling

## Important Notes

- The required input filename is `video.mp4`.
- The source video must be placed inside the `input` directory.
- Generated videos are saved inside the `output` directory.
- Existing output files are protected from accidental overwriting.
- Processing time depends on video duration, resolution and available hardware.
- FFmpeg must be installed separately.
- Use source videos that you own or have permission to process.
- Before sharing generated videos publicly, make sure you have the necessary rights to the source material.

## Version History

### Version 1.1

- Added safe output protection.
- Introduced temporary output processing.
- Improved error handling.
- Improved cleanup of temporary processing files.

### Version 1.0

- Initial implementation.
- Character-based video rendering.
- Colour and brightness enhancement.
- Original audio preservation when available.