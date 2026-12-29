
import cv2
import numpy as np
import subprocess
import shutil
import math
import os
import tempfile

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


# ==================================================
# COLOURFUL VIDEO ART GENERATOR
# Version: 1.1
# ==================================================


# PROJECT DIRECTORIES

BASE_DIR = Path(__file__).resolve().parent

INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

VIDEO = INPUT_DIR / "video.mp4"
OUTPUT = OUTPUT_DIR / "video_art.mp4"


# RENDERING SETTINGS

COLS = 180
CHARS = " .:-=+*cs#%@"

CW = 6
CH = 10


# VISUAL SETTINGS

SATURATION = 1.4
BRIGHTNESS = 1.3
BRIGHTNESS_OFFSET = 30


# PROCESSING SETTINGS

PROGRESS_INTERVAL = 30
DEFAULT_FPS = 30.0
FONT_SIZE = 10


# ==================================================
# CONFIGURATION VALIDATION
# ==================================================

def validate_settings():

    if COLS <= 0:
        raise ValueError("COLS must be greater than zero.")

    if not CHARS:
        raise ValueError("Character set cannot be empty.")

    if CW <= 0 or CH <= 0:
        raise ValueError("Character dimensions must be positive.")

    if FONT_SIZE <= 0:
        raise ValueError("FONT_SIZE must be positive.")

    if PROGRESS_INTERVAL <= 0:
        raise ValueError(
            "PROGRESS_INTERVAL must be greater than zero."
        )

    if not math.isfinite(SATURATION) or SATURATION < 0:
        raise ValueError("Invalid SATURATION value.")

    if not math.isfinite(BRIGHTNESS) or BRIGHTNESS < 0:
        raise ValueError("Invalid BRIGHTNESS value.")

    if not math.isfinite(BRIGHTNESS_OFFSET):
        raise ValueError("Invalid BRIGHTNESS_OFFSET value.")


# ==================================================
# FONT LOADING
# ==================================================

def load_font():

    fonts = [
        # Windows
        "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/consola.ttf",

        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",

        # macOS
        "/System/Library/Fonts/Menlo.ttc",

        # Local fallback
        "DejaVuSansMono-Bold.ttf",
        "cour.ttf"
    ]

    for name in fonts:

        try:
            return ImageFont.truetype(
                name,
                FONT_SIZE
            )

        except OSError:
            continue

    print("Warning: Using Pillow default font.")

    return ImageFont.load_default(size=FONT_SIZE)


# ==================================================
# CHARACTER ATLAS
# ==================================================

def build_atlas():

    font = load_font()
    atlas = []

    for char in CHARS:

        img = Image.new(
            "L",
            (CW, CH),
            0
        )

        draw = ImageDraw.Draw(img)

        draw.text(
            (0, -1),
            char,
            fill=255,
            font=font
        )

        atlas.append(
            np.array(
                img,
                dtype=np.float32
            ) / 255
        )

    return np.stack(atlas)


# ==================================================
# FRAME CONVERSION
# ==================================================

def to_art(frame, atlas, cols, rows):

    small = cv2.resize(
        frame,
        (cols, rows),
        interpolation=cv2.INTER_AREA
    )

    # Character selection

    gray = cv2.cvtColor(
        small,
        cv2.COLOR_BGR2GRAY
    )

    indices = (
        gray.astype(np.float32)
        / 256
        * len(CHARS)
    ).astype(int)

    indices = np.clip(
        indices,
        0,
        len(CHARS) - 1
    )

    # Colour enhancement

    hsv = cv2.cvtColor(
        small,
        cv2.COLOR_BGR2HSV
    ).astype(np.float32)

    hsv[..., 1] = np.clip(
        hsv[..., 1] * SATURATION,
        0,
        255
    )

    hsv[..., 2] = np.clip(
        hsv[..., 2] * BRIGHTNESS + BRIGHTNESS_OFFSET,
        0,
        255
    )

    colour = cv2.cvtColor(
        hsv.astype(np.uint8),
        cv2.COLOR_HSV2BGR
    ).astype(np.float32)

    # Character mask

    mask = atlas[indices].transpose(
        0, 2, 1, 3
    ).reshape(
        rows * CH,
        cols * CW,
        1
    )

    # Expand colour pixels

    big = np.repeat(
        np.repeat(
            colour,
            CH,
            axis=0
        ),
        CW,
        axis=1
    )

    # Combine colour and character mask

    result = big * (0.3 + 0.7 * mask)

    return np.clip(
        result,
        0,
        255
    ).astype(np.uint8)


# ==================================================
# VIDEO VALIDATION
# ==================================================

def validate_video():

    validate_settings()

    if not VIDEO.is_file():

        raise FileNotFoundError(
            f"Input video not found: {VIDEO}"
        )

    if VIDEO.resolve() == OUTPUT.resolve():

        raise ValueError(
            "Input and output paths cannot be identical."
        )

    if shutil.which("ffmpeg") is None:

        raise FileNotFoundError(
            "FFmpeg not found. Install FFmpeg "
            "and add it to PATH."
        )


# ==================================================
# PROCESS CLEANUP
# ==================================================

def stop_process(process):

    if process is None:
        return

    if process.poll() is not None:
        return

    if process.stdin and not process.stdin.closed:

        try:
            process.stdin.close()

        except OSError:
            pass

    if process.poll() is None:

        process.terminate()

        try:
            process.wait(timeout=5)

        except subprocess.TimeoutExpired:

            process.kill()
            process.wait()


# ==================================================
# MAIN PROCESSING
# ==================================================

def main():

    validate_video()

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # SAFE MODE: Never overwrite existing output

    if OUTPUT.exists():

        raise FileExistsError(
            f"Output already exists: {OUTPUT}\n"
            "Rename or move the existing output "
            "before running the program again."
        )

    cap = cv2.VideoCapture(
        str(VIDEO)
    )

    if not cap.isOpened():

        cap.release()

        raise RuntimeError(
            "Cannot open input video. "
            "Check its format and integrity."
        )

    ff = None
    temp_output = None

    error_log_path = OUTPUT_DIR / "ffmpeg_error.log"

    try:

        fps = cap.get(
            cv2.CAP_PROP_FPS
        )

        if not math.isfinite(fps) or fps <= 0:
            fps = DEFAULT_FPS

        total_frames = int(
            cap.get(
                cv2.CAP_PROP_FRAME_COUNT
            )
        )

        ok, frame = cap.read()

        if not ok:

            raise RuntimeError(
                "No readable frames found in input video."
            )

        height, width = frame.shape[:2]

        rows = max(
            1,
            round(
                COLS
                * height
                / width
                * CW
                / CH
            )
        )

        out_w = COLS * CW
        out_h = rows * CH

        # Ensure even dimensions

        out_w += out_w % 2
        out_h += out_h % 2

        print("\n====================================")
        print("       VIDEO ART GENERATOR V1.1")
        print("====================================")

        print(f"Input: {VIDEO.name}")
        print(f"Original resolution: {width}x{height}")
        print(f"Render grid: {COLS}x{rows}")
        print(f"Output resolution: {out_w}x{out_h}")
        print(f"FPS: {fps:.2f}")
        print(f"Output: {OUTPUT}")

        print("Safe mode: ENABLED")
        print("====================================\n")

        atlas = build_atlas()

        processed = 0

        # Create a temporary output in the same directory.
        # It will only become the final output after success.

        fd, temp_name = tempfile.mkstemp(
            prefix=".video_art_",
            suffix=".mp4",
            dir=OUTPUT_DIR
        )

        os.close(fd)

        temp_output = Path(temp_name)

        # FFmpeg configuration

        ffmpeg_command = [

            "ffmpeg",
            "-y",
            "-loglevel",
            "error",

            # Generated video frames

            "-f",
            "rawvideo",

            "-pix_fmt",
            "bgr24",

            "-s",
            f"{out_w}x{out_h}",

            "-r",
            str(fps),

            "-i",
            "-",

            # Original video for audio

            "-i",
            str(VIDEO),

            # Stream selection

            "-map",
            "0:v:0",

            "-map",
            "1:a?",

            # Video encoding

            "-c:v",
            "libx264",

            "-crf",
            "22",

            "-preset",
            "medium",

            "-pix_fmt",
            "yuv420p",

            # Audio encoding

            "-c:a",
            "aac",

            "-shortest",

            str(temp_output)
        ]

        # FFmpeg execution

        with open(
            error_log_path,
            "w",
            encoding="utf-8"
        ) as error_log:

            try:

                ff = subprocess.Popen(
                    ffmpeg_command,
                    stdin=subprocess.PIPE,
                    stderr=error_log
                )

            except OSError as exc:

                raise RuntimeError(
                    f"Could not start FFmpeg: {exc}"
                ) from exc

            try:

                while ok:

                    if ff.poll() is not None:

                        raise RuntimeError(
                            "FFmpeg stopped unexpectedly."
                        )

                    art = to_art(
                        frame,
                        atlas,
                        COLS,
                        rows
                    )

                    ff.stdin.write(
                        art.tobytes()
                    )

                    processed += 1

                    # Progress reporting

                    if processed % PROGRESS_INTERVAL == 0:

                        if total_frames > 0:

                            percent = (
                                processed / total_frames
                            ) * 100

                            print(
                                f"\rProcessing: {percent:.1f}% "
                                f"({processed}/{total_frames})",
                                end="",
                                flush=True
                            )

                        else:

                            print(
                                f"\rFrames processed: {processed}",
                                end="",
                                flush=True
                            )

                    ok, frame = cap.read()

                ff.stdin.close()

                return_code = ff.wait()

            except (BrokenPipeError, OSError) as exc:

                stop_process(ff)
                raise RuntimeError(
                    f"Video encoding pipe failed: {exc}"
                ) from exc

            finally:

                if ff.stdin and not ff.stdin.closed:

                    try:
                        ff.stdin.close()

                    except OSError:
                        pass

        print()

        if return_code != 0:

            error = error_log_path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            raise RuntimeError(
                f"FFmpeg processing failed:\n{error}"
            )

        # Verify temporary output

        if not temp_output.is_file() or temp_output.stat().st_size == 0:

            raise RuntimeError(
                "FFmpeg finished without producing a valid output file."
            )

        # Atomic no-overwrite publication.
        # os.link fails if OUTPUT already exists.

        try:

            os.link(
                temp_output,
                OUTPUT
            )

        except FileExistsError:

            raise FileExistsError(
                f"Output appeared during processing: {OUTPUT}. "
                "Existing file was not overwritten."
            )

        # Remove temporary file after successful publication

        temp_output.unlink()
        temp_output = None

        print("\n====================================")
        print("          PROCESS COMPLETED")
        print("====================================")

        print(f"Frames processed: {processed}")
        print(f"Output file: {OUTPUT}")
        print(f"Resolution: {out_w}x{out_h}")

        print("Safe mode: Output published without overwriting.")
        print("====================================")

    finally:

        stop_process(ff)

        cap.release()

        if temp_output is not None and temp_output.exists():

            try:
                temp_output.unlink()

            except OSError:
                print(
                    f"Warning: Could not remove temporary file: "
                    f"{temp_output}"
                )

        # Remove temporary error log after successful processing

        if OUTPUT.is_file() and OUTPUT.stat().st_size > 0:

            if error_log_path.exists():

                try:
                    error_log_path.unlink()

                except OSError:
                    pass


# ==================================================
# PROGRAM ENTRY POINT
# ==================================================

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:

        print("\nProcessing cancelled by user.")

    except (FileExistsError, FileNotFoundError, ValueError, RuntimeError) as exc:

        raise SystemExit(f"\nERROR: {exc}")
