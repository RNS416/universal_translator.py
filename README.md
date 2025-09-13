# Smart Class Summarizer + Tree Map

**Version:** 1.0  
**Platform:** Windows (Standalone EXE)

---

## Overview

Smart Class Summarizer + Tree Map is a powerful tool for:

- Translating text from any language to English.
- Generating **high-level abstractive summaries**.
- Creating visual **Tree Maps** of discussion topics using standard or token-based mapping.
- Saving and managing all outputs in a single text file for reference or further analysis.

Designed with a modern GUI, light/dark mode, and support for large content split across multiple translations.

---

## Features

### 1. Translation

- Paste text into the **Original Text** box.
- Click **Translate → English** to translate content using Google Translate.
- Large text is automatically split into 5000-character chunks to handle Google Translate limits.
- After translation, you will be prompted:
  - **Save in same file** – Appends translation below previous translations in the same file.
  - **Save in new file** – Creates a new file for the translation.

> All translations are stored under **one Translation heading**, ensuring later summaries include all content.

---

### 2. Summarization

- Click **Summarize → High-Level Bullets** to generate an **abstractive summary**.
- If a translation exists in a file, you can choose:
  - **Use the file’s translations** – Summarizes all translations stored in the file.
  - **Use current box content** – Summarizes only what is in the translation box.
  - **Paste your own content** – Summarizes directly pasted text.
- The summary is automatically saved in the same file under **Summary** heading.

> Multiple summaries are stored under **one Summary heading**, making Tree Map generation consistent.

---

### 3. Tree Map

- Generate a Tree Map from the summary:
  - **Standard Tree Map** – Groups related points using clustering logic.
  - **Token-Based Tree Map** – Uses key tokens to form topics and subtopics.
- Click **Generate Tree Map** to view the ASCII-style map.
- Tree Map is automatically appended to the same file under **Tree Map** heading with a splitter (`====`) for clarity.
- Copy the Tree Map to the clipboard with one click.

---

### 4. File Management

- Save translations, summaries, and tree maps to the **same file** or **new files**.
- Appending translations or summaries **does not overwrite existing content**.

---

### 5. User Interface

- Modern, sleek GUI with **Light/Dark mode toggle**.
- Buttons are visible in the main area for easy access.
- **Reset Button** clears all text boxes and progress, starting a fresh session.
- Input boxes auto-clear when new content is pasted for translation or summarization.

---

### 6. Usage Tips

1. For large multilingual lectures, paste the full content in **Original Text** and translate in chunks.
2. Choose whether to save in the same file or new file to preserve previous translations.
3. Summarize using the file content to include all previous translations.
4. Use Tree Map to visually inspect topic relationships.

---

### 7. Requirements

- Windows OS
- Internet connection (for translation)
- No Python installation needed — EXE is standalone.

---

### 8. Copy/Paste

- **Copy:** Use Ctrl+C to copy text from Translation, Summary, or Tree Map boxes.
- **Paste:** Use Ctrl+V to paste text into Original Text or Summary boxes.
- Boxes **auto-clear** when new content is pasted, allowing seamless workflow.

---

### 9. File Saving Conventions

- **Translation:** Stored under heading `--- Translation ---`
- **Summary:** Stored under heading `--- Summary ---`
- **Tree Map:** Stored under heading `--- Tree Map ---`
- **Splitters (`====`)** are used to separate sections in the file.

---

### 10. Support

For help or feature requests, contact **[idtechsolutionsllc@gmail.com]**.
