import PyPDF2

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

if __name__ == "__main__":
    pdf_path = "Electrodomesticos.pdf"
    content = extract_text_from_pdf(pdf_path)
    with open("products_list.txt", "w", encoding="utf-8") as f:
        f.write(content)
    print("Content written to products_list.txt")
