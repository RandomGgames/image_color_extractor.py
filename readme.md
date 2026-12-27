# Image Color Extractor

A Python utility that extracts unique RGBA colors from images, calculates their pixel frequencies, and generates a visual PNG color palette.

The script preserves transparency, sorts extracted colors by hue and brightness, and provides configurable logging, command-line options, and error handling.

## Features

- **RGBA Color Extraction**
  - Extracts every unique visible RGBA color from an image.
  - Represents colors using 8-digit hexadecimal notation (`#RRGGBBAA`).
  - Ignores fully transparent pixels.
  - Preserves partially transparent pixels as distinct colors.

- **Color Statistics**
  - Counts the number of pixels associated with each unique color.
  - Calculates each color's percentage of the total visible pixels.
  - Displays extracted colors and their statistics in the console.

- **Color Sorting**
  - Sorts colors by hue, brightness, and alpha.
  - Uses HSV color conversion for sorting.
  - Does not use pixel frequency to determine color order.

- **Palette Generation**
  - Generates a PNG image containing one square per unique color.
  - Preserves the original alpha channel of each color.
  - Supports configurable square sizes and maximum image widths through the Python API.
  - Supports transparent or custom RGB/RGBA backgrounds.
  - Automatically calculates the required palette dimensions.

- **File Management**
  - Automatically creates missing output directories.
  - Uses temporary files and atomic replacement when saving palette images.
  - Cleans up temporary files if an operation fails.

- **Logging**
  - Supports console and file logging.
  - Provides verbose and quiet console modes.
  - Supports per-run and per-day log files.
  - Supports log retention based on file count and age.
  - Allows custom log directory configuration.

- **Additional Capabilities**
  - Dry-run mode for extracting colors without generating a palette.
  - Command-line version information.
  - Input validation and exception handling.
  - Meaningful process exit codes.
  - Functions that can be imported into other Python projects.

## Requirements

- Python 3.10 or newer
- Pillow (Python Imaging Library)

The script uses the following Python standard-library modules:

- `argparse`
- `collections`
- `colorsys`
- `datetime`
- `logging`
- `os`
- `pathlib`
- `sys`
- `tempfile`
- `typing`

Only Pillow requires a separate installation.

## Installation

### 1. Download the Script

Save `image_color_extractor.py` to a directory of your choice.

Example project structure:

```text
ImageColorExtractor/
├── image_color_extractor.py
├── input.png
└── README.md
```

The `Logs` directory and output palette are created automatically when the script runs successfully.

### 2. Install Dependencies

Install Pillow using pip:

```bash
python -m pip install Pillow
```

### 3. Verify Installation

Display the script version:

```bash
python image_color_extractor.py --version
```

Expected output:

```text
1.0.0
```

Display available command-line options:

```bash
python image_color_extractor.py --help
```

## Quick Start

Place an image named `input.png` in your current working directory.

Run:

```bash
python image_color_extractor.py
```

By default, the script:

1. Loads `input.png`.
2. Converts the image to RGBA.
3. Extracts all unique visible colors.
4. Counts occurrences of each color.
5. Calculates color percentages.
6. Sorts the colors.
7. Prints color statistics.
8. Generates `output.png`.
9. Writes execution logs.

The default generated palette uses:

- **Square size:** 10 × 10 pixels
- **Maximum width:** 500 pixels
- **Format:** PNG
- **Background:** Transparent

The palette dimensions depend on the number of unique colors.

## Command-Line Usage

General syntax:

```bash
python image_color_extractor.py [options]
```

### Available Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `-i`, `--input` | Path to the source image. | `input.png` |
| `-o`, `--output` | Path for the generated PNG palette. | `output.png` |
| `--dry-run` | Extract and display colors without generating a palette image. | Disabled |
| `-v`, `--verbose` | Enable debug-level console logging. | Disabled |
| `-q`, `--quiet` | Display only error-level messages in the console. | Disabled |
| `--log-dir` | Specify a custom log directory. | `Logs` beside the script |
| `--version` | Display the script version and exit. | N/A |
| `-h`, `--help` | Display command-line help and exit. | N/A |

**Note:** The `--verbose` and `--quiet` arguments are mutually exclusive.

### Examples

#### Extract Colors and Generate a Palette

```bash
python image_color_extractor.py -i "image.png" -o "palette.png"
```

#### Use Absolute Windows Paths

```powershell
python image_color_extractor.py -i "C:\Images\photo.png" -o "C:\Images\palette.png"
```

#### Extract Colors Without Generating a Palette

```bash
python image_color_extractor.py -i "image.png" --dry-run
```

Dry-run mode still loads the image, extracts colors, prints statistics, and performs logging.

It skips palette generation.

#### Enable Verbose Logging

```bash
python image_color_extractor.py -i "image.png" --verbose
```

Verbose mode displays additional debugging information.

#### Enable Quiet Mode

```bash
python image_color_extractor.py -i "image.png" --quiet
```

Quiet mode suppresses informational and debugging log messages.

**Note:** Extracted color statistics are printed directly to standard output and remain visible in quiet mode.

#### Specify a Custom Log Directory

```powershell
python image_color_extractor.py -i "image.png" --log-dir "C:\Logs"
```

#### Combine Multiple Options

```bash
python image_color_extractor.py \
    --input "images/source.png" \
    --output "palettes/result.png" \
    --log-dir "logs" \
    --verbose
```

## How Color Extraction Works

### 1. Image Loading

The script loads the specified image using Pillow:

```python
image = load_image("input.png")
```

The image is converted to RGBA format.

Each pixel is represented by four channels:

```text
(R, G, B, A)
```

Where:

- `R`: Red channel (0–255)
- `G`: Green channel (0–255)
- `B`: Blue channel (0–255)
- `A`: Alpha channel (0–255)

The alpha channel represents transparency.

### 2. Transparent Pixel Handling

Pixels with an alpha value of zero are excluded.

For example:

```text
(255, 0, 0, 0)    Ignored
(255, 0, 0, 128)  Included
(255, 0, 0, 255)  Included
```

Partially transparent and fully opaque pixels are treated as distinct colors.

Consequently:

```text
#FF000080
#FF0000FF
```

represent two different colors.

### 3. Unique Color Identification

The script counts each distinct RGBA tuple using Python's `Counter` collection.

Two pixels are considered the same color only when all four RGBA channel values match.

For example:

```text
#FF0000FF
#FF000080
#FF000040
```

are three distinct colors, even though their RGB components are identical.

### 4. Pixel Frequency

Each color receives a pixel count representing how many times that exact RGBA value appears.

### 5. Percentage Calculation

The percentage of each color is calculated as:

```text
Percentage = (Color Pixel Count / Total Visible Pixels) × 100
```

Fully transparent pixels are excluded from the denominator.

For example, if an image contains 1,000 visible pixels and 250 match a particular color:

```text
Percentage = (250 / 1000) × 100
Percentage = 25%
```

### 6. Color Sorting

Extracted colors are sorted using three values:

1. Hue
2. Brightness
3. Alpha

The script converts RGB values to HSV using Python's `colorsys.rgb_to_hsv()` function.

The resulting sort key is:

```python
(hue, brightness, alpha)
```

Brightness corresponds to the HSV value component.

Pixel frequency does not influence sorting.

## Console Output

Each extracted color is displayed using the following format:

```text
#RRGGBBAA | Pixels:    COUNT | Percentage: PERCENT%
```

Illustrative example:

```text
#FF0000FF | Pixels:      250 | Percentage:  25.000%
#00FF00FF | Pixels:      400 | Percentage:  40.000%
#0000FFFF | Pixels:      350 | Percentage:  35.000%
```

Actual output order depends on the script's color sorting rules.

Percentages are displayed to three decimal places.

Pixel counts include thousands separators.

## Palette Generation

The `generate_color_image()` function creates a PNG palette containing one square for each unique RGBA color.

### Default Command-Line Configuration

The command-line workflow calls:

```python
generate_color_image(
    colors,
    output_path=args.output,
    square_size=10,
    max_width=500
)
```

These values are currently fixed in the command-line workflow.

To change the square size or maximum width, call the function directly or modify the script.

### Palette Layout

Colors are arranged in rows.

The number of squares that fit in each row is calculated as:

```text
Squares Per Row = Maximum Width // Square Size
```

The number of rows is:

```text
Rows = ceil(Total Colors / Squares Per Row)
```

The generated image width is based on the number of occupied columns, up to the configured maximum.

Unused cells in the final row retain the configured background color.

### Transparency

The palette uses RGBA mode.

Each square preserves its original alpha value.

By default, the background is fully transparent:

```python
(0, 0, 0, 0)
```

### Custom Backgrounds

The palette-generation function accepts:

- `None` for a transparent background.
- RGB tuples.
- RGBA tuples.
- Six-character RGB hexadecimal strings.
- Eight-character RGBA hexadecimal strings.

Examples:

```python
background=None
background=(255, 255, 255)
background=(255, 255, 255, 128)
background="#FFFFFF"
background="#FFFFFF80"
```

RGB backgrounds are treated as fully opaque.

### Output Format

Only PNG output is supported by the palette-generation function.

The output path must have a `.png` extension, regardless of letter case.

PNG is required to preserve transparency.

### Safe File Saving

The script:

1. Creates the destination directory if necessary.
2. Creates a temporary PNG file in the destination directory.
3. Saves the generated palette to the temporary file.
4. Replaces the destination file using `os.replace()`.
5. Attempts to remove the temporary file if an error occurs.

**Important:** An existing output file at the specified path will be replaced.

## Programmatic Usage

The script can also be imported into another Python program.

### Load an Image

```python
from image_color_extractor import load_image

image = load_image("input.png")

print(image.size)
print(image.mode)
```

The returned image is in RGBA mode.

### Extract Unique Colors

```python
from image_color_extractor import load_image, extract_colors

image = load_image("input.png")
colors = extract_colors(image)

for color in colors:
    print(color)
```

Each color entry contains:

```python
{
    "hex": "#FF0000FF",
    "count": 250,
    "percentage": 25.0
}
```

The values above are illustrative.

### Generate a Custom Palette

```python
from image_color_extractor import (
    load_image,
    extract_colors,
    generate_color_image
)

image = load_image("input.png")
colors = extract_colors(image)

palette = generate_color_image(
    colors=colors,
    output_path="custom_palette.png",
    square_size=20,
    max_width=800,
    background="#FFFFFF"
)

print(palette.size)
```

### Generate a Palette from Hexadecimal Colors

The palette generator also accepts a list of RGBA hexadecimal strings.

```python
from image_color_extractor import generate_color_image

colors = [
    "#FF0000FF",
    "#00FF00FF",
    "#0000FFFF",
    "#FFFF0080"
]

generate_color_image(
    colors=colors,
    output_path="manual_palette.png",
    square_size=50,
    max_width=200,
    background=None
)
```

Each color must use eight hexadecimal digits.

A leading `#` is optional.

### Parse Hexadecimal Colors

```python
from image_color_extractor import parse_hex_color

rgba = parse_hex_color("#FF000080")

print(rgba)
```

Output:

```text
(255, 0, 0, 128)
```

By default, only eight-character RGBA values are accepted.

To allow six-character RGB values:

```python
rgb = parse_hex_color(
    "#FF0000",
    allow_rgb=True
)

print(rgb)
```

Output:

```text
(255, 0, 0)
```

## Logging

The script provides console and file logging through Python's standard `logging` module.

### Default Logging Behavior

When executed through the command-line interface:

- Console logging uses the `INFO` level.
- File logging uses the `DEBUG` level.
- A new log file is created for each execution.
- Log files are stored in a `Logs` directory beside the script.
- A maximum of 10 log files is retained.
- Older log files are removed according to their modification times.

Example directory structure:

```text
ImageColorExtractor/
├── image_color_extractor.py
├── input.png
├── output.png
├── README.md
└── Logs/
    └── 20260101T120000.123456_ImageColorExtractor.log
```

The log filename above is illustrative.

### Log File Naming

Per-run logs use:

```text
YYYYMMDDTHHMMSS.ffffff_ImageColorExtractor.log
```

The timestamp includes microseconds to reduce filename collisions between executions started within the same second.

### Console Logging Levels

| Mode | Minimum Console Level |
|------|------------------------|
| Default | INFO |
| Verbose | DEBUG |
| Quiet | ERROR |

File logging remains at the `DEBUG` level in the command-line configuration.

### Custom Log Directory

Use:

```bash
python image_color_extractor.py --log-dir "logs"
```

Relative paths are resolved against the current working directory.

### Programmatic Logging Configuration

The `setup_logging()` function provides additional configuration options.

```python
from datetime import timedelta
from pathlib import Path

from image_color_extractor import setup_logging

setup_logging(
    log_mode="per_run",
    log_folder=Path("Logs"),
    max_log_files=10,
    max_log_age=timedelta(days=30)
)
```

### Supported Logging Modes

#### Per-Run Logging

```python
log_mode="per_run"
```

Creates a new timestamped log file for each initialization.

#### Per-Day Logging

```python
log_mode="per_day"
```

Uses a date-specific log file.

When a log message is emitted on a different calendar day, the handler switches to the corresponding daily log file.

### Log Retention

Two optional retention mechanisms are supported:

- `max_log_files`: Maximum number of matching log files to retain.
- `max_log_age`: Maximum permitted log age, measured using file modification time.

Set either option to `None` to disable that retention mechanism.

The active log file is protected from pruning.

**Note:** The command-line interface currently configures per-run logging with a 10-file retention limit. Other logging settings require programmatic configuration or changes to the script.

### Root Logger Behavior

`setup_logging()` configures the Python root logger.

Existing root logger handlers are removed and closed.

Applications importing this module should account for this behavior before calling `setup_logging()`.

## Error Handling

The script validates input files, color values, palette dimensions, output paths, and logging configuration.

### Common Errors

#### Input File Not Found

Occurs when the specified image does not exist.

Example:

```text
Image file not found: input.png
```

Verify that the input path is correct.

#### Image Cannot Be Opened

Occurs when Pillow cannot read or decode the input image.

Verify that the file is a valid image supported by the installed Pillow version.

#### No Visible Pixels

Occurs when every pixel has an alpha value of zero.

Example:

```text
Image contains no visible pixels.
```

At least one pixel must have an alpha value greater than zero.

#### Invalid Hexadecimal Color

Occurs when a color contains an invalid number of hexadecimal digits or invalid characters.

Palette colors must use eight hexadecimal digits.

#### Invalid Palette Dimensions

The following conditions are rejected:

- Square size is not a positive integer.
- Maximum width is not a positive integer.
- Maximum width is smaller than the square size.
- Boolean values are supplied as dimensions.

#### Invalid Output Format

The palette output path must use the `.png` extension.

#### Invalid Background

Background tuples must contain three or four integer channel values.

Each channel must be between 0 and 255.

#### Logging Errors

Logging initialization can fail when a directory or file cannot be created.

The script records the failure when possible and returns an error exit code.

## Exit Codes

The command-line interface uses the following exit codes:

| Code | Meaning |
|------|---------|
| `0` | Execution completed successfully. |
| `1` | An error occurred during execution. |
| `130` | Execution was interrupted by the user. |

These codes can be used by shell scripts and automation tools.

## Important Behavior and Limitations

### All Unique Colors Are Extracted

The script extracts every distinct visible RGBA value.

It does not:

- Quantize colors.
- Merge similar colors.
- Reduce the palette to a fixed number of colors.
- Group colors by perceptual similarity.
- Sort colors by frequency.

Images containing many distinct colors can therefore produce large color lists and palette images.

### Transparency Affects Uniqueness

Pixels with identical RGB values but different nonzero alpha values are counted as different colors.

Fully transparent pixels are excluded entirely.

### Percentages Use Visible Pixels

Color percentages are calculated using only pixels whose alpha value is greater than zero.

Partially transparent pixels each contribute one pixel to the total, regardless of their alpha value.

### Palette Squares Are Not Frequency Weighted

Every unique color receives exactly one square.

A color appearing once receives the same square size as a color appearing thousands of times.

Pixel frequency is reported separately in the console.

### Output PNG Only

The input image can use any format supported by Pillow.

The generated palette must use PNG.

### Command-Line Palette Dimensions

The command-line interface currently uses a fixed square size of 10 pixels and maximum width of 500 pixels.

These settings are configurable through the Python API, but are not exposed as command-line arguments.

### Dry-Run Behavior

Dry-run mode skips palette generation but still performs image loading, color extraction, console output, and logging.

### Performance Considerations

The script processes image pixels and counts unique RGBA values.

Memory usage and execution time depend on the image dimensions and number of distinct colors.

Large images with many unique colors may require substantial memory and produce extensive console output.

## Project Structure

A typical directory structure after execution:

```text
ImageColorExtractor/
├── image_color_extractor.py
├── README.md
├── input.png
├── output.png
└── Logs/
    ├── 20260101T120000.123456_ImageColorExtractor.log
    └── 20260101T130000.654321_ImageColorExtractor.log
```

The filenames and timestamps shown are examples.

The actual structure depends on the configured input, output, and logging paths.

## Troubleshooting

### The Script Cannot Find My Image

Use an absolute path or verify the current working directory.

```bash
python image_color_extractor.py --input "C:\Images\photo.png"
```

### The Palette Contains Too Many Colors

The script extracts exact RGBA values rather than visually similar colors.

Photographs, gradients, and images with transparency variations can contain many distinct colors.

To reduce the number of colors, preprocessing or color quantization would need to be added.

### The Palette Appears Transparent

The default palette background is transparent, and individual squares preserve their original alpha values.

Some image viewers display transparency using a checkerboard pattern.

Use a custom opaque background through the Python API if a solid background is preferred.

### No Palette Was Generated

Check whether:

- `--dry-run` was specified.
- The input image exists.
- The image contains visible pixels.
- The output path ends in `.png`.
- The destination directory is writable.
- An exception was recorded in the log file.

### Too Much Console Output

Use:

```bash
python image_color_extractor.py --quiet
```

This reduces logging output but does not suppress the extracted color statistics.

### Log Files Are Missing

Verify that:

- The logging directory is writable.
- The configured log directory is correct.
- Logging initialization completed successfully.

By default, logs are created in the `Logs` directory beside the Python script.

## Python API Reference

### `load_image(image_path)`

Loads an image and converts it to RGBA.

**Parameters:**

- `image_path`: `Path | str`

**Returns:**

- `PIL.Image.Image`

### `parse_hex_color(value, allow_rgb=False)`

Converts a hexadecimal color string into channel values.

**Parameters:**

- `value`: Hexadecimal color string.
- `allow_rgb`: Whether six-character RGB values are accepted.

**Returns:**

- `tuple[int, ...]`

### `extract_colors(image)`

Extracts and sorts unique visible RGBA colors.

**Parameters:**

- `image`: Pillow image.

**Returns:**

- `list[ColorEntry]`

Each entry contains:

- `hex`: RGBA hexadecimal string.
- `count`: Pixel frequency.
- `percentage`: Percentage of visible pixels.

### `generate_color_image(...)`

Generates and saves an RGBA PNG palette.

**Parameters:**

- `colors`: List of color entries or RGBA hexadecimal strings.
- `output_path`: Output PNG path. Default: `output.png`.
- `square_size`: Square dimensions in pixels. Default: `1`.
- `max_width`: Maximum image width in pixels. Default: `100`.
- `background`: Optional RGB/RGBA background. Default: `None`.

**Returns:**

- `PIL.Image.Image`

### `define_args(argv=None)`

Parses command-line arguments.

**Returns:**

- `argparse.Namespace`

### `setup_logging(...)`

Configures console and optional file logging.

**Returns:**

- `Path` to the initial log file.
- `None` when file logging is disabled.

### `main(args)`

Executes the image processing workflow using parsed arguments.

### `cli(argv=None)`

Initializes logging, executes the workflow, and returns a process exit code.

**Returns:**

- `int`

## Potential Future Enhancements

The following features are not currently implemented but could be considered for future versions:

- Configurable palette square sizes through command-line arguments.
- Configurable maximum palette width through command-line arguments.
- Exporting color statistics to CSV or JSON.
- Optional sorting by pixel frequency.
- Color quantization and palette-size limits.
- Filtering colors by minimum pixel frequency.
- Custom palette backgrounds through command-line arguments.
- Generating labeled color swatches.
- Batch processing multiple images.
- Optional suppression of console color statistics.
- Progress reporting for large images.

## Version

**Current Version:** 1.0.0

The version can be displayed using:

```bash
python image_color_extractor.py --version
```

## Dependencies

This project depends on:

- [Python](https://www.python.org/)
- [Pillow](https://pillow.readthedocs.io/)

Install Pillow using:

```bash
python -m pip install Pillow
```
