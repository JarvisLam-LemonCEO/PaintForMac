# Paint for macOS v1.0.7

**Shape and Freehand Size Isolation Update**

## Changes
- The Shapes ribbon Size menu is the only control that can change the shape outline width (1, 3, 5 or 8 px).
- The left pencil/brush/eraser slider is disabled and hidden during shape drawing. Its previous value is restored when returning to a freehand tool.
- Every shape gesture captures its own outline width at pointer-down and uses the same value for preview and final rendering.
- Shape paths are generated in canvas coordinates without scaling the drawing context or stroke width.
- The Size button tooltip displays the current shape outline width.

## Validation
- 64 shape/tool/width comparisons passed in Chromium, comparing preview and committed pixels at slider values 1 and 100, including all 23 shapes at the default 5 px without reopening the Size menu.
- Eight existing shape thickness/zoom cases, 42 transformation cases, canvas-resize, editor and mock-native title regression suites passed.
- The residual macOS behavior reported after v1.0.6 was not reproduced in Chromium. Native WebKit behavior and macOS compilation remain unverified.

## Installation
- Target: macOS 13 Ventura or later; Apple Silicon and Intel universal build.
- Build with `bash scripts/build-dmg.sh` on macOS or use the included GitHub Actions workflow.
- Open the generated `Paint-macOS-v1.0.7-universal.dmg` and drag Paint.app into Applications. The default build is not notarized.
