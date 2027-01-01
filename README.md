<p align="center">
  <img src="docs/images/paint-icon.png" alt="Paint for macOS application icon" width="128" height="128" />
</p>

<h1 align="center">Paint for macOS</h1>

**Simple. Creative. Familiar. Built for Mac.**

Paint for macOS is a lightweight desktop drawing and image-editing application inspired by the familiar Windows 11 Paint experience. It brings essential painting tools, shapes, layers and image-editing features to a native macOS window, with a clean dark interface and an entirely local editing workflow.

![Version](https://img.shields.io/badge/version-1.0.0-blue) ![macOS](https://img.shields.io/badge/macOS-13.0%2B-lightgrey) ![Universal Binary](https://img.shields.io/badge/Universal%20Binary-arm64%20%7C%20x86__64-blueviolet) ![Swift](https://img.shields.io/badge/Swift-AppKit%20%2B%20WebKit-F05138)

**Apple Silicon & Intel · Offline editing · No account required**

[![Download for macOS](https://img.shields.io/badge/Download%20for%20macOS-DMG-0078D4?style=for-the-badge&logo=apple&logoColor=white)](../../releases/latest)

[Latest release](../../releases/latest) · [Installation guide](#installation)

![Paint for macOS v1.0.0 running in Dark Mode on macOS](docs/images/paint-macos.webp)

*Paint for macOS v1.0.0 — dark ribbon interface and native macOS window controls.*

## Overview

Paint for macOS is designed for quick sketches, annotations, basic image editing and everyday creative work. Its familiar ribbon organizes tools into Selection, Image, Tools, Brushes, Shapes, Colors and Layers, making it easy to start drawing without a complicated workflow.

The application uses Swift, AppKit and the system WebKit engine. No Electron runtime, external server or cloud AI service is required for core editing.

## Features

### Drawing & Painting

- Pencil, eraser, fill bucket, eyedropper and magnifier.
- Nine brush presets with adjustable freehand size and opacity.
- White canvas background and layer-aware erasing.
- Primary and secondary color sampling using the eyedropper.
- Accurate drawing coordinates after rotating or flipping an image.

### Shapes & Colors

- 23 built-in shapes, including geometric shapes, lines, curves, arrows, stars and callouts.
- Customizable outline and fill styles.
- Independent shape outline thickness: 1, 3, 5 or 8 px.
- Separate size controls for pencil, brush and eraser tools.
- Primary and secondary colors, 20 standard colors and 10 custom color slots.
- Custom color editing with RGB and HEX values.

### Selection & Image Editing

- Rectangular and free-form selection, select all, invert and transparent selection.
- Cut, copy, paste, move and crop selected content.
- Rotate by 90°, 180° or a custom angle; flip horizontally or vertically.
- Resize and skew images with optional aspect-ratio locking in the resize dialog.
- Eight independent canvas resize handles for free resizing without stretching existing artwork.
- Offline color-based background removal for solid or near-solid backgrounds.

### Layers & Editing History

- Create, rename, duplicate, reorder, hide and delete layers.
- Undo and redo editing operations.
- Save editable multilayer projects in `.paintproj` format.
- Export flattened artwork in supported image formats.

### Native macOS Experience

- Native window controls and improved title-bar dragging.
- Click-triggered ribbon dropdown menus.
- Native open and save dialogs, clipboard integration, printing and sharing.
- Set an image as the desktop wallpaper.
- Full-screen editing and an unsaved-change indicator in the window title.

### Workspace Customization

- Zoom from 10% to 800%, fit to window and actual-size viewing.
- Rulers, gridlines and thumbnail preview.
- Live cursor coordinates and canvas dimensions in the status bar.
- Independent canvas width and height adjustment.

## Text Formatting

Add text directly to the canvas with customizable formatting.

| Option | Support |
| --- | --- |
| Font | Font family and size |
| Style | Bold, italic, underline and strikethrough |
| Alignment | Left, center and right |
| Colors | Text color and optional background |

Text is rasterized when committed to a layer.

## File Compatibility

| Format | Open | Save / Export | Description |
| --- | :---: | :---: | --- |
| PNG | Yes | Yes | Lossless image, supports transparency |
| JPEG / JPG | Yes | Yes | Common flattened image format |
| BMP | Yes | Yes | Bitmap image |
| WebP | Conditional | Conditional | Depends on system WebKit support |
| `.paintproj` | Yes | Yes | Editable multilayer Paint project |

Other images may open if supported by the system image decoder. Standard image exports flatten layers; use `.paintproj` to preserve them.

## Installation

### Download for macOS

[![Download for macOS](https://img.shields.io/badge/Download%20for%20macOS-DMG-0078D4?style=for-the-badge&logo=apple&logoColor=white)](../../releases/latest)

**macOS 13 Ventura or later · Apple Silicon & Intel · Universal DMG**

- [View the latest GitHub release](../../releases/latest)
- [Download Paint v1.0.0 (.dmg)](../../releases/download/v1.0.0/Paint-macOS-v1.0.0-universal.dmg)
- [View all releases](../../releases)

### Install on your Mac

1. Open the [latest release](../../releases/latest) and expand **Assets**.
2. Download the universal `.dmg` installer (`Paint-macOS-v1.0.0-universal.dmg` for v1.0.0).
3. Open the downloaded DMG from your Downloads folder.
4. Drag **Paint.app** into the **Applications** folder.
5. Eject the disk image and launch **Paint** from Applications or Spotlight.

No Xcode or source compilation is required when installing the prebuilt DMG. The download links become available after the corresponding GitHub release and DMG asset are published.

> **Note:** The default build is ad-hoc signed and is not Apple-notarized. Gatekeeper may block it. For public distribution, a Developer ID-signed and notarized build is recommended.

## System Requirements

| Requirement | Specification |
| --- | --- |
| Operating system | macOS 13 Ventura or later (build target) |
| Apple Silicon | arm64 |
| Intel | x86_64 |
| Architecture | Universal Binary build target |
| Internet connection | Not required for core editing |

## Keyboard Shortcuts

### File & Editing

| Shortcut | Action |
| --- | --- |
| `⌘ N` | New image |
| `⌘ O` | Open image or project |
| `⌘ S` | Save |
| `⇧ ⌘ S` | Save project |
| `⌘ P` | Print |
| `⌘ Z` | Undo |
| `⇧ ⌘ Z` | Redo |
| `⌘ X` | Cut |
| `⌘ C` | Copy |
| `⌘ V` | Paste |
| `⌘ A` | Select all |
| `⇧ ⌘ X` | Crop selection |

### Tools & View

| Shortcut | Action |
| --- | --- |
| `P` | Pencil |
| `B` | Brush |
| `F` | Fill |
| `E` | Eraser |
| `I` | Eyedropper |
| `T` | Text |
| `S` | Selection |
| `Z` | Magnifier |
| `⌘ 0` | Fit to window |
| `⌘ 1` | Actual size |
| `⌘ R` | Toggle rulers |
| `⌘ G` | Toggle gridlines |
| `Esc` | Dismiss menu or cancel canvas resizing |

Single-letter shortcuts apply when the editor has focus and you are not typing in a text field.

## Settings & Controls

Paint provides its editing controls directly in the ribbon and workspace rather than requiring a separate settings window.

| Control | Purpose |
| --- | --- |
| Left-hand slider | Adjust freehand drawing size |
| Shapes Size dropdown | Set independent shape outline thickness |
| Shape outline and fill | Customize shape appearance |
| Color editor | Select RGB / HEX colors |
| View menu | Configure rulers, gridlines and workspace visibility |
| Status bar | Adjust zoom and monitor image dimensions |

## Privacy

- No account or cloud AI service required.
- Core drawing and editing run locally on your Mac.
- Image and project files are saved to locations you choose.
- No external backend is required.
- Sharing uses macOS system integration when explicitly requested.

## Technology Stack

| Component | Technology |
| --- | --- |
| Desktop application | Swift |
| Native interface | AppKit |
| Editor runtime | WebKit / WKWebView |
| User interface | HTML, CSS and JavaScript |
| Rendering | HTML Canvas 2D |
| Project format | Local JSON-based `.paintproj` |
| Distribution | Universal macOS application and DMG |

## Build from Source

### Prerequisites

- A Mac with Xcode Command Line Tools.
- macOS SDK supporting the project's deployment target.

Install the command-line tools if needed:

```bash
xcode-select --install
```

### Build the Application

From the root of the repository, run:

```bash
bash scripts/build-dmg.sh
```

The script compiles both architectures, creates the universal app bundle, signs the application and packages it into a DMG with a SHA-256 checksum.

### Build Output

```text
build/Paint.app
dist/Paint-macOS-v1.0.0-universal.dmg
dist/Paint-macOS-v1.0.0-universal.dmg.sha256
```

Verify the checksum:

```bash
cd dist
shasum -a 256 -c Paint-macOS-v1.0.0-universal.dmg.sha256
```

## GitHub Actions

The included `.github/workflows/release.yml` workflow automatically builds the universal macOS application and DMG on a macOS runner.

- Use **Actions → Build macOS DMG → Run workflow** to build manually.
- Push a version tag matching `Info.plist`, such as `v1.0.0`, to publish a GitHub release and attach the DMG and checksum after a successful build.

## Signing & Notarization

The default build uses ad-hoc signing. For a Developer ID-signed and notarized release, configure a valid certificate and a `notarytool` keychain profile, then run:

```bash
SIGN_IDENTITY='Developer ID Application: YOUR NAME (TEAMID)' \
NOTARY_PROFILE='YOUR_NOTARY_PROFILE' bash scripts/build-dmg.sh
```

Signing credentials are not included. GitHub Actions requires separate credential configuration for notarized builds.

## Project Structure

```text
Paint-macOS/
├── Sources/
│   └── main.swift             # Native macOS application
├── Web/
│   ├── index.html             # Editor interface
│   ├── style.css              # Ribbon and workspace styling
│   ├── app.js                 # Drawing and editing engine
│   ├── icon.png
│   └── icon.svg
├── scripts/
│   └── build-dmg.sh           # Build and packaging script
├── tests/                    # Browser regression tests
├── docs/
│   └── images/
│       └── paint-macos.webp   # macOS application screenshot
├── .github/
│   └── workflows/
│       └── release.yml        # Automated release builds
├── Info.plist
├── README.md
└── RELEASE_NOTES.md
```

## Testing

Optional browser regression tests are included. Install Playwright and Chromium, then run:

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/smoke.py
python3 tests/native_title.py
python3 tests/canvas_resize.py
python3 tests/transform_drawing.py
python3 tests/shape_size.py
python3 tests/shape_switch.py
```

Previous development builds passed browser regression coverage. Final native macOS compilation, system integrations and DMG installation should be verified before public distribution.

## Release History

| Version | Description |
| --- | --- |
| v1.0.0 | Initial public release, consolidating the drawing tools, layers, image editing and stability improvements from development builds. |

See [RELEASE_NOTES.md](RELEASE_NOTES.md) for the complete release information.

## Known Limitations

- Paint for macOS is an independent recreation, not a direct port of Microsoft Paint. Some brush effects and interactions differ.
- Background removal is color-based, not AI segmentation.
- Canvas size is limited to 8,192 pixels per side and 16 megapixels total, with up to 40 layers.
- Text and shapes become raster content when committed.
- WebP support depends on the system WebKit engine.
- Default builds are not Apple-notarized.

## Contributions & Feedback

Bug reports, feature suggestions and feedback are welcome through the repository's **Issues** section. Please include your macOS version, processor architecture, application version, steps to reproduce the issue and screenshots where useful.

## License

No license file is included in the current source package. Refer to the repository owner's published license terms before redistributing or modifying the project.

---

**Paint for macOS — Simple. Creative. Familiar. Built for Mac.**

Paint for macOS is an independent application and is not affiliated with, endorsed by or sponsored by Microsoft or Apple.
