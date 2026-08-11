import pypdf

def process_pdf(file_path: str) -> list[str]:
    text = ""
    try:
        with open(file_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        raise Exception(f"Failed to read PDF: {str(e)}")
    
    # Simple chunking: 1000 characters with 200 character overlap
    chunk_size = 1000
    overlap = 200
    chunks = []
    
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunks.append(text[start:end])
        if end == text_length:
            break
        start += (chunk_size - overlap)
        
    return chunks
