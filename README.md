# Mandelbulb3D - Lazarus/FPC Port

**Version: 1.0.0-lazarus** ("First Light")

A port of [Mandelbulb3D](https://github.com/thargor6/mb3d) from Delphi to Lazarus/Free Pascal, enabling open-source compilation and future cross-platform development.

Mandelbulb3D is a fractal rendering application for creating 3D fractal art. It supports ray-marching, distance estimation, volumetric lighting, reflections, transparency, ambient occlusion, Monte Carlo rendering, and animation.

## What This Port Includes

- Full compilation under Lazarus/FPC (80,000+ lines of Pascal)
- All 28 application forms ported with correct UI and embedded icons
- Complete rendering pipeline: 3D calculation, lighting, reflections, post-processing
- Navigator, Animation, BulbTracer2, Monte Carlo, and all other modules
- Compatible with original .m3p and .m3i parameter files
- 80 example parameter files and 200+ color maps included

## Requirements

- **Lazarus 2.2+** with **Free Pascal Compiler 3.2.2**
- **Target**: i386-win32 (32-bit Windows)
- Windows 7 or later

## Building

1. Install [Lazarus IDE](https://www.lazarus-ide.org/index.php?page=downloads)
2. Open `Mandelbulb3D.lpi` in Lazarus
3. Build with `Run > Build` (or `Ctrl+F9`)

Or from the command line:

```
lazbuild Mandelbulb3D.lpi
```

## Project Structure

```
Mandelbulb3D.lpi      - Lazarus project file
Mandelbulb3D.lpr      - Program entry point
Mand.pas / Mand.lfm   - Main application form
*.pas / *.lfm          - Application units and forms

formula/               - Formula compiler and editor
maps/                  - Color mapping system
bulbtracer2/           - 3D mesh tracer
opengl/                - OpenGL mesh preview
render/                - Preview renderer
heightmapgen/          - Height map generation
mutagen/               - Genetic mutation explorer
prefs/                 - User preferences
script/                - Scripting engine
zbuf16bit/             - Z-buffer 16-bit export
facade/                - API facade
shaders/               - OpenGL shader files

M3Parameter/           - Example parameter files (.m3p)
M3Maps/                - Color and texture maps
EM_JIT_M3Formulas/     - Formula documentation
```

## Changes From Original Delphi Version

- All units compiled under Free Pascal with `{$MODE Delphi}` compatibility
- DFM form files converted to LFM format with embedded Glyph.Data preserved
- `Maps.pas` renamed to `MB3DMaps.pas` to avoid FPC unit name conflicts
- LCL (Lazarus Component Library) replaces VCL
- Minor API adaptations (e.g., `TBitmap.Changed(Sender)` vs `Changed`)

## Known Limitations

- 32-bit only (x86 inline assembly throughout the codebase)
- Windows only (Win32 API calls in several units)
- ~7,500 lines of inline x86 assembly in performance-critical code

## Roadmap

- [ ] Convert inline assembly to pure Pascal for portability
- [ ] 64-bit compilation support
- [ ] Cross-platform (Linux, macOS) via LCL
- [ ] GPU acceleration (OpenCL/compute shaders)
- [ ] JSON parameter file format
- [ ] Modern UI improvements

## Credits

- **Original Mandelbulb3D**: Jesse (thargor6) and contributors
- **Lazarus/FPC Port**: Converted with assistance from Claude Code
- **License**: See [License.txt](License.txt)

## Links

- Original Delphi source: https://github.com/thargor6/mb3d
- Mandelbulb3D website: https://mb3d.overwhale.com
- Lazarus IDE: https://www.lazarus-ide.org
