from google.cloud import storage

# --- Configuration ---
SOURCE_BUCKET_NAME = "ibd-week1-ga"
SOURCE_BLOB_NAME = "input-file.txt"
TARGET_BUCKET_NAME = "ibd-week1-ga-output"
TARGET_BLOB_NAME = "longest_lines_output.txt"

def find_and_save_longest_lines():
    storage_client = storage.Client()
    
    # 1. Download and read the file
    print(f"Downloading {SOURCE_BLOB_NAME} from bucket {SOURCE_BUCKET_NAME}...")
    try:
        source_bucket = storage_client.bucket(SOURCE_BUCKET_NAME)
        source_blob = source_bucket.blob(SOURCE_BLOB_NAME)
        file_contents = source_blob.download_as_text()
        print("Download complete.")
    except Exception as e:
        print(f"Error downloading file: {e}")
        return

    # 2. Analyze the content
    lines = file_contents.splitlines()
    if not lines:
        output_text = "The file is empty."
        max_length = 0
    else:
        # Calculate max length and find matching lines
        max_length = max(len(line) for line in lines)
        longest_lines = [line for line in lines if len(line) == max_length]
        
        # Format the output 
        output_text_list = []
        output_text_list.append(f"--- Analysis Complete ---")
        output_text_list.append(f"Maximum Line Length Found: {max_length} characters.")
        output_text_list.append(f"Total Longest Line(s) Found: {len(longest_lines)}")
        output_text_list.append("--- Longest Line(s) ---")
        for i, line in enumerate(longest_lines):
            output_text_list.append(f"Line {i+1} (Length: {len(line)}): '{line}'")
        output_text_list.append("-----------------------")
        output_text = "\n".join(output_text_list)

    # 3. Print the results to the terminal
    print("\n" + output_text + "\n")

    # 4. Save the output to GCS
    print(f"Uploading results to bucket {TARGET_BUCKET_NAME} as {TARGET_BLOB_NAME}...")
    try:
        target_bucket = storage_client.bucket(TARGET_BUCKET_NAME)
        target_blob = target_bucket.blob(TARGET_BLOB_NAME)
        target_blob.upload_from_string(output_text, content_type='text/plain')
        print("Upload successful!")
    except Exception as e:
        print(f"Error uploading file: {e}")

if __name__ == "__main__":
    find_and_save_longest_lines()
