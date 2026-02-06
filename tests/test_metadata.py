import sys
import os
import json

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.generators import script_generator

if __name__ == "__main__":
    print("Testing Metadata Generation...")
    
    # Mock script data
    mock_script = [
        {"text": "Did you know that honey never spoils?", "visual": "honey jar"},
        {"text": "Archaeologists managed to find edible honey in ancient Egyptian tombs.", "visual": "ancient egypt tomb"}
    ]
    
    try:
        # Call the function directly
        metadata = script_generator.generate_metadata(mock_script, topic="Honey Facts")
        print("\nMetadata Result:")
        print(json.dumps(metadata, indent=2))
        
        if metadata.get("title") == "Generated Short":
            print("\nFAILURE: Returned placeholder data. Check logs above for 'Error generating metadata'.")
        else:
            print("\nSUCCESS: Returned real metadata.")
            
    except Exception as e:
        print(f"\nCRITICAL ERROR: {e}")
