# 📚 AI Research Assistant

An interactive research paper management application built using **Python and Streamlit**. It helps users upload, organize, search, view and manage research papers in PDF format.

## 🚀 Features

- **PDF Upload:** Upload research papers in PDF format.
- **Automatic Extraction:** Extract title, author, publication year, abstract and keywords.
- **Edit Metadata:** Modify extracted paper details before saving.
- **Search Papers:** Search using title, author, keywords or abstract.
- **Filter & Sort:** Filter by publication year and sort search results.
- **View Papers:** Browse saved research papers.
- **PDF Preview:** Open and read uploaded PDF files.
- **Download Papers:** Download original PDF documents.
- **Delete Papers:** Remove unwanted research papers.
- **Dashboard:** View research statistics and recently added papers.
- **Backup & Restore:** Download and restore research library records.
- **Settings:** Manage display preferences and storage information.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- PyPDF
- JSON
- VS Code

## 📂 Project Structure

```text
AI-RESEARCH-ASSISTANT/
│
├── app.py
├── papers.json
├── papers/
│
├── utils/
│   ├── file_handler.py
│   └── pdf_reader.py
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd AI-RESEARCH-ASSISTANT
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment (Windows)

```powershell
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install "streamlit[pdf]" pandas pypdf
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 💾 Data Storage

- Research paper details are stored in JSON format.
- Original PDF files are stored in the `papers/` directory.

## 👩‍💻 Developer

**Pranavashri CG**

B.Tech – Artificial Intelligence and Data Science

## ❤️ Acknowledgement

Built as an academic/personal project to simplify research paper organization and management.
