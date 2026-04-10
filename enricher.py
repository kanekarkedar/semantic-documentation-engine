import os
import json
import glob
import time
from google import genai 
from dotenv import load_dotenv

# 1. Configuration
# We tell it to look for our .env file
load_dotenv(dotenv_path="hmm.env")

# Now it pulls the key from your custom file
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: GEMINI_API_KEY not found in your .env")
    exit()

client = genai.Client(api_key=api_key)

# 2. System Instruction
system_instruction = """
You are a Senior Developer Experience (DX) Engineer. 
Your goal is to transform dry, legacy DITA JSON into high-conversion MDX documentation.

CRITICAL REQUIREMENTS:
1. FRONTMATTER: Every file MUST start with a YAML frontmatter block.
2. MDX COMPONENTS: Use <Callout type="info"> and <CodeBlock>.
3. TONE: Active voice, developer-centric, and concise.
"""

def enrich_content(json_data):
    prompt = f"Transform the following JSON data into a structured MDX file. DATA: {json_data}"
    
    # UPDATED: Using Gemini 2.5 Flash (The most affordable option for this task) instead of Gemini 2.0 Flash which is deprecated.
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        config={'system_instruction': system_instruction},
        contents=prompt
    )
    return response.text

def main():
    input_folder = 'data/processed'
    output_folder = 'data/enriched'
    
    os.makedirs(input_folder, exist_ok=True)
    os.makedirs(output_folder, exist_ok=True)
    
    json_files = glob.glob(f"{input_folder}/*.json")
    
    if not json_files:
        print("No JSON files found.")
        return

    print(f"Found {len(json_files)} files. Starting AI Enrichment...")

    for file_path in json_files:
        file_name = os.path.basename(file_path)
        mdx_name = file_name.replace('.json', '.mdx')
        
        # 1. Read and Validate
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                legacy_json = json.dumps(data)
        except Exception as e:
            print(f"Skipping {file_name}: {e}")
            continue

        # 2. Process
        try:
            print(f"Processing: {file_name}...")
            mdx_content = enrich_content(legacy_json)
            
            with open(os.path.join(output_folder, mdx_name), 'w') as f:
                f.write(mdx_content)
            
            print(f"Successfully enriched: {mdx_name}")
                
        except Exception as e:
            print(f"AI Error processing {file_name}: {e}")

        # 3. RESTORED: Your time.sleep(1) is back where it belongs!
        # This runs after every attempt, success or failure.
        time.sleep(1) 

    print(f"\nSuccess! All files enriched and saved to {output_folder}.")

if __name__ == "__main__":
    main()