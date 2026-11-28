
import json
from pathlib import Path


# Find the main project folder
BASE_DIR = Path(__file__).parent.parent

# Locations of our storyboard and generated images
SCRIPTS_DIR = BASE_DIR / "assets" / "scripts"
IMAGES_DIR = BASE_DIR / "assets" / "images"

STORYBOARD_FILE = SCRIPTS_DIR / "storyboard.json"
PROMPTS_FILE = SCRIPTS_DIR / "image_prompts.json"


def generate_images(storyboard):
    """
    Prepare image prompts for every scene.

    This first version does not generate AI images yet.
    It prepares and saves prompts without using a paid API.
    """

    # Make sure the folders exist
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

    # Store the prompts for all scenes
    image_prompts = []

    # Go through every scene in the storyboard
    for scene in storyboard["scenes"]:

        # Get the scene number
        scene_id = scene["scene_id"]

        # Get the scene title
        scene_title = scene["title"]

        # Get the image prompt
        prompt = scene["image_prompt"]

        # Create the expected image filename
        image_filename = f"scene_{scene_id:02d}.png"

        # Create a text file for this scene's prompt
        prompt_filename = f"scene_{scene_id:02d}_prompt.txt"
        prompt_file = SCRIPTS_DIR / prompt_filename

        # Save the prompt into a text file
        prompt_file.write_text(prompt, encoding="utf-8")

        # Add scene information to our prompt collection
        image_prompts.append({
            "scene_id": scene_id,
            "title": scene_title,
            "image_filename": image_filename,
            "prompt_filename": prompt_filename,
            "image_prompt": prompt
        })

        print(f"Prepared prompt for Scene {scene_id}: {scene_title}")

    # Save all image prompts together in one JSON file
    with open(PROMPTS_FILE, "w", encoding="utf-8") as file:
        json.dump(image_prompts, file, ensure_ascii=False, indent=4)

    print("\nImage prompts prepared successfully!")
    print(f"Prompts saved to: {PROMPTS_FILE}")
    print(f"Total scenes prepared: {len(image_prompts)}")

    # Return the prepared prompts for the next pipeline stage
    return image_prompts


if __name__ == "__main__":

    # Load the storyboard from the JSON file
    with open(STORYBOARD_FILE, "r", encoding="utf-8") as file:
        storyboard = json.load(file)

    # Run the image prompt preparation
    generate_images(storyboard)
