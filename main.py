import json


# -----------------------------------------------------
# LOAD INPUT DATA
# -----------------------------------------------------

with open("audio_transcript.txt", "r") as file:
    audio_transcript = json.load(file)

with open("ocr_metadata.txt", "r") as file:
    ocr_metadata = json.load(file)

with open("object_metadata.txt", "r") as file:
    object_metadata = json.load(file)


# -----------------------------------------------------
# PHASE 1 : Create Temporal Chunks
# -----------------------------------------------------

def create_chunks(video_length, chunk_size):

    chunks = []
    chunk_id = 1

    for start in range(0, video_length, chunk_size):

        end = min(start + chunk_size, video_length)

        chunk = {
            "chunk_id": chunk_id,
            "start": start,
            "end": end,
            "audio": [],
            "ocr": [],
            "objects": set()
        }

        chunks.append(chunk)
        chunk_id += 1

    return chunks


# -----------------------------------------------------
# PHASE 2 : Audio Alignment
# -----------------------------------------------------

def audio_overlaps_chunk(audio, chunk):

    return (
        audio["start"] < chunk["end"] and
        audio["end"] > chunk["start"]
    )


def align_audio(audio_transcript, chunks):

    for audio in audio_transcript:
        for chunk in chunks:

            if audio_overlaps_chunk(audio, chunk):
                chunk["audio"].append(audio["text"])


# -----------------------------------------------------
# PHASE 3 : OCR Alignment
# -----------------------------------------------------

def ocr_belongs_to_chunk(ocr, chunk):

    return (
        chunk["start"] <= ocr["timestamp"] < chunk["end"]
    )


def align_ocr(ocr_metadata, chunks):

    for ocr in ocr_metadata:
        for chunk in chunks:

            if ocr_belongs_to_chunk(ocr, chunk):
                chunk["ocr"].append(ocr["text_on_screen"])


# -----------------------------------------------------
# PHASE 4 : Object Alignment
# -----------------------------------------------------

def object_belongs_to_chunk(obj, chunk):

    return (
        chunk["start"] <= obj["timestamp"] < chunk["end"]
    )


def align_objects(object_metadata, chunks):

    for obj in object_metadata:
        for chunk in chunks:

            if object_belongs_to_chunk(obj, chunk):
                chunk["objects"].update(obj["detected_objects"])


# -----------------------------------------------------
# PHASE 5 : Build Final Search Documents
# -----------------------------------------------------

def build_search_documents(chunks):

    search_documents = []

    for chunk in chunks:

        combined_content = []

        combined_content.extend(chunk["audio"])
        combined_content.extend(chunk["ocr"])

        combined_text = " ".join(combined_content)

        document = {
            "chunk_id": chunk["chunk_id"],
            "time_range": f"{chunk['start']}-{chunk['end']}",
            "combined_text_content": combined_text,
            "detected_objects": sorted(chunk["objects"])
        }

        search_documents.append(document)

    return search_documents


# -----------------------------------------------------
# DRIVER
# -----------------------------------------------------

VIDEO_LENGTH = 60
CHUNK_SIZE = 15

chunks = create_chunks(VIDEO_LENGTH, CHUNK_SIZE)

align_audio(audio_transcript, chunks)
align_ocr(ocr_metadata, chunks)
align_objects(object_metadata, chunks)

search_documents = build_search_documents(chunks)


# -----------------------------------------------------
# OUTPUT : ALIGNED CHUNKS
# -----------------------------------------------------

print("=" * 80)
print("ALIGNED CHUNKS")
print("=" * 80)

for chunk in chunks:

    print(f"\nChunk {chunk['chunk_id']}")
    print(f"Time Range : {chunk['start']}-{chunk['end']} sec")

    print("\nAudio")

    if chunk["audio"]:
        for sentence in chunk["audio"]:
            print(f"  • {sentence}")
    else:
        print("  No Audio")

    print("\nOCR")

    if chunk["ocr"]:
        for text in chunk["ocr"]:
            print(f"  • {text}")
    else:
        print("  No OCR")

    print("\nDetected Objects")

    if chunk["objects"]:
        for obj in sorted(chunk["objects"]):
            print(f"  • {obj}")
    else:
        print("  No Objects")

    print("-" * 80)


# -----------------------------------------------------
# OUTPUT : FINAL SEARCH DOCUMENTS
# -----------------------------------------------------

print("\n" + "=" * 80)
print("FINAL SEARCH DOCUMENTS")
print("=" * 80)

print(json.dumps(search_documents, indent=4))