import json
import os
import sys
from lxml import etree

def parse_dita_file(filepath):
    """
    Parses a DITA file with error handling for missing files or malformed XML.
    """
    # VALIDATION 1: Check if the file actually exists on disk
    if not os.path.exists(filepath):
        print(f"  [SKIPPING] File not found: {filepath}")
        return None

    try:
        # Use a recovery parser to handle minor XML errors
        parser = etree.XMLParser(load_dtd=False, recover=True, remove_comments=True)
        tree = etree.parse(filepath, parser)
        root = tree.getroot()

        # VALIDATION 2: Basic DITA structure check (must have a title)
        title_element = root.find(".//title")
        title_text = title_element.text if title_element is not None else "Untitled Topic"

        # Metadata extraction
        metadata = {
            "id": root.get("id", "no-id"),
            "type": root.tag,
            "filename": os.path.basename(filepath),
            "status": "valid"
        }

        # Extract body content (Concept, Task, Reference, or Troubleshooting bodies)
        body_content = ""
        # Look for the first child element that ends in 'body'
        for child in root:
            if child.tag.endswith("body"):
                body_content = "".join(child.xpath("string()")).strip()
                break

        return {
            "title": title_text,
            "metadata": metadata,
            "body": " ".join(body_content.split())
        }

    except etree.XMLSyntaxError as e:
        # VALIDATION 3: Handle malformed XML
        print(f"  [ERROR] Malformed XML in {filepath}: {e}")
        return None
    except Exception as e:
        # VALIDATION 4: Catch-all for unexpected issues (e.g., permission errors)
        print(f"  [ERROR] Unexpected error processing {filepath}: {e}")
        return None

def convert_map_to_json(map_filename, output_json):
    """
    Reads the DITA map and converts all valid linked files to JSON.
    """
    # VALIDATION 5: Check if the Map file exists
    if not os.path.exists(map_filename):
        print(f"CRITICAL ERROR: Map file '{map_filename}' not found. Execution halted.")
        return

    print(f"Starting conversion of map: {map_filename}")
    
    try:
        tree = etree.parse(map_filename)
        # Find all hrefs, but filter out empty ones
        topicrefs = [href for href in tree.xpath(".//topicref/@href") if href]
        
        if not topicrefs:
            print("Warning: The map exists but contains no valid <topicref> links.")
            return

        processed_data = []
        for href in topicrefs:
            print(f"Processing: {href}...")
            data = parse_dita_file(href)
            if data:
                processed_data.append(data)

        # Write output even if some files failed (saving the successful ones)
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(processed_data, f, indent=4)
        
        print("-" * 30)
        print(f"Success! Processed {len(processed_data)} of {len(topicrefs)} files.")
        print(f"Output saved to: {output_json}")

    except etree.XMLSyntaxError:
        print(f"CRITICAL ERROR: The map file '{map_filename}' is not valid XML.")
    except Exception as e:
        print(f"CRITICAL ERROR: An unexpected error occurred: {e}")

if __name__ == "__main__":
    # You can change these filenames to test broken paths
    convert_map_to_json("ollama_setup.ditamap", "ollama_documentation.json")