# Paint for macOS

An independent macOS drawing application inspired by the dark Windows 11 Paint interface. Built with Swift, AppKit, WebKit and an offline HTML Canvas editor. No Node.js, Electron, external backend or account is required by the macOS app.

**Version:** 1.0.7 · **Target:** macOS 13 Ventura or later · **Architecture:** Apple Silicon + Intel (universal build target).

![Editor preview](preview.png)

## Features

- Independent shape outline size (1, 3, 5, 8 px) via the Shapes ribbon Size menu. The left slider only adjusts freehand tool size and is disabled while a shape is selected. Switching tools preserves both settings. Every shape gesture captures the selected ribbon width once, and the preview and committed outline use that same width. Shape geometry is generated directly in canvas pixels, independently of stroke width.

- Rotation and flip affect existing artwork only; subsequent drawing uses normal canvas coordinates on every layer. Shapes remain aligned with the live preview.

- Native AppKit title bar with a broad draggable area, system traffic-light controls and standard macOS window resizing. The drawing canvas and ribbon remain interactive and do not move the window. The title tracks the document name and unsaved changes.

- Arrow-bearing ribbon controls and nested Save as / Zoom menus open only on click or keyboard activation. Click again, click outside, or press Escape to close.
- All eight canvas handles support independent width/height adjustment without image scaling; the opposite edge stays fixed during the preview.
- Dark ribbon with File, Edit and View menus; Selection, Image, Tools, Brushes, Shapes, Colors and Layers sections.
- Pencil, eraser, flood fill, color picker, magnifier, and nine brush presets. Adjustable brush size and opacity. Erase to white on the bottom layer; erase to transparency on upper layers to reveal underlying content. Erasing uses full opacity. The editing canvas is white even where the underlying pixels are transparent; PNG and supported WebP export retain actual transparent pixels (for example after background removal).
- Eyedropper: select the tool under Fill, then left-click the visible canvas to sample Color 1 or right-click to sample Color 2. It returns to the previous painting tool, or Pencil if no painting tool was active.
- 23 shape presets, outline and fill settings, two active colors, 20 standard colors and 10 custom slots. Hex and RGB color editor.
- Rectangle/free-form selection, select all, invert, transparent selection, cut/copy/paste, move selection, crop, rotate, flip, resize, skew and canvas resize handles.
- Raster text with font, size, bold, italic, underline, strike-through, alignment and optional background.
- Multiple layers, visibility, reordering, duplication, renaming and deletion; undo/redo. Projects use the independent `.paintproj` JSON format to retain layers.
- Open images, import onto layers, export PNG, JPEG and BMP; WebP where WebKit supports encoding. Native macOS file panels, clipboard, print, share, desktop wallpaper and full screen are implemented in the wrapper.
- Rulers, gridlines, zoom, thumbnail and toolbar/status bar visibility.
- Offline background removal using connected corner-color tolerance, not AI segmentation.

## Build the DMG on your Mac

1. Install Xcode Command Line Tools if needed: `xcode-select --install`.
2. Extract the source ZIP, open Terminal in the extracted `Paint-macOS` folder, and run:

```bash
bash scripts/build-dmg.sh
```

The script compiles both CPU architectures, combines them into one executable, packages `Paint.app`, signs it ad hoc by default, creates a compressed DMG with an Applications shortcut, verifies the disk image and writes a SHA-256 checksum.

Expected output after a successful build:

```text
build/Paint.app
dist/Paint-macOS-v1.0.7-universal.dmg
dist/Paint-macOS-v1.0.7-universal.dmg.sha256
```

Open the DMG and drag Paint to Applications. An ad-hoc-signed build is **not notarized**. Gatekeeper may block it; for a public release, sign and notarize the build using your own Apple Developer ID rather than weakening macOS security. The script supports `SIGN_IDENTITY` and `NOTARY_PROFILE` environment variables (a configured notarytool keychain profile). Example:

```bash
SIGN_IDENTITY='Developer ID Application: YOUR NAME (TEAMID)' \
NOTARY_PROFILE='YOUR_NOTARY_PROFILE' bash scripts/build-dmg.sh
```

The project does not include an Apple signing certificate or Apple account credentials.

## Build and publish on GitHub

Upload **all contents** of this directory to your GitHub repository, including `.github/workflows/release.yml`. The Actions workflow uses a macOS runner, builds the app and DMG, and uploads the DMG and checksum as a workflow artifact. Pushing a matching version tag additionally creates or updates a GitHub Release using `RELEASE_NOTES.md`.

```bash
git add .
git commit -m "Release Paint for macOS v1.0.7"
git tag v1.0.7
git push origin HEAD
git push origin v1.0.7
```

You can also manually run **Actions → Build macOS DMG → Run workflow** to build before publishing a tag. If you use another default branch, `git push origin HEAD` pushes the current branch. On an existing repository, review conflicts before merging. The included workflow does not configure signing credentials; builds are ad-hoc signed by default.

## Browser preview and testing

Open `Web/index.html` in a browser, or use a local static server: `python3 -m http.server 8000 --directory Web`. The preview uses the actual editor assets, but native open/save dialogs, system sharing, wallpaper and clipboard integration require the macOS wrapper.

Optional browser test:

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

Tested in headless Chromium: Copilot controls and menu removed, independent offline background removal and undo retained; pencil, undo/redo, base and upper-layer erasing, white background, left/right eyedropper sampling, hidden-layer sampling, click-only dropdowns and nested submenus, shapes, selection/crop, resize, layers, custom colors, fill, rotation and project export. The mock-native browser test also verifies that the duplicate title strip is hidden, the menu remains at the top of the content area, and filename/dirty-state updates are sent without duplicate messages. All eight canvas handles were tested for expansion and shrinking at 100% and 150% zoom, with unscaled multilayer pixels, undo/redo, Escape cancellation, and size limits. The v1.0.5 transformation regression test reproduced the original misplaced pencil stroke before the fix. After the fix, 42 combinations of seven rotation/flip scenarios, three zoom levels (67%, 100%, 150%), and base/upper layers passed with actual pointer drawing, shape preview/commit, erasing, color sampling and undo/redo. In v1.0.6 the shape-size test reproduced the shared-size bug on v1.0.5 and passed all eight size/zoom combinations after the fix. For v1.0.7, the shape-size suite and four existing regression suites passed again. The new shape-switch suite passed 64 comparisons of preview and committed pixels after moving the pencil or brush slider between 1 and 100: all 23 shapes at the default 5 px without opening the Size menu, plus line, rectangle and ellipse at 1, 3 and 8 px. The reported residual issue was not reproduced on Chromium; the updated code adds stronger isolation and avoids scaled path transforms. For optional WebKit testing, install Playwright WebKit and run `PAINT_TEST_ENGINE=webkit python3 tests/shape_switch.py`. JavaScript and shell syntax checks passed; Swift syntax was checked in the previous release. The source was created in a Linux environment: AppKit/WebKit compilation, actual macOS rendering, native clipboard/print/share, code signing, notarization, and the DMG install were **not** verified. Run the GitHub workflow and test on a Mac before publishing as a stable build.

## macOS window interaction checks

After building, verify on a Mac:

- Drag from the title, empty areas to its left/right, and near the upper corners (excluding the resize border and traffic-light buttons). The window should follow the pointer.
- Drag the actual side/bottom/top resize border and corners to resize instead of moving the window.
- Double-click the title bar and confirm the configured macOS title-bar behavior. Test minimize, zoom/full screen and close controls.
- Draw, erase, click menus and resize the canvas; none of these actions should drag the app window.
- Open or save a file and edit it; the native title should reflect the document name and unsaved `*` marker.
- Repeat with a maximized window, on multiple displays if available, and after exiting full screen.

The native title bar replaces the previous HTML title strip on macOS; its height and title alignment follow the operating system rather than the reference screenshot. The browser preview retains its original HTML title strip. Native window interaction must be tested on macOS.

## Differences from the reference

This is a from-scratch recreation, not Microsoft's Paint source code or an exact binary port. Icons, system fonts, menus, brush rendering, selection semantics, ruler behavior and native dialogs are approximations. Microsoft Copilot, Cocreator, cloud AI and other proprietary services are not provided. The Copilot ribbon group, menu and availability dialog were removed in v1.0.3. The separate offline Remove Background tool remains in the Image group. The layer project format is not compatible with Microsoft Paint projects. No claim of exact visual or functional parity is made.

Dragging a corner adjusts both dimensions independently; dragging an edge adjusts only that dimension. Resizing crops or extends the canvas rather than resampling the artwork. The workspace recenters the canvas when the drag finishes. The separate Resize and Skew dialog still has its optional Maintain aspect ratio checkbox.

Canvas limits: 8192 pixels per side, 16 megapixels total, up to 40 layers; memory usage increases with image dimensions, layers and history. Exporting an image flattens layers; save a `.paintproj` to keep layers editable.

## Project structure

```text
Sources/main.swift             AppKit/WKWebView host and native integrations
Web/index.html                 Editor UI
Web/style.css                  Dark ribbon and workspace styles
Web/app.js                     Drawing, selection, layers, files, transforms
Web/icon.svg / icon.png        Original app icon
Info.plist                     App metadata and version
scripts/build-dmg.sh           Universal macOS app and DMG build
.github/workflows/release.yml   GitHub Actions release pipeline
tests/smoke.py                 Optional browser smoke test
tests/native_title.py          Mock-native title bridge test
tests/canvas_resize.py         Eight-handle resize regression test
tests/transform_drawing.py     Post-transform pointer alignment regression test
tests/shape_size.py            Independent shape thickness regression test
tests/shape_switch.py          Shape tool-switch regression test
RELEASE_NOTES.md               GitHub release description
```

Independent project, not affiliated with Microsoft or Apple. Review the project name, branding, and any rights required before public distribution.
