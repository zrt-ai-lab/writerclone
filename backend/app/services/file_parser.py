from fastapi import UploadFile
import docx
import io

async def parse_file(file: UploadFile) -> str:
    content = await file.read()
    filename = file.filename.lower()
    
    if filename.endswith('.txt') or filename.endswith('.md'):
        try:
            return content.decode('utf-8')
        except UnicodeDecodeError:
            return content.decode('gbk', errors='ignore')
            
    elif filename.endswith('.docx'):
        try:
            doc = docx.Document(io.BytesIO(content))
            full_text = []
            for para in doc.paragraphs:
                full_text.append(para.text)
            return '\n'.join(full_text)
        except Exception as e:
            return f"Error parsing docx: {str(e)}"
            
    return ""
