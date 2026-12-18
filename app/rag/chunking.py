def chunk_text(text, size= 500, overlap= 50):
    words= text.split()
    chunks= []
    i= 0
    while i < len(words):
        part= words[i:i +size]
        chunks.append(" ".join(part))
        i += size -overlap
    return   chunks
