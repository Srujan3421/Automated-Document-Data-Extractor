# Document Extractor AI (Clean Build)

A robust, streamlined application for extracting structured data from documents (PDF, DOCX, TXT, Images) using state-of-the-art LLMs.

## Features

-   **Multi-Modal AI Parsing**:
    -   **Groq**: Powered by `llama-4-scout-17b-16e-instruct` for strictly accurate text and vision processing.
    -   **Gemini**: Powered by `gemini-1.5-flash` for high-speed multimodal extraction.
-   **Universal File Support**: Handles PDF, DOCX, TXT, and Images (JPG, JPEG, PNG).
-   **Intelligent Extraction**:
    -   Automatically identifies key fields (Name, Dates, IDs, etc.).
    -   **Custom Fields**: reliable extraction of user-specified data points.
    -   **Hallucination Control**: Built-in regex cleaning to remove common LLM artifacts (e.g., "Page 1 of 1").
-   **Review & Edit**: Interactive table to verify and modify extracted data before saving.
-   **File Storage System**:
    -   Saves records as JSON in a local `saved_records` directory.
    -   Built-in file manager to **Rename** and **Delete** records.
-   **Export Options**:
    -   Download formatted **Excel (.xlsx)** reports.
    -   Download raw **JSON** data.

## Installation

1.  **Clone the repository** (if applicable) or navigate to the project directory.

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configuration**:
    -   The app allows entering API keys directly in the UI.
    -   Alternatively, create a `.env` file in the root directory to pre-load keys:
        ```env
        GROQ_API_KEY=gsk_...
        GEMINI_API_KEY=AIza...
        ```

## Usage

1.  **Start the Application**:
    ```bash
    streamlit run app.py
    ```

2.  **Configure Provider**:
    -   Select "Groq (Llama 4 Scout)" or "Gemini (Google)" from the sidebar.
    -   Enter your API key if not set in `.env`.

3.  **Extract Data**:
    -   Go to the **Extract** tab.
    -   Upload a document.
    -   (Optional) Enter "Custom Fields" (comma-separated) to guide the extraction.
    -   Click **Extract Data**.

4.  **Review & Save**:
    -   Review the extracted data in the interactive table.
    -   Edit values or remove rows if needed.
    -   Click **Save as File** to store the record.

5.  **Manage Records**:
    -   Switch to the **Saved Records** tab.
    -   View, Rename, Delete, or Export your saved extractions.

## Requirements

-   Python 3.8+
-   Streamlit
-   Groq API Key (for Llama models)
-   Google Gemini API Key (for Gemini models)
