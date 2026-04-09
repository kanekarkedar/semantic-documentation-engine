import xml.etree.ElementTree as ET
import os

def list_dita_files(map_filename):
    # Check if the file exists
    if not os.path.exists(map_filename):
        print(f"Error: {map_filename} not found.")
        return

    try:
        # Parse the XML file
        tree = ET.parse(map_filename)
        root = tree.getroot()

        print(f"Reading Map: {map_filename}")
        print("-" * 30)

        # Find all <topicref> elements anywhere in the document
        # .//topicref finds them even if they are nested inside <topichead>
        files = []
        for topicref in root.findall('.//topicref'):
            href = topicref.get('href')
            if href:
                files.append(href)

        # Print the results in order
        if files:
            for i, filename in enumerate(files, 1):
                print(f"{i}. {filename}")
        else:
            print("No referenced DITA files found in the map.")

    except ET.ParseError as e:
        print(f"Error parsing XML: {e}")

if __name__ == "__main__":
    # Specify the map file created in the previous step
    target_map = "ollama_setup.ditamap"
    list_dita_files(target_map)