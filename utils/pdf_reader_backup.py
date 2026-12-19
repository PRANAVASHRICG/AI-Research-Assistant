
from pypdf import PdfReader
import re


# ==========================================
# 1. CLEAN EXTRACTED PDF TEXT
# ==========================================

def clean_text(text):

    if not text:
        return ""

    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    text = text.strip()

    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = re.sub(r'[ \t]+', ' ', line)
        cleaned_lines.append(line.strip())

    text = "\n".join(cleaned_lines)
    text = re.sub(r'\n{3,}', '\n\n', text)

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
        "sub syst em": "subsystem"
    }

    for wrong, correct in corrections.items():
        text = text.replace(wrong, correct)

    return text


# ==========================================
# 2. EXTRACT TEXT FROM PDF
# ==========================================

def extract_text(pdf_path):

    try:

        reader = PdfReader(pdf_path)
        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        text = clean_text(text)

        return text

    except Exception as e:

        print("Error extracting PDF text:", e)
        return ""


# ==========================================
# 3. EXTRACT PDF METADATA
# ==========================================

def extract_metadata(pdf_path):

    reader = PdfReader(pdf_path)
    metadata = reader.metadata

    return {
        "Title": metadata.title if metadata else None,
        "Author": metadata.author if metadata else None,
        "Subject": metadata.subject if metadata else None
    }


# ==========================================
# 4. EXTRACT TITLE
# ==========================================

def extract_title(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    for i in range(len(lines)):

        if "Research paper" in lines[i]:

            if i + 2 < len(lines):

                title = lines[i + 1] + " " + lines[i + 2]

                return title

    return "Title not found"


# ==========================================
# 5. EXTRACT AUTHOR
# ==========================================

def extract_author(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    for i in range(len(lines)):

        if "Research paper" in lines[i]:

            if i + 3 < len(lines):
                return lines[i + 3]

    return "Author not found"


# ==========================================
# 6. EXTRACT PUBLICATION YEAR
# ==========================================

def extract_year(text):

    years = re.findall(r'\b(?:19|20)\d{2}\b', text)

    if years:
        return years[0]

    return "Year not found"


# ==========================================
# 7. EXTRACT ABSTRACT
# ==========================================

def extract_abstract(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    for i in range(len(lines)):

        if lines[i].lower() == "abstract":

            abstract_lines = []

            for j in range(i + 1, len(lines)):

                if lines[j].lower().startswith("keywords:"):
                    break

                if re.match(
                    r'^\d+\.\s+introduction\b',
                    lines[j],
                    re.IGNORECASE
                ):
                    break

                abstract_lines.append(lines[j])

            return " ".join(abstract_lines)

    return "Abstract not found"


# ==========================================
# 8. EXTRACT INTRODUCTION
# ==========================================

def extract_introduction(text):

    return extract_section(text, "Introduction")


# ==========================================
# 9. EXTRACT ANY SECTION
# ==========================================

def extract_section(text, section_name):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    section_headings = [
        "Introduction",
        "Method",
        "Methodology",
        "Findings",
        "Results",
        "Discussion",
        "Discussion and conclusions",
        "Conclusion",
        "References"
    ]

    for i in range(len(lines)):

        pattern = (
            rf'^(?:\d+(\.\d+)*\.?\s*)?'
            rf'{re.escape(section_name)}$'
        )

        if re.match(pattern, lines[i], re.IGNORECASE):

            section_lines = []

            for j in range(i + 1, len(lines)):

                # Stop at the next major numbered heading.
                # Allows numbered subsections such as 4.5 and 4.6.
                if re.match(r'^\d+\.\s+', lines[j]):
                    break

                # Stop at an unnumbered major heading.
                if lines[j].lower() in [
                    heading.lower()
                    for heading in section_headings
                ]:
                    break

                section_lines.append(lines[j])

            result = " ".join(section_lines)

            if result:
                return result

            return "Section heading found, but no content extracted"

    return "Section not found"


# ==========================================
# 10. EXTRACT KEYWORDS
# ==========================================

def extract_keywords(text):

    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    for i in range(len(lines)):

        match = re.search(
            r'keywords\s*:\s*(.*)',
            lines[i],
            re.IGNORECASE
        )

        if match:

            keyword_lines = []

            keyword = match.group(1).strip()

            if keyword:
                keyword_lines.append(keyword)

            if i + 1 < len(lines):

                next_line = lines[i + 1]

                if not re.match(r'^\d+(\.\d+)*\.?\s+', next_line):
                    keyword_lines.append(next_line)

            return " ".join(keyword_lines)

    return "Keywords not found"


# ==========================================
# 11. TEST ALL FUNCTIONS
# ==========================================

if __name__ == "__main__":

    pdf_path = "papers/sample.pdf"

    text = extract_text(pdf_path)

    if not text.strip():

        print("No extractable text found!")

    else:

        print("PDF text extracted successfully!")

        # Metadata
        metadata = extract_metadata(pdf_path)

        print("\n--- PDF METADATA ---")

        for key, value in metadata.items():
            print(f"{key}: {value}")

        # Title
        title = extract_title(text)

        if title == "Title not found":
            title = metadata["Title"] or "Title not found"

        print("\nTitle:", title)

        # Author
        author = extract_author(text)

        if author == "Author not found":
            author = metadata["Author"] or "Author not found"

        print("\nAuthor:", author)

        # Year
        print("\nYear:", extract_year(text))

        # Abstract
        print("\n--- ABSTRACT ---")
        print(extract_abstract(text))

        # Keywords
        print("\n--- KEYWORDS ---")
        print(extract_keywords(text))

        # Introduction
        print("\n--- INTRODUCTION ---")
        print(extract_introduction(text))

        # Method
        print("\n--- METHOD ---")
        print(extract_section(text, "Method"))

        # Findings
        print("\n--- FINDINGS ---")
        print(extract_section(text, "Findings"))

        # Discussion
        print("\n--- DISCUSSION AND CONCLUSIONS ---")
        print(
            extract_section(
                text,
                "Discussion and conclusions"
            )
        )

        # References
        print("\n--- REFERENCES ---")
        print(extract_section(text, "References"))

        print("\nPDF reader testing completed!")
