from utils.file_handler import load_papers, save_papers
import streamlit as st
import tempfile
import pandas as pd
from pathlib import Path
import uuid
import json
from utils.auth import login, logout
from utils.supabase_client import get_supabase_client
from utils.pdf_reader import (
    extract_text,
    extract_title,
    extract_author,
    extract_year,
    extract_abstract,
    extract_keywords
)
# LOGIN PAGE


# LOGIN PAGE

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if "user" not in st.session_state:
    st.session_state["user"] = None

if "role" not in st.session_state:
    st.session_state["role"] = None


if not st.session_state["logged_in"]:

    st.title("AI Research Assistant")
    st.subheader("Login")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        try:
            response = login(email, password)

            supabase = get_supabase_client()

            profile = supabase.table("profiles") \
                .select("role") \
                .eq("id", response.user.id) \
                .single() \
                .execute()

            st.session_state["logged_in"] = True
            st.session_state["user"] = response.user
            st.session_state["role"] = profile.data["role"]

            st.success("Login successful!")
            st.rerun()

        except Exception as e:
            st.error(f"Login failed: {e}")

    st.stop()


# USER INFORMATION (only after login)

st.sidebar.write(
    "Logged in as:",
    st.session_state["user"].email
)

st.sidebar.write(
    "Role:",
    st.session_state["role"]
)
if st.sidebar.button("Logout"):

    logout()

    st.success("Logged out successfully!")

    st.rerun()

        
if "show_abstract" not in st.session_state:
    st.session_state["show_abstract"] = True

if "show_keywords" not in st.session_state:
    st.session_state["show_keywords"] = True
def reset_preferences():

    st.session_state["show_abstract"] = True
    st.session_state["show_keywords"] = True
def reset_search():

    st.session_state["search_query"] = ""
    st.session_state["selected_year"] = "All Years"
    st.session_state["sort_option"] = "Newest First"

# =====================================
# 1. APP TITLE
# =====================================

st.title("📚 AI Research Assistant")
st.caption("Your personal space to organize, search and manage research papers.")

st.markdown(
    "Welcome to your **AI Research Assistant!** "
    "Organize, explore and manage your research papers in one place. 🚀"
)

st.success("Your Streamlit app is running!")


# =====================================
# 2. SIDEBAR NAVIGATION
# =====================================

st.sidebar.title("📚 Research Assistant")
st.sidebar.caption("Manage your research library")
st.sidebar.divider()

menu = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Add Paper", "Search Papers", "View Papers","Delete paper","Settings","About"]
)


# =====================================
# 3. DASHBOARD
# =====================================

if menu == "Dashboard":

    st.header("📊 Dashboard")
    st.caption("Get an overview of your research library.")

    papers = load_papers()

    
    st.metric(
    label="📚 Total Research Papers",
    value=len(papers),
    help="Total number of research papers saved in your library."
)
    st.subheader("📅 Papers by Year")
    st.caption("See how your research papers are distributed across publication years.")

    year_count = {}

    for paper in papers:

        year = str(paper.get("year") or "Unknown")

        year_count[year] = year_count.get(year, 0) + 1

    year_df = pd.DataFrame(
    list(year_count.items()),
    columns=["Year", "Papers"]
)

    st.bar_chart(year_df, x="Year", y="Papers")
    st.subheader("🕒 Recently Added Papers")
    st.caption("Your latest additions to the research library.")
    recent_papers = papers[-5:][::-1]

    for paper in recent_papers:

        st.write("📄", paper.get("title", "Untitled"))
        st.caption(
            f"Author: {paper.get('author', 'Unknown')} | "
            f"Year: {paper.get('year', 'Unknown')}"
        )


# =====================================
# 4. ADD RESEARCH PAPER
# =====================================

elif menu == "Add Paper":

    st.header("➕ Add Research Paper")
    st.caption("Upload a PDF and extract its research details automatically.")

    uploaded_file = st.file_uploader(
        "📄 Choose a Research Paper (PDF)",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if uploaded_file.size == 0:

            st.error("The uploaded PDF is empty!")

        else:

            st.success("PDF uploaded successfully!")

        st.write("File name:", uploaded_file.name)
        file_size_mb = uploaded_file.size / (1024 * 1024)

        st.write(f"File size: {file_size_mb:.2f} MB")
        if file_size_mb > 20:
            st.warning("Large PDF file! Processing may take some time.")

        # Save uploaded PDF temporarily
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:

            temp_file.write(uploaded_file.getvalue())

            temp_pdf_path = temp_file.name

        # Extract PDF text
        pdf_text = extract_text(temp_pdf_path)
        if not pdf_text or not pdf_text.strip():
            st.error("Unable to extract text from this PDF. It may be scanned or empty.")
            st.stop()

        # Extract research paper details
        title = extract_title(pdf_text)
        author = extract_author(pdf_text)
        year = extract_year(pdf_text)
        title = st.text_input(
    "Paper Title",
    value=title
)
        author = st.text_input(
    "Author",
    value=author
)
        year = st.text_input(
    "Publication Year",
    value=year
)
        abstract = extract_abstract(pdf_text)
        abstract = st.text_area(
    "Abstract",
    value=abstract,
    height=150
)
        keywords = extract_keywords(pdf_text)

        keywords = st.text_input(
    "Keywords",
    value=keywords
)

        
        if st.button("💾 Save Research Paper", type="primary"):

            papers = load_papers()

            duplicate = False

            for existing_paper in papers:

                if (
                    existing_paper.get("title", "").strip().lower() == title.strip().lower()
                    and
                    existing_paper.get("author", "").strip().lower() == author.strip().lower()
                ):
                    duplicate = True
                    break

            if duplicate:

                st.warning("This research paper already exists!")

            else:
                    pdf_folder = Path("papers")

                    pdf_folder.mkdir(exist_ok=True)

                    pdf_filename = f"{uuid.uuid4().hex}_{Path(uploaded_file.name).name}"

                    pdf_path = pdf_folder / pdf_filename

                    pdf_path.write_bytes(uploaded_file.getvalue())

                    paper = {
                    "title": title,
                    "author": author,
                    "year": year,
                    "abstract": abstract,
                    "keywords": keywords,
                    "pdf_file": pdf_filename
                }

                    papers.append(paper)

                    save_papers(papers)

                    st.success("Research paper saved successfully!")
                    st.subheader("Saved Paper Summary")

                    st.write("Title:", title)
                    st.write("Author:", author)
                    st.write("Publication Year:", year)
                    st.write("Keywords:", keywords)

        # Expandable full PDF text
        with st.expander("View Full PDF Text"):

            st.text_area(
                "PDF Content",
                pdf_text,
                height=300
            )


# =====================================
# 5. SEARCH PAPERS
# =====================================
elif menu == "Search Papers":

    st.header("🔍 Search Research Papers")
    st.caption("Find research papers quickly using titles, authors, keywords or abstracts.")

    search_query = st.text_input(
    "Search by title, author, keywords or abstract",
    key="search_query"
)

    papers = load_papers()
    years = sorted(
        set(str(paper.get("year")) for paper in papers if paper.get("year")),
        reverse=True
)

    selected_year = st.selectbox(
    "Filter by Publication Year",
    ["All Years"] + years,
    key="selected_year"
)
    sort_option = st.selectbox(
    "Sort Results",
    ["Newest First", "Oldest First", "Title A-Z"],
    key="sort_option"
)
    st.button(
    "🔄 Clear Search Filters",
    on_click=reset_search,
    key="clear_search_button"
)

    if search_query:

        found = False
        results = []

        for paper in papers:

            title = paper.get("title", "")
            author = paper.get("author", "")
            keywords = paper.get("keywords", "")
            abstract = paper.get("abstract", "")

            if (
    (
        search_query.lower() in title.lower()
        or search_query.lower() in author.lower()
        or search_query.lower() in keywords.lower()
        or search_query.lower() in abstract.lower()
    )
    and
    (
        selected_year == "All Years"
        or str(paper.get("year")) == selected_year
    )
):

                results.append(paper)
                found = True
                if sort_option == "Newest First":
                    results.sort(
        key=lambda paper: int(paper.get("year") or 0),
        reverse=True
    )

                elif sort_option == "Oldest First":
                    results.sort(
        key=lambda paper: int(paper.get("year") or 0)
    )

                elif sort_option == "Title A-Z":
                    results.sort(
        key=lambda paper: paper.get("title", "").lower()

    )
        for paper in results:

            st.subheader(paper.get("title", "Untitled"))
            with st.container(border=True):

                st.write("Author:", paper.get("author", "Not available"))
                st.write("Year:", paper.get("year", "Not available"))
                st.write("Keywords:", paper.get("keywords", "Not available"))
                st.write("Abstract:", paper.get("abstract", "Not available"))

                st.divider()
        if not found:
            st.warning("No research papers found.")

    else:
        st.info("Enter a title or author name to search.")


# =====================================
# 6. VIEW ALL PAPERS
# =====================================

elif menu == "View Papers":

    st.header("📚 All Research Papers")
    st.caption("Browse, read and download your saved research papers.")

    papers = load_papers()

    st.metric("Total Research Papers", len(papers))

    if papers:

        for paper in papers:

            with st.container(border=True):

                st.subheader(paper.get("title", "Untitled"))

                st.write("Author:", paper.get("author", "Not available"))
                st.write("Year:", paper.get("year", "Not available"))

                if st.session_state.get("show_keywords", True):
                    st.write("Keywords:", paper.get("keywords", "Not available"))

                if st.session_state.get("show_abstract", True):
                    st.write("Abstract:", paper.get("abstract", "Not available"))

                pdf_filename = paper.get("pdf_file")

                if pdf_filename:

                    pdf_path = Path("papers") / Path(pdf_filename).name

                    if pdf_path.exists():

                        with open(pdf_path, "rb") as pdf_file:
                            pdf_bytes = pdf_file.read()

                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_bytes,
                            file_name=pdf_filename,
                            mime="application/pdf",
                            key=f"download_{pdf_filename}"
                        )

                        if st.button(" 📖 Open PDF", key=f"open_{pdf_filename}"):
                            st.session_state[f"show_{pdf_filename}"] = True

                        if st.session_state.get(f"show_{pdf_filename}", False):
                            st.pdf(pdf_bytes)

                    else:
                        st.warning("PDF file not found.")

                else:
                    st.info("No PDF attached to this paper.")

    else:
        st.info("No research papers available. Add your first paper!")



elif menu == "Delete paper":

    st.header("🗑️ Delete Research Paper")
    st.caption("Remove unwanted research papers from your library.")
    papers = load_papers()

    st.write("Total Research Papers:", len(papers))

    if papers:

        # Select a research paper
        selected_index = st.selectbox(
            "Select a paper to delete",
            range(len(papers)),
            format_func=lambda i: (
                f"{papers[i].get('title', 'Untitled')} - "
                f"{papers[i].get('author', 'Unknown')} "
                f"({papers[i].get('year', 'Unknown')})"
            )
        )

        st.divider()

        # Confirmation checkbox
        confirm_delete = st.checkbox(
            "I confirm that I want to delete this paper"
        )

        # Delete button
        if st.button("🗑️ Delete Paper", type="primary"):

            if confirm_delete:

                deleted_paper = papers.pop(selected_index)

# Delete the associated PDF file
                pdf_filename = deleted_paper.get("pdf_file")

                if pdf_filename:

                    pdf_path = Path("papers") / Path(pdf_filename).name

                    if pdf_path.exists():
                        pdf_path.unlink()

# Save updated paper records
                save_papers(papers)

                st.success(
                    f"'{deleted_paper.get('title', 'Untitled')}' "
                    "deleted successfully!"
                )

                st.rerun()

            else:
                st.warning(
                    "Please confirm before deleting."
                )

    else:

        st.info("No research papers available.")

elif menu == "Settings":

    st.header("⚙️ Settings")
    st.caption("Manage your application, library, storage and display preferences.")

    # APPLICATION INFORMATION
    st.subheader("📱 Application Information")
    st.caption("Basic details about your application.")

    st.write("Application: AI Research Assistant")
    st.write("Version: 1.0.0")

    st.divider()

    # PAPER LIBRARY
    st.subheader("📚 Paper Library")
    st.caption("Manage your collection of research papers.")

    papers = load_papers()

    st.metric("Total Saved Papers", len(papers))

    st.divider()

    # STORAGE INFORMATION
    st.subheader("💾 Storage Information")
    st.caption("Monitor your saved PDF files and storage usage.")

    pdf_folder = Path("papers")

    if pdf_folder.exists():

        pdf_files = list(pdf_folder.glob("*.pdf"))

        total_files = len(pdf_files)

        total_size = sum(
            file.stat().st_size for file in pdf_files
        )

        total_size_mb = total_size / (1024 * 1024)

        col1, col2 = st.columns(2)

        col1.metric("Stored PDF Files", total_files)

        col2.metric(
            "Storage Used",
            f"{total_size_mb:.2f} MB"
        )

    else:
        st.info("No PDF storage folder found.")

    st.divider()

    # DATA MANAGEMENT
    st.subheader("💾 Data Management")
    st.caption("Backup and restore your research paper records.")

    st.write("Download a backup of your research paper records.")

    papers_json = json.dumps(papers, indent=4)

    st.download_button(
        label=" 📦 Download Library Backup",
        data=papers_json,
        file_name="research_library_backup.json",
        mime="application/json"
    )

    st.write("Restore your research library from a backup.")

    backup_file = st.file_uploader(
        "Upload Library Backup",
        type=["json"]
    )

    if backup_file:

        if st.button("♻️ Restore Backup", type="primary"):

            try:
                backup_data = json.load(backup_file)

                if isinstance(backup_data, list) and all(
                    isinstance(paper, dict)
                    for paper in backup_data
                ):

                    save_papers(backup_data)

                    st.success("Library restored successfully!")

                    st.rerun()

                else:
                    st.error("Invalid backup file format.")

            except json.JSONDecodeError:
                st.error("The uploaded file is not valid JSON.")

    st.divider()

    # APPEARANCE
    st.subheader("🎨 Appearance")
    st.caption("Choose your preferred display theme.")

    theme = st.selectbox(
        "Choose your preferred theme",
        ["Light", "Dark"]
    )

    st.write("Selected Theme:", theme)

    st.divider()

    # DISPLAY PREFERENCES
    st.subheader("👁️ Display Preferences")
    st.caption("Choose which research paper details appear in your library.")

    show_abstract = st.checkbox(
        "👁️ Show paper abstracts",
        
        key="show_abstract"
    )

    show_keywords = st.checkbox(
        "👁️ Show paper keywords",
        
        key="show_keywords"
    )
    

    st.write("Abstract visibility:", show_abstract)
    st.write("Keyword visibility:", show_keywords)
    st.button(
    "🔄 Reset Preferences",
    on_click=reset_preferences,
    key="reset_preferences_button"
)
    


elif menu == "About":

    st.header("ℹ️ About AI Research Assistant")
    st.caption("Learn more about this project, its features and technologies.")

    st.write(
        "AI Research Assistant is a research paper "
        "management application designed to help users "
        "organize, search and manage research papers easily."
    )

    st.divider()

    # OUR PURPOSE
    st.subheader("🎯 Our Purpose")
    st.caption("Why we built this application.")

    st.write(
        "To simplify research paper management and "
        "make academic research more organized and accessible."
    )

    st.divider()

    # KEY FEATURES
    st.subheader("✨ Key Features")
    st.caption("Explore what your AI Research Assistant can do.")

    features = [
        "Upload and extract research papers from PDF",
        "Automatically extract title, author and year",
        "Search papers by title, author, keywords and abstract",
        "Filter papers by publication year",
        "Sort research papers",
        "View and download original PDF files",
        "Delete unwanted research papers",
        "Dashboard with research statistics",
        "Backup and restore research library"
    ]

    for feature in features:
        st.write("✅", feature)

    st.divider()

    # TECHNOLOGIES USED
    st.subheader("💻 Technologies Used")
    st.caption("Tools and technologies used to build this application.")

    technologies = {
        "Programming Language": "Python",
        "Frontend": "Streamlit",
        "PDF Processing": "PyPDF",
        "Data Handling": "Pandas",
        "Data Storage": "JSON",
        "Development Environment": "VS Code"
    }

    for technology, tool in technologies.items():
        st.write(f"**{technology}:** {tool}")

    st.divider()

    # DEVELOPER INFORMATION
    st.subheader("👩‍💻 Developer Information")
    st.caption("Details about the creator of this application.")

    st.write("**Developed by:** Pranavashri CG")

    st.write(
        "**Domain:** Artificial Intelligence and Data Science"
    )

    st.write("**Project Type:** Academic / Personal Project")

    st.write("**Application Version:** 1.0.0")

    st.caption("Built with Python and Streamlit ❤️")

try:
    supabase = get_supabase_client()
    st.success("Supabase connected successfully!")
except Exception as e:
    st.error(f"Supabase connection failed: {e}")
