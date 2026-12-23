from pypdf import PdfReader

def extract_text_from_pdf(path:str)->str:
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()+"\n"
    return text


if __name__ == "__main__":
    print(extract_text_from_pdf("data/samples/malicious_injection.pdf"))