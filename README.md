# Ammar WP Translator

A powerful, free, and open-source desktop application for scanning WordPress themes and plugins to generate translation files (`.pot`, `.po`, `.mo`).

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.x-blue.svg)

## Features

- **📂 Smart Scanning**: Recursively scans your WordPress theme or plugin folder for translatable strings.
- **🔍 Comprehensive Support**: Detects all standard WordPress translation functions:
  - `__`, `_e`, `_x`, `_ex`
  - `_n`, `_nx`, `_n_noop`, `_nx_noop`
  - `esc_html__`, `esc_attr__`, etc.
- **⚡ Auto-Translation**: Automatically translates strings using Google Translate (via `deep-translator`).
  - **Concurrent Processing**: Uses multi-threading to translate strings rapidly.
  - **Offline Mode**: Gracefully handles connection errors.
- **💾 File Generation**:
  - Exports standard `.pot` template files.
  - Generates language-specific `.po` and compiled `.mo` files directly (no extra tools needed).
- **🚀 Standalone**: Available as a portable `.exe` for Windows.

## Installation

### Running from Source

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/ammar-wp-translator.git
    cd ammar-wp-translator
    ```

2.  **Install dependencies**:
    ```bash
    pip install deep-translator
    # Optional: pip install pyinstaller (for building exe)
    ```

3.  **Run the application**:
    ```bash
    python main.py
    ```

### Building the Executable

To create a standalone `.exe` file:

```bash
python build_exe.py
```
The executable will be generated in the `dist/` folder.

## Usage

1.  **Select Folder**: Click "Select Folder" and choose your WordPress theme or plugin directory.
2.  **Scan**: The app will automatically scan for strings.
3.  **Export POT**: Click "Export POT" to save a template file.
4.  **Generate Language Files**:
    - Select your target language (e.g., Arabic, Hindi, French).
    - Check "Auto-Translate" if you want automatic translations.
    - Click "Generate PO/MO".

## License

This project is open source and available under the [MIT License](LICENSE).
