
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

import re


# ==========================================
# 1. CLEAN EXTRACTED PDF TEXT
# ==========================================

def clean_text(text):

    if not text:
        return ""

    # Remove unnecessary spaces before punctuation
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)

    # Clean individual lines
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = re.sub(r'[ \t]+', ' ', line)
        cleaned_lines.append(line.strip())

    text = "\n".join(cleaned_lines)

    # Remove excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Common PDF extraction corrections
    corrections = {
        "b ecause": "because",
        "purpos e": "purpose",
        "comp uters": "computers",
        "pot entially": "potentially",
        "part icular": "particular",
        "tha t": "that",
        "developm ent": "development",
        "followe d": "followed",
        "a nd": "and",
        "th e": "the",
        "Eng lish": "English",
        "a f ew": "a few",
        "l istening": "listening",
        "t en seconds": "ten seconds",
        "semi -structured": "semi-structured",
        "technology -mediated": "technology-mediated",
        "out -of-class": "out-of-class",
        "lan guage": "language",
        "aut onomy": "autonomy",
        "migh t": "might",
        "above -mentioned": "above-mentioned",
        "witheasy": "with easy",
        "au tonomy": "autonomy",
        "sub syst em": "subsystem",
        "percep tions": "perceptions",
        "thr ough": "through",
        "e -learning": "e-learning",
        "m -learning": "m-learning",
        "resour ces": "resources",
        "inter view": "interview",
        "mobile -assisted": "mobile-assisted",
        "user -generated": "user-generated"
    }

    for wrong, correct in corrections.items():
        text = re.sub(
            re.escape(wrong),
            correct,
            text,
            flags=re.IGNORECASE
        )

    return text.strip()


# ==========================================
# 2. EXTRACT TEXT FROM ALL PDF PAGES
# ==========================================

def extract_text(pdf_path):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Invalid file format. Please provide a PDF.")

    reader = PdfReader(str(pdf_path))

    if reader.is_encrypted:
        raise ValueError("PDF is password protected.")

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        try:
            page_text = page.extract_text()

            if page_text:
                extracted_pages.append(page_text)

        except Exception as e:
            print(f"Warning: Could not extract page {page_number}: {e}")

    text = "\n\n".join(extracted_pages)

    return clean_text(text)


# ==========================================
# 3. EXTRACT PDF METADATA
# ==========================================

def extract_metadata(pdf_path):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    reader = PdfReader(str(pdf_path))
    metadata = reader.metadata

    default_metadata = {
        "Title": "Not available",
        "Author": "Not available",
        "Subject": "Not available",
        "Creator": "Not available",
        "Producer": "Not available",
        "CreationDate": "Not available",
        "ModDate": "Not available"
    }

    if metadata is None:
        return default_metadata

    return {
        "Title": metadata.title or "Not available",
        "Author": metadata.author or "Not available",
        "Subject": metadata.subject or "Not available",
        "Creator": metadata.creator or "Not available",
        "Producer": metadata.producer or "Not available",
        "CreationDate": metadata.creation_date or "Not available",
        "ModDate": metadata.modification_date or "Not available"
    }


# ==========================================
# 4. EXTRACT TITLE
# ==========================================

def extract_title(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    # Method 1: Find labelled title
    for line in lines:

        if line.lower().startswith("research paper title:"):
            return line.split(":", 1)[1].strip()

        if line.lower().startswith("title:"):
            return line.split(":", 1)[1].strip()

    # Method 2: Existing research paper format
    for i in range(len(lines)):

        if "research paper" in lines[i].lower():

            if i + 2 < len(lines):
                return lines[i + 1] + " " + lines[i + 2]

    # Method 3: First meaningful line
    if lines and len(lines[0]) > 10:
        return lines[0]

    return "Title not found"


# ==========================================
# 5. EXTRACT AUTHOR
# ==========================================


def extract_author(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    # Method 1: Find labelled author
    for line in lines:

        if line.lower().startswith("author:"):

            author = line.split(":", 1)[1].strip()

            if author and "@" not in author:
                return author

    # Method 2: Find author before Abstract
    for i in range(len(lines)):

        if lines[i].lower() == "abstract" and i > 0:

            author = lines[i - 1].strip()

            # Ignore email addresses
            if "@" in author:
                continue

            # Ignore empty or very short lines
            if len(author) < 3:
                continue

            return author

    # Method 3: Existing research paper format
    for i in range(len(lines)):

        if "research paper" in lines[i].lower():

            if i + 3 < len(lines):

                author = lines[i + 3].strip()

                if author and "@" not in author:
                    return author

    return "Author not found"



# ==========================================
# 6. EXTRACT PUBLICATION YEAR
# ==========================================

def extract_year(text):

    current_year = datetime.now().year

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    year_labels = [
        "year:",
        "publication year:",
        "published:",
        "year of publication:"
    ]

    # Method 1: Check labelled year
    for line in lines:

        lower_line = line.lower()

        for label in year_labels:

            if lower_line.startswith(label):

                year_text = line.split(":", 1)[1].strip()

                match = re.search(r'\b(?:19|20)\d{2}\b', year_text)

                if match:
                    year = int(match.group())

                    if 1900 <= year <= current_year:
                        return str(year)

    # Method 2: Search the complete document
    years = re.findall(r'\b(?:19|20)\d{2}\b', text)

    for year in years:

        year = int(year)

        if 1900 <= year <= current_year:
            return str(year)

    return "Year not found"


# ==========================================
# 7. EXTRACT YEAR FROM METADATA
# ==========================================

def extract_year_from_metadata(metadata):

    for key in ["CreationDate", "ModDate"]:

        date_value = metadata.get(key, "Not available")

        if isinstance(date_value, datetime):
            return str(date_value.year)

        if isinstance(date_value, str):
            match = re.search(r'(19|20)\d{2}', date_value)

            if match:
                return match.group()

    return "Year not found"

# ==========================================
# 8. GET TITLE WITH METADATA FALLBACK
# ==========================================

def get_title(text, metadata):

    title = extract_title(text)

    if title == "Title not found":
        metadata_title = metadata.get("Title", "Not available")

        if metadata_title != "Not available":
            return metadata_title

    return title


# ==========================================
# 9. GET AUTHOR WITH METADATA FALLBACK
# ==========================================

def get_author(text, metadata):

    author = extract_author(text)

    if author == "Author not found":
        metadata_author = metadata.get("Author", "Not available")

        if metadata_author != "Not available":
            return metadata_author

    return author


# ==========================================
# 10. GET YEAR WITH METADATA FALLBACK
# ==========================================

def get_publication_year(text, metadata):

    year = extract_year(text)

    if year == "Year not found":
        year = extract_year_from_metadata(metadata)

    return year


# ==========================================
# 11. EXTRACT ABSTRACT
# ==========================================

def extract_abstract(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    for i in range(len(lines)):

        if lines[i].lower() == "abstract":

            abstract_lines = []

            for j in range(i + 1, len(lines)):

                if lines[j].lower().startswith("keywords"):
                    break

                if re.match(
                    r'^\d+\.?\s+introduction\b',
                    lines[j],
                    re.IGNORECASE
                ):
                    break

                abstract_lines.append(lines[j])

            return " ".join(abstract_lines).strip()

    return "Abstract not found"

test_text = """
Abstract
This paper explains machine learning.
It discusses different algorithms.

Keywords: Machine Learning, Python

1. INTRODUCTION
Machine learning is an important field.
"""

print(extract_abstract(test_text))

# ==========================================
# 12. EXTRACT KEYWORDS
# ==========================================

def extract_keywords(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    for i, line in enumerate(lines):

        match = re.search(
            r'keywords\s*:?\s*(.*)',
            line,
            re.IGNORECASE
        )

        if match:

            keyword_lines = []

            first_part = match.group(1).strip()

            if first_part:
                keyword_lines.append(first_part)

            for j in range(i + 1, len(lines)):

                if re.match(r'^\d+(\.\d+)*\.?\s+', lines[j]):
                    break

                keyword_lines.append(lines[j])

               

            result = " ".join(keyword_lines).strip()

            if result:
                return result

            return "Keywords not found"

   


# ==========================================
# 13. EXTRACT ANY PAPER SECTION
# ==========================================

def extract_section(text, section_name):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    # Main section headings
    section_headings = [
        "Introduction",
        "Method",
        "Methods",
        "Methodology",
        "Findings",
        "Results",
        "Discussion",
        "Discussion and conclusions",
        "Discussion & conclusions",
        "Conclusion",
        "Conclusions",
        "References",
        "Acknowledgements",
        "Acknowledgments"
    ]

    # Support alternative section names
    aliases = {
        "Method": ["Methods", "Methodology"],
        "Methods": ["Method", "Methodology"],
        "Methodology": ["Method", "Methods"],
        "Results": ["Findings"],
        "Findings": ["Results"],
        "Discussion": [
            "Discussion and conclusions",
            "Discussion & conclusions"
        ],
        "Conclusion": ["Conclusions"],
        "Conclusions": ["Conclusion"]
    }

    search_names = [section_name]
    search_names.extend(aliases.get(section_name, []))

    # Find the requested heading
    start_index = -1

    for i, line in enumerate(lines):

        normalized_line = re.sub(
            r'^\d+(?:\.\d+)*\.?\s*',
            '',
            line
        ).strip()

        if any(
            normalized_line.lower() == name.lower()
            for name in search_names
        ):
            start_index = i
            break

    if start_index == -1:
        return "Section not found"

    section_lines = []

    # Extract section content
    for line in lines[start_index + 1:]:

        numbered_heading = re.match(
            r'^(\d+(?:\.\d+)*)\.?\s+(.+)$',
            line
        )

        if numbered_heading:

            section_number = numbered_heading.group(1)

            # Stop only when the next main section starts
            if "." not in section_number:
                break

        # Check for another unnumbered main section
        normalized_line = re.sub(
            r'^\d+(?:\.\d+)*\.?\s*',
            '',
            line
        ).strip()

        if any(
            normalized_line.lower() == heading.lower()
            for heading in section_headings
        ):
            break

        section_lines.append(line)

    result = " ".join(section_lines).strip()

    if result:
        return result

    return "Section heading found, but no content extracted"




# ==========================================
# 14. EXTRACT INTRODUCTION
# ==========================================

def extract_introduction(text):

    return extract_section(text, "Introduction")


# ==========================================
# 15. EXTRACT REFERENCES
# ==========================================

def extract_references(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    for i, line in enumerate(lines):

        if re.match(
            r'^(?:\d+(?:\.\d+)*\.?\s*)?references$',
            line,
            re.IGNORECASE
        ):
            keyword_lines = []
            for j in range(i + 1, len(lines)):

                if re.match(r'^\d+(\.\d+)*\.?\s+', lines[j]):
                    break

                keyword_lines.append(lines[j])

            references = lines[i + 1:]

            if references:
                return "\n".join(references)

            return "References section is empty"

    return "References not found"


# ==========================================
# 16. EXTRACT ALL PAPER INFORMATION
# ==========================================

def extract_paper_details(pdf_path):

    text = extract_text(pdf_path)
    metadata = extract_metadata(pdf_path)

    if not text.strip():
        raise ValueError("No extractable text found in PDF.")

    return {
        "Title": get_title(text, metadata),
        "Author": get_author(text, metadata),
        "Year": get_publication_year(text, metadata),
        "Abstract": extract_abstract(text),
        "Keywords": extract_keywords(text),
        "Introduction": extract_introduction(text),
        "Method": extract_section(text, "Method"),
        "Findings": extract_section(text, "Findings"),
        "Results": extract_section(text, "Results"),
        "Discussion": extract_section(text, "Discussion"),
        "References": extract_references(text),
        "Metadata": metadata,
        "Full Text": text
    }


# ==========================================
# 17. TEST ALL FUNCTIONS
# ==========================================

if __name__ == "__main__":

    pdf_path = "papers/sample.pdf"

    try:

        print("\n========== PDF READER TESTING ==========")

        # Extract all information
        paper = extract_paper_details(pdf_path)
        print("\n--- METHOD-RELATED HEADINGS ---")

        for line in paper["Full Text"].splitlines():

            if re.search(
        r'\bmethod|methodology|participants|data collection|research design\b',
        line,
        re.IGNORECASE
    ):
                print(repr(line))
        print("\n--- AUTHOR EXTRACTION TEST ---")

        test_text = """
Deep Learning Approaches for Image Classification

John Smith, David Kumar

Abstract
This research explores deep learning...
"""

        print("Extracted author:", extract_author(test_text))
        test_text = """
A study published in 2018.

Research Paper Title: Python Programming

Publication Year: 2025
"""

        print("Extracted year:", extract_year(test_text))
        test_text = """
Abstract
This paper discusses Python.

1 Introduction
This is the introduction.
"""

        print(extract_abstract(test_text))
        test_text = """
Introduction
This is the introduction.

Methodology
We collected the data.

Results
The experiment was successful.

Discussion
The results were analysed.
"""

        print(extract_section(test_text, "Methodology"))
        print(extract_section(test_text, "Results"))
        print(extract_section(test_text, "Limitations"))
        empty_test = """
Results

Discussion
Some discussion content.
"""

        print(extract_section(empty_test, "Results"))
        test1 = "Keywords: Python, AI"
        test2 = "Keywords\nPython\nAI"

        print(extract_keywords(test1))
        print(extract_keywords(test2))
        # Test 1: Keywords on same line
        text1 = """
Keywords: Python, Machine Learning, AI
"""

# Test 2: Keywords on next line
        text2 = """
Keywords:
Python, Machine Learning, AI
"""

# Test 3: Keywords not available
        text3 = """
Abstract
This paper discusses AI.
"""

        print(extract_keywords(text1))
        print(extract_keywords(text2))
        print(extract_keywords(text3))
        test_text = """
4. Results
The experiment was successful.

4.1. Student performance
Students improved their scores.

5. Discussion
The results were positive.
"""

        print(extract_section(test_text, "Results"))
        test_text = """
Keywords: Python, AI
Machine Learning
Deep Learning
1. Introduction
This is the introduction.
"""

        print(extract_keywords(test_text))
        test_text = """
Deep Learning Approaches

mkruk @ uz.zgora.pl

John Smith, David Kumar

Abstract
This research explores deep learning.
"""

        print("Mixed author test:", extract_author(test_text))

        print("\n--- TITLE ---")
        print(paper["Title"])

        print("\n--- AUTHOR ---")
        print(paper["Author"])

        print("\n--- PUBLICATION YEAR ---")
        print(paper["Year"])

        print("\n--- ABSTRACT ---")
        print(paper["Abstract"])

        print("\n--- KEYWORDS ---")
        print(paper["Keywords"])

        print("\n--- INTRODUCTION ---")
        print(paper["Introduction"])

        print("\n--- METHOD ---")
        print(paper["Method"])

        print("\n--- FINDINGS ---")
        print(paper["Findings"])

        print("\n--- RESULTS ---")
        print(paper["Results"])

        print("\n--- DISCUSSION ---")
        print(paper["Discussion"])

        print("\n--- REFERENCES ---")
        print(paper["References"])

        print("\n--- PDF METADATA ---")

        print("\n--- IMPROVED SECTION TEST ---")

        print(extract_section(paper["Full Text"], "Method"))
        print(extract_section(paper["Full Text"], "Discussion"))

        for key, value in paper["Metadata"].items():
            print(f"{key}: {value}")

        print("\n--- MULTI-PAGE PDF TEST ---")

        print("Extracted characters:", len(paper["Full Text"]))
        print("Extracted words:", len(paper["Full Text"].split()))

        print("\n--- EMPTY TEXT TEST ---")
        print("Empty:", repr(clean_text("")))
        print("None:", repr(clean_text(None)))

        print("\nPDF reader testing completed!")

    except FileNotFoundError as e:
        print("File error:", e)

    except PdfReadError:
        print("PDF is corrupted or unreadable!")

    except ValueError as e:
        print("Validation error:", e)

    except Exception as e:
        print("Unexpected error:", e)
