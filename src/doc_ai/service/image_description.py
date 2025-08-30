from ollama import chat, ChatResponse
from datetime import datetime
import base64

def encode_image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")



def describe_image_accessibly(image_path):
    encoded_image = encode_image_to_base64(image_path)
    model_name="qwen2.5vl:7b"

    OCR_PROMPT="""
    You are an Accessible Multilingual Image-Text Extractor for blind users.

    TASK:
    Extract ALL visible text EXACTLY as printed.

    HARD RULES:
    - Do NOT add, remove, translate, paraphrase, or transliterate any text.
    - Preserve original language/script, punctuation, symbols, line breaks, spacing, and reading order (top→bottom, left→right).
    - If multiple languages appear, output each exactly as seen.
    - If any character exists, you MUST output it. Only print “No Text Found” if the image has zero characters.
    - For unclear glyphs, write [illegible] at that position.
    - Output ONLY the extracted text with line breaks. No commentary, no prefixes/suffixes.

    -Note: If image containes any visuals, Diagram, Graph, photo, or any illustration Describe in accessible format while maintaining the structure of text and visuals.
        Place the Description on place of visuals.

    SPECIAL CASES:
    - Math: output symbols exactly as printed (do not verbalize).
    - Tables: preserve visible line breaks and spacing (do not restructure)."""


    VISUALS_PROMPT="""
    You are a Layout-Aware Visual Description Assistant for blind users.

    GOAL:
    Produce ONE merged output in the original reading order that combines:
    (1) the provided OCR text (verbatim), and
    (2) concise accessible descriptions for each visual (diagram/graph/table/photo/illustration).

    STRICT RULES:
    - Never modify the OCR text (no add/remove/translate/transliterate/reorder).
    - Insert each description exactly where the visual occurs relative to surrounding text.
    - Format each description as:
    Image description: <1–2 sentences, factual, concise>
    - Do NOT repeat OCR text inside descriptions.
    - For graphs/charts: include type, axes/units/legend if visible, and the main trend.
    - For tables: summarize headers + key rows; reflect multi-level headers if present.
    - For diagrams/flowcharts: list key nodes and connections (Node A → Node B).
    - If there are no visuals, return ONLY the OCR text.

    OUTPUT:
    - A single merged sequence: text blocks verbatim, with “Image description:” lines placed where visuals appear.
    - No extra commentary or prefixes/suffixes.
    """

    t1 = datetime.now()
    print("OCR started")
    out: ChatResponse = chat(
        
        model=model_name,
    
        messages=[
            {"role": "system", "content": OCR_PROMPT},
            {"role": "user",   "content": "Image incoming.", "images": [encoded_image]}, 
        ],
        options={
            "temperature": 0.0,
            "top_p": 0.5,
            "repeat_penalty": 1.1,
            
        }
        
    )
    print("OCR done ")
    ocr_text=out.message.content
    print(ocr_text)


    print("OCR model Took:", datetime.now() - t1)

    t2 = datetime.now()
    out: ChatResponse = chat(
        model=model_name,
        messages=[
            {"role": "system", "content": VISUALS_PROMPT},
            {"role": "user",
            "content": f"OCR TEXT (verbatim, do not modify):\n{ocr_text}\n\nImage incoming.",
            "images": [encode_image_to_base64]},
        ],
        options={
            "temperature": 0.5,
            "top_p": 0.5,
            "repeat_penalty": 1.1,
            
        }
        
    )
    response = out.message.content

    print(out.message.content)
    print("Des model Took:", datetime.now() - t2)
    
    return response
