"""
Extract unique RGBA colors from an image and generate a visual color palette.

The script analyzes an input image, identifies every unique visible RGBA
color, counts how frequently each color appears, and calculates its
percentage of the total visible pixels.

Colors are represented using 8-character hexadecimal values (RRGGBBAA).
Fully transparent pixels (alpha = 0) are ignored regardless of their RGB
values. Partially transparent pixels are retained as distinct colors.

The extracted colors are sorted by hue, brightness, and alpha, then
printed to the console. A palette image is generated with one square
per unique color, preserving the original alpha values.

Features:
  - Extract unique RGBA colors from an image.
  - Represent colors using 8-character hexadecimal values.
  - Ignore fully transparent pixels regardless of RGB values.
  - Preserve partially transparent pixels.
  - Calculate pixel counts and color percentages.
  - Sort colors by hue, brightness, and alpha.
  - Generate a customizable PNG color palette.
  - Preserve transparency in the generated palette.
  - Automatically create output directories when necessary.
  - Safely save output images using temporary files.
  - Configurable console and file logging.
  - Automatic log rotation and cleanup.
  - Dry-run mode to preview operations without generating an image.

Usage:
  python script.py [options]

Arguments:
  -i, --input       Path to the source image (default: input.png).
  -o, --output      Path for the generated palette (default: output.png).
  --dry-run         Extract and display colors without generating an image.
  -v, --verbose     Enable debug-level console logging.
  -q, --quiet       Display only error messages in the console.
  --log-dir         Override the default log directory.
  --version         Display the script version.

Examples:
  Extract colors and generate a palette:
    python script.py -i "C:\\Images\\test.png" -o "C:\\Images\\palette.png"

  Extract colors without generating a palette:
    python script.py -i "C:\\Images\\test.png" --dry-run

  Enable verbose logging:
    python script.py -i "C:\\Images\\test.png" -v

  Specify a custom log directory:
    python script.py -i "C:\\Images\\test.png" --log-dir "C:\\Logs"

Dependencies:
  - Python 3.10+
  - Pillow (PIL)

Install dependencies:
  pip install Pillow

Exit codes:
  0   Execution completed successfully.
  1   An error occurred during execution.
  130 Execution interrupted by the user.

Notes:
  Ai assisted in the generation of this script.
"""

from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Literal, TypedDict, cast
import argparse
import colorsys
import logging
import os
import sys
import tempfile

from PIL import Image
from PIL import ImageDraw

SCRIPT_NAME = "ImageColorExtractor"  # "image_color_extractor.py"
__version__ = "1.0.0"

logger = logging.getLogger(__name__)


class ColorEntry(TypedDict):
    """Information associated with a unique RGBA color."""

    hex: str
    count: int
    percentage: float


def load_image(image_path: Path | str) -> Image.Image:
    """
    Load an image from a file path and convert it to RGBA.

    Args:
        image_path: Path to the image file.

    Returns:
        PIL.Image.Image: Loaded image converted to RGBA.

    Raises:
        FileNotFoundError: If the image file does not exist.
        OSError: If the image cannot be opened or read.
        ValueError: If the image cannot be decoded.
    """
    image_path = Path(image_path).expanduser()

    if not image_path.is_file():
        raise FileNotFoundError(f"Image file not found: {image_path}")

    with Image.open(image_path) as source:
        image = source.convert("RGBA")

    logger.debug("Successfully loaded image: %s (%s x %s)", image_path, image.width, image.height)
    return image


def parse_hex_color(value: str, allow_rgb: bool = False) -> tuple[int, ...]:
    """
    Convert a hexadecimal color string into RGB or RGBA values.

    Args:
        value: Hexadecimal color, with or without a leading #.
        allow_rgb: Whether 6-character RGB colors are accepted.
            If False, only 8-character RGBA colors are accepted.

    Returns:
        tuple[int, ...]: RGB or RGBA color values.

    Raises:
        TypeError: If value is not a string.
        ValueError: If the hexadecimal color is invalid.
    """
    if not isinstance(value, str):
        raise TypeError("Hexadecimal color must be a string.")

    hex_color = value[1:] if value.startswith("#") else value
    valid_lengths = (6, 8) if allow_rgb else (8,)

    if len(hex_color) not in valid_lengths:
        expected = "6 or 8" if allow_rgb else "8"
        raise ValueError(f"Hexadecimal color must contain {expected} characters.")

    try:
        channels = tuple(int(hex_color[i:i + 2], 16) for i in range(0, len(hex_color), 2))

    except ValueError:
        raise ValueError(f"Invalid hexadecimal color: {value}") from None

    return channels


def extract_colors(image: Image.Image) -> list[ColorEntry]:
    """
    Extract all unique visible RGBA colors from an image.

    Fully transparent pixels are ignored.
    Partially transparent pixels are retained.

    Colors are sorted by:
      1. Hue
      2. Brightness
      3. Alpha

    Frequency does not affect sorting.
    """
    if not isinstance(image, Image.Image):
        raise TypeError("image must be a PIL Image.")

    rgba_image = image.convert("RGBA")
    pixels = cast(list[tuple[int, int, int, int]], cast(object, rgba_image.getdata()))    # Explicitly type pixels as RGBA tuples.
    color_counts: Counter[tuple[int, int, int, int]] = Counter(pixel for pixel in pixels if pixel[3] != 0)  # Count unique visible RGBA colors.

    if not color_counts:
        raise ValueError("Image contains no visible pixels.")

    total_pixels = sum(color_counts.values())
    colors: list[ColorEntry] = []
    for (r, g, b, a), count in color_counts.items():
        colors.append({
            "hex": f"#{r:02X}{g:02X}{b:02X}{a:02X}",
            "count": count,
            "percentage": (count / total_pixels) * 100,
        })

    def sort_key(color: ColorEntry) -> tuple[float, float, int]:
        r, g, b, a = parse_hex_color(color["hex"])
        hue, _, brightness = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        return hue, brightness, a

    colors.sort(key=sort_key)
    logger.debug("Extracted %d unique visible colors.", len(colors))
    return colors


def generate_color_image(colors: list[ColorEntry] | list[str], output_path: Path | str = Path("output.png"), square_size: int = 1, max_width: int = 100, background: tuple[int, ...] | str | None = None) -> Image.Image:
    """
    Generate a PNG image containing one square per unique RGBA color.

    Colors must use 8-character RGBA hexadecimal values (RRGGBBAA).

    Args:
        colors: Color list from extract_colors(), or a list of
            8-character RGBA hexadecimal strings.
        output_path: Output PNG image path.
        square_size: Width and height of each color square.
        max_width: Maximum output image width in pixels.
        background: Background color for unused spaces.
            None defaults to full transparency.
            Accepts an RGB/RGBA tuple or hexadecimal string.

    Returns:
        PIL.Image.Image: Generated RGBA palette image.

    Raises:
        TypeError: If an argument has an invalid type.
        ValueError: If colors, dimensions, background, or output
            path are invalid.
        OSError: If the output image cannot be saved.
    """
    output_path = Path(output_path).expanduser()
    temp_file_path: Path | None = None

    try:
        if output_path.suffix.lower() != ".png":
            raise ValueError("Output image must use the PNG format to preserve transparency.")
        if not colors:
            raise ValueError("Color list cannot be empty.")
        if not isinstance(square_size, int) or isinstance(square_size, bool) or square_size <= 0:
            raise ValueError("Square size must be a positive integer.")
        if not isinstance(max_width, int) or isinstance(max_width, bool) or max_width <= 0:
            raise ValueError("Maximum width must be a positive integer.")
        if max_width < square_size:
            raise ValueError("Maximum width cannot be smaller than square size.")

        # Normalize background color to RGBA
        if background is None:
            rgba_background = (0, 0, 0, 0)
        elif isinstance(background, str):
            parsed_background = parse_hex_color(background, allow_rgb=True)
            if len(parsed_background) == 3:
                red, green, blue = parsed_background
                rgba_background = (red, green, blue, 255)
            else:
                red, green, blue, alpha = parsed_background
                rgba_background = (red, green, blue, alpha)

        elif isinstance(background, tuple):
            if len(background) not in (3, 4):
                raise ValueError("Background must contain 3 or 4 color values.")
            if any(not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 255 for value in background):
                raise ValueError("Background color values must be integers from 0 to 255.")
            if len(background) == 3:
                red, green, blue = background
                rgba_background = (red, green, blue, 255)
            else:
                red, green, blue, alpha = background
                rgba_background = (red, green, blue, alpha)

        else:
            raise TypeError("Background must be an RGB/RGBA tuple, hexadecimal string, or None.")

        squares_per_row = max_width // square_size  # Determine how many squares fit per row
        total_colors = len(colors)
        columns = min(total_colors, squares_per_row)
        rows = (total_colors + squares_per_row - 1) // squares_per_row
        image_width = columns * square_size
        image_height = rows * square_size
        # Create transparent RGBA image
        palette_image = Image.new("RGBA", (image_width, image_height), rgba_background)
        draw = ImageDraw.Draw(palette_image)
        # Draw each color square
        for index, color_data in enumerate(colors):
            if isinstance(color_data, str):
                hex_color = color_data
            elif isinstance(color_data, dict):
                hex_color = color_data.get("hex")
                if not isinstance(hex_color, str):
                    raise ValueError(f"Color entry {index} must contain a valid 'hex' string.")
            else:
                raise TypeError(f"Invalid color entry at index {index}: {type(color_data).__name__}")

            rgba = parse_hex_color(hex_color)
            # Calculate square position
            column = index % squares_per_row
            row = index // squares_per_row
            x = column * square_size
            y = row * square_size
            draw.rectangle((x, y, x + square_size - 1, y + square_size - 1), fill=rgba)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(mode="wb", dir=output_path.parent, suffix=".png", delete=False) as temp_file:
            temp_file_path = Path(temp_file.name)
        palette_image.save(temp_file_path, format="PNG")
        os.replace(temp_file_path, output_path)
        temp_file_path = None
        logger.info("Generated palette image: %s (%s x %s, %s colors)", output_path, image_width, image_height, total_colors)
        return palette_image

    finally:
        if temp_file_path is not None:
            try:
                temp_file_path.unlink(missing_ok=True)
            except OSError:
                logger.exception("Failed to clean up temporary file: %s", temp_file_path)


def main(args: argparse.Namespace) -> None:
    """
    Execute the image color extraction and palette generation workflow.

    Args:
        args: Parsed command-line arguments.
    """
    logger.debug("Inputs: %s", ", ".join(f"{name}={value!r}" for name, value in vars(args).items()))
    args.input = args.input.expanduser()

    image = load_image(args.input)
    logger.info("Loaded image: %s (%s x %s)", args.input, image.width, image.height)

    colors = extract_colors(image)
    logger.info("Extracted %s unique colors.", len(colors))

    for color in colors:
        logger.debug("%s | Pixels: %8s | Percentage: %7.3f%%", color["hex"], f"{color['count']:,}", color["percentage"])

    # Generate palette image
    if args.dry_run:
        logger.info("Dry run: Would generate palette image at %s", args.output)
    else:
        generate_color_image(colors, output_path=args.output, square_size=10, max_width=500)
        logger.info("Palette image saved to: %s", args.output)


def define_args(argv: list[str] | None = None) -> argparse.Namespace:
    """
    Parse command-line arguments.

    Args:
        argv: Optional argument list. Uses sys.argv when None.

    Returns:
        argparse.Namespace: Parsed command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description="Extract unique RGBA image colors and generate a color palette."
    )

    # General
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--dry-run", action="store_true", help="Extract and display colors without generating an image.")

    # Input / Output
    input_group = parser.add_argument_group("Input / Output")

    input_group.add_argument(
        "-i", "--input",
        type=Path,
        default=Path("input.png"),
        help="Input image path (default: input.png)."
    )

    input_group.add_argument(
        "-o", "--output",
        type=Path,
        default=Path("output.png"),
        help="Output PNG palette path (default: output.png)."
    )

    # Logging
    logging_group = parser.add_argument_group("Logging")
    noise = logging_group.add_mutually_exclusive_group()

    noise.add_argument("-v", "--verbose", action="store_true", help="Show debug messages in the console.")
    noise.add_argument("-q", "--quiet", action="store_true", help="Show only errors in the console.")

    logging_group.add_argument("--log-dir", type=Path, help="Override the default log folder.")

    return parser.parse_args(argv)


def setup_logging(
    log_mode: Literal["per_run", "per_day"] = "per_run",
    log_folder: Path = Path(r"C:\ProgramData\RandomGgames") / SCRIPT_NAME / "Logs",
    console_level: int = logging.INFO,
    file_level: int = logging.DEBUG,
    enable_file_logging: bool = True,
    max_log_files: int | None = None,
    max_log_age: timedelta | None = None,
    date_format: str = "%Y-%m-%dT%H:%M:%S",
    console_message_format: str = "%(message)s",
    file_message_format: str = "%(asctime)s.%(msecs)03d [%(levelname)s] %(message)s",
) -> Path | None:
    """
    Configure console and optional file logging for this script.

    Existing root logger handlers are closed and replaced.

    File logging supports two modes:
    - per_run: Create a new timestamped log file for each execution.
    - per_day: Append to a date-specific log file, automatically switching
      files when a log message is emitted on a new calendar day.

    Existing logs for this script are pruned according to max_log_files
    and max_log_age, measured from modification time. The active log file
    is never pruned.

    Args:
        log_mode: File logging strategy. Either "per_run" or "per_day".
        log_folder: Directory for log files. Relative paths are resolved
            from the current working directory.
        console_level: Minimum severity level written to the console.
        file_level: Minimum severity level written to the log file.
        enable_file_logging: Whether to create a log file.
        max_log_files: Maximum number of this script's log files to keep.
            None disables count-based pruning.
        max_log_age: Remove this script's logs older than this duration.
            None disables age-based pruning.
        date_format: Date format used in log timestamps.
        console_message_format: Logging format string for console messages.
        file_message_format: Logging format string for file messages.

    Returns:
        The initial log file path, or None when file logging is disabled.
        In per_day mode, the active file path changes when the date changes.

    Raises:
        TypeError: If configuration types are invalid.
        ValueError: If configuration values are invalid.
        OSError: If the log directory or log file cannot be created.
    """
    # Validate configuration
    if not isinstance(log_mode, str):
        raise TypeError("log_mode must be a string.")
    if log_mode not in ("per_run", "per_day"):
        raise ValueError("log_mode must be 'per_run' or 'per_day'.")
    if max_log_files is not None:
        if isinstance(max_log_files, bool) or not isinstance(max_log_files, int):
            raise TypeError("max_log_files must be an integer or None.")
        if max_log_files < 1:
            raise ValueError("max_log_files must be at least 1 or None.")
    if max_log_age is not None:
        if not isinstance(max_log_age, timedelta):
            raise TypeError("max_log_age must be a timedelta or None.")
        if max_log_age < timedelta(0):
            raise ValueError("max_log_age must be non-negative or None.")
    if isinstance(console_level, bool) or not isinstance(console_level, int):
        raise TypeError("console_level must be an integer.")
    if isinstance(file_level, bool) or not isinstance(file_level, int):
        raise TypeError("file_level must be an integer.")
    if not isinstance(enable_file_logging, bool):
        raise TypeError("enable_file_logging must be a boolean.")

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Configure console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(console_level)
    console_handler.setFormatter(logging.Formatter(console_message_format, datefmt=date_format))
    root_logger.addHandler(console_handler)

    # Close existing handlers
    for handler in root_logger.handlers[:]:
        if handler is console_handler:
            continue

        root_logger.removeHandler(handler)

        try:
            handler.close()
        except Exception:
            root_logger.exception("Failed to close existing logging handler.")

    if not enable_file_logging:
        root_logger.debug("File logging disabled.")
        return None

    try:
        script_stem = SCRIPT_NAME
        log_dir = Path(log_folder).expanduser().resolve()
        log_dir.mkdir(parents=True, exist_ok=True)

        root_logger.debug("Log directory: %s", log_dir)

        def prune_logs(active_path: Path) -> None:
            """Remove old log files belonging to this script."""
            if max_log_files is None and max_log_age is None:
                return

            script_suffix = f"_{script_stem}"
            script_logs = [
                path for path in log_dir.glob("*.log")
                if path.name == f"{script_stem}.log" or path.stem.endswith(script_suffix)
            ]

            # Age-based pruning
            if max_log_age is not None:
                expiration_time = datetime.now().timestamp() - max_log_age.total_seconds()

                for old_log in script_logs[:]:
                    if old_log == active_path:
                        continue

                    try:
                        if old_log.stat().st_mtime < expiration_time:
                            old_log.unlink()
                            script_logs.remove(old_log)

                    except FileNotFoundError:
                        script_logs.remove(old_log)

                    except OSError:
                        root_logger.exception("Failed to remove expired log: %s", old_log)

            # Count-based pruning
            if max_log_files is not None:
                log_times = []

                for path in script_logs:
                    try:
                        log_times.append((path, path.stat().st_mtime))
                    except FileNotFoundError:
                        continue
                    except OSError:
                        root_logger.exception("Failed to inspect log file: %s", path)

                log_times.sort(key=lambda item: item[1])

                while len(log_times) > max_log_files:
                    oldest = next((item for item in log_times if item[0] != active_path), None)

                    if oldest is None:
                        break

                    oldest_path = oldest[0]

                    try:
                        oldest_path.unlink()
                    except FileNotFoundError:
                        pass
                    except OSError:
                        root_logger.exception("Failed to remove old log: %s", oldest_path)
                        break

                    log_times.remove(oldest)

        # Create file handler
        if log_mode == "per_run":
            # Microseconds prevent runs started in the same second
            # from overwriting each other's logs.
            timestamp = datetime.now().strftime("%Y%m%dT%H%M%S.%f")
            log_path = log_dir / f"{timestamp}_{script_stem}.log"
            file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")

        else:  # "per day"
            class DailyFileHandler(logging.FileHandler):
                """Switch log files when the local calendar date changes."""

                def __init__(self) -> None:
                    self.current_date = datetime.now().date()
                    initial_path = self.path_for_date(self.current_date)
                    super().__init__(initial_path, mode="a", encoding="utf-8")

                @staticmethod
                def path_for_date(log_date: date) -> Path:
                    return log_dir / f"{log_date.strftime('%Y%m%d')}_{script_stem}.log"

                def emit(self, record: logging.LogRecord) -> None:
                    record_date = datetime.fromtimestamp(record.created).date()

                    if record_date != self.current_date:
                        self.acquire()

                        try:
                            if record_date != self.current_date:
                                new_path = self.path_for_date(record_date)

                                if self.stream is not None:
                                    self.stream.close()
                                    self.stream = None

                                self.baseFilename = str(new_path)
                                self.mode = "a"
                                self.stream = self._open()
                                self.current_date = record_date

                                prune_logs(new_path)

                        finally:
                            self.release()

                    super().emit(record)

            file_handler = DailyFileHandler()
            log_path = Path(file_handler.baseFilename)

        # Configure file handler
        file_handler.setLevel(file_level)
        file_handler.setFormatter(logging.Formatter(file_message_format, datefmt=date_format))
        root_logger.addHandler(file_handler)

        # Prune old logs after initializing the active file
        prune_logs(log_path)

        return log_path

    except Exception:
        root_logger.exception("Failed to initialize file logging.")
        raise


def cli(argv: list[str] | None = None) -> int:
    """Parse arguments, set up logging, run main() and return the exit code."""
    args = define_args(argv)
    log_path: Path | None = None
    try:
        log_path = setup_logging(
            log_mode="per_run",
            log_folder=Path(__file__).resolve().parent / "Logs" if args.log_dir is None else args.log_dir,  # Delete for release, replace with: log_folder=args.log_dir,
            max_log_files=10,
            console_level=logging.DEBUG if args.verbose else logging.ERROR if args.quiet else logging.INFO,
            console_message_format="%(asctime)s [%(levelname)s] %(message)s" if args.verbose else "%(message)s",
        )
        print(f"Log file path: \"{log_path}\"")
        noisy_loggers = [
            "asyncio",
            "boto3",
            "botocore",
            "httpcore",
            "httpx",
            "matplotlib",
            "paramiko",
            "PIL",
            "requests",
            "selenium",
            "sqlalchemy",
            "urllib3",
        ]
        for name in noisy_loggers:
            logging.getLogger(name).setLevel(logging.WARNING)
        main(args)
        return 0

    except KeyboardInterrupt:
        print()
        logger.warning("Operation interrupted by user.")
        return 130

    except Exception:
        print()
        logger.exception("A fatal error has occurred.")
        if log_path:
            logger.error("Log file: %s", log_path)
        return 1


if __name__ == "__main__":
    exit_code = cli()
    # input("Press Enter to exit...")
    sys.exit(exit_code)
