# Paint for macOS v1.0.0

**Initial public release | January 1, 2027**

Paint for macOS brings a familiar, Windows 11 Paint-inspired drawing experience to the Mac. This first public version consolidates the development updates into a standalone image editor with a dark ribbon, native macOS window controls, offline drawing tools and multilayer editing.

## Highlights

- Modern dark ribbon with click-triggered menus and a native macOS title bar.
- Pencil, nine brush presets, eraser, flood fill, eyedropper and magnifier, with adjustable freehand size and opacity.
- 23 shape presets, outline and fill controls, independent 1/3/5/8 px outline thickness, dual active colors and custom RGB/HEX palettes.
- Rectangular and free-form selection, cut/copy/paste, crop, rotation, flipping, resize and skew.
- All eight canvas resize handles support independent width and height changes without stretching the artwork.
- Formatted raster text, multiple layers, undo/redo and editable `.paintproj` documents.
- Offline color-based background removal; no Copilot, cloud AI service or account required.
- Zoom, fit to window, rulers, gridlines and thumbnail preview.
- PNG, JPEG and BMP support; WebP where supported by WebKit.
- Native file dialogs, clipboard, printing, sharing, wallpaper and full-screen integration.

## Refinements included in the final release

- Improved native window dragging and standard macOS window interaction.
- Reliable erasing on white canvas and transparent upper layers, plus corrected primary/secondary color sampling.
- Corrected pointer alignment after image rotations and flips.
- Separated pencil/brush/eraser size from shape outline thickness, including when switching directly between tools.
- Consistent shape previews and committed outlines.
- Simplified ribbon with the Copilot group removed.

## System requirements

- macOS 13 Ventura or later (build target).
- Apple Silicon or Intel Mac (universal build target).
- No internet connection required for core editing.

## Installation

After the release assets have been built and uploaded:

1. Download `Paint-macOS-v1.0.0-universal.dmg`.
2. Open the disk image.
3. Drag **Paint.app** into **Applications**.
4. Eject the disk image and launch Paint.

| Release asset | Description |
| --- | --- |
| `Paint-macOS-v1.0.0-universal.dmg` | Universal macOS installer disk image |
| `Paint-macOS-v1.0.0-universal.dmg.sha256` | SHA-256 verification checksum |

## Validation and limitations

This release consolidates the previously tested editor changes. Browser regression coverage included 32 canvas-resize cases, 42 transformation cases, eight shape-size/zoom cases and 64 shape-switching comparisons. The supplied macOS screenshot shows the running application; final-build native behavior and DMG installation have not been independently verified in this environment.

The default build is ad-hoc signed and not Apple-notarized. WebP support depends on WebKit, image exports flatten layers, and background removal works best on solid or near-solid colors. Save `.paintproj` files to retain layers.

---

Paint for macOS is an independent application and is not affiliated with Microsoft or Apple.
