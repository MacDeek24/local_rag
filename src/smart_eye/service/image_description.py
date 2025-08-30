import ollama
import os
import time
from src.smart_eye.config.settings import MODEL_NAME
# --- Configuration ---
MODEL_NAME = 'gemma3:4b'


# --- Main Logic ---
def describe_image(image_path,PROMPT_TEXT):
    """
    Main function to run the offline vision model inference.
    """
    start_time = time.time()

    # Check if the image file exists
    if not os.path.exists(image_path):
        raise FileNotFoundError("File not found.")

    # try:
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                'role': 'user',
                'content': PROMPT_TEXT,
                'images': [image_path]
            }
        ]
    )

    # Print the response from the model
    print("--- Model Response ---")
    description = response['message']['content']
    print(description)
    print("--------------------")
    end_time = time.time()
    print(f"🕒 Time taken: {end_time - start_time:.2f} seconds")

    return description
    # except Exception as e:
    #     print(f"An error occurred: {e}")
