
import json
from pathlib import Path


# Find the main project folder
BASE_DIR = Path(__file__).parent.parent

# File locations
SCRIPTS_DIR = BASE_DIR / "assets" / "scripts"
STORY_FILE = SCRIPTS_DIR / "story.txt"
STORYBOARD_FILE = SCRIPTS_DIR / "storyboard.json"


def create_storyboard(story):
    """
    Convert the story into 6 structured scenes.
    Each scene contains description, narration,
    image prompt, and video prompt.
    """

    scenes = [
        {
            "scene_id": 1,
            "title": "Sara Returns from School",
            "duration_seconds": 6,
            "description": (
                "Sara walks home from school along "
                "a peaceful Ethiopian village path."
            ),
            "narration": (
                "በአንድ ትንሽ የኢትዮጵያ መንደር "
                "ሳራ የምትባል ትጉህ ልጅ "
                "ከእናቷ ጋር ትኖር ነበር።"
            ),
            "image_prompt": (
                "A 10-year-old Ethiopian girl named Sara, "
                "warm dark-brown skin, two neat black braids, "
                "yellow dress, white shirt, brown sandals, "
                "small school backpack, walking home on a "
                "rural Ethiopian village dirt road, traditional "
                "houses, green trees, golden afternoon light, "
                "cinematic 3D animated film, 16:9."
            ),
            "video_prompt": (
                "Sara walks naturally along the village path. "
                "Her backpack gently bounces, her braids sway, "
                "and she looks around happily. Leaves move "
                "in a gentle breeze. Camera smoothly tracks "
                "backward in front of Sara. Warm afternoon light."
            ),
        },
        {
            "scene_id": 2,
            "title": "The Elderly Woman Needs Help",
            "duration_seconds": 6,
            "description": (
                "An elderly woman struggles to carry "
                "a heavy water container."
            ),
            "narration": (
                "አንድ ቀን ከትምህርት ቤት ስትመለስ፣ "
                "አንድ አረጋዊት ሴት ከባድ የውሃ "
                "ጀሪካን ተሸክማ ስትሄድ አየች።"
            ),
            "image_prompt": (
                "An elderly Ethiopian woman wearing a traditional "
                "white netela, walking slowly along a rural "
                "village path while carrying a heavy yellow "
                "water jerrycan, tired expression, traditional "
                "houses, countryside, cinematic 3D animation, 16:9."
            ),
            "video_prompt": (
                "The elderly woman walks slowly and carefully "
                "with the heavy water container. She pauses, "
                "adjusts her grip, and looks tired. Camera "
                "slowly pushes toward her. Her clothes and "
                "nearby grass move gently in the breeze."
            ),
        },
        {
            "scene_id": 3,
            "title": "Sara Helps the Woman",
            "duration_seconds": 7,
            "description": (
                "Sara kindly takes the water container "
                "and helps the elderly woman."
            ),
            "narration": (
                "ሳራ ወደ እሷ ቀረበችና "
                "እናቴ፣ እርዳታ ይፈልጋሉ? "
                "ብላ ጠየቀቻት።"
            ),
            "image_prompt": (
                "The same Ethiopian girl Sara, wearing her "
                "yellow dress and school backpack, kindly helping "
                "an elderly woman carry a yellow water container "
                "on a village path. The woman looks grateful. "
                "Cinematic 3D animated film, 16:9."
            ),
            "video_prompt": (
                "Sara approaches the elderly woman, smiles, "
                "and gently takes the water container with both "
                "hands. The elderly woman relaxes and smiles "
                "gratefully. Camera moves slowly sideways "
                "capturing both characters."
            ),
        },
        {
            "scene_id": 4,
            "title": "The Gift of a Sapling",
            "duration_seconds": 7,
            "description": (
                "The elderly woman gives Sara a small "
                "tree sapling as a gift."
            ),
            "narration": (
                "በሚቀጥለው ቀን አረጋዊቷ "
                "ትንሽ የዛፍ ችግኝ ለሳራ ሰጠቻት። "
                "ይህን ትከይ። እንደ ደግነትሽ "
                "ያድጋል አለች።"
            ),
            "image_prompt": (
                "An elderly Ethiopian woman lovingly giving "
                "a small green tree sapling to Sara, a 10-year-old "
                "girl with two black braids, yellow dress, "
                "white shirt, and school backpack. Sara accepts "
                "it with both hands. Warm sunlight, emotional "
                "cinematic 3D animation, 16:9."
            ),
            "video_prompt": (
                "The elderly woman gently presents the sapling. "
                "Sara accepts it with both hands, looks at the "
                "plant happily, then looks up and smiles. "
                "Camera slowly moves closer to their hands "
                "and the sapling, then toward their faces."
            ),
        },
        {
            "scene_id": 5,
            "title": "Sara Plants the Sapling",
            "duration_seconds": 8,
            "description": (
                "Sara plants the sapling and waters it "
                "every day with care."
            ),
            "narration": (
                "ሳራ ችግኙን ተከለች፣ "
                "በየቀኑም ውሃ አጠጣችው።"
            ),
            "image_prompt": (
                "Sara, the same Ethiopian girl with two black "
                "braids and yellow dress, kneeling beside her "
                "village home, planting a small green tree "
                "sapling and watering it. Beautiful soil, "
                "morning light, cinematic 3D animation, 16:9."
            ),
            "video_prompt": (
                "Sara kneels, places the sapling carefully "
                "into the soil, covers its roots, and waters "
                "it using a small container. Camera moves "
                "down to her hands and the plant, then tilts "
                "up to her hopeful smile."
            ),
        },
        {
            "scene_id": 6,
            "title": "The Tree Gives Shade to Everyone",
            "duration_seconds": 8,
            "description": (
                "The tree grows large. Children play and "
                "elderly villagers rest beneath its shade."
            ),
            "narration": (
                "ወራት አለፉ። ችግኙ ትልቅ ዛፍ ሆነ። "
                "የመንደሩ ልጆች ከዛፉ ጥላ ስር "
                "ይጫወቱ ነበር፣ አዛውንቶችም "
                "እዚያ ያርፉ ነበር። "
                "አንድ ትንሽ ደግነት እንደ ዛፍ "
                "ያድጋል፤ ጥላውም ለብዙዎች ይሆናል።"
            ),
            "image_prompt": (
                "A large beautiful green tree in an Ethiopian "
                "village. Children happily play beneath it, "
                "elderly villagers rest in the shade, and Sara "
                "stands proudly beside the tree wearing her "
                "yellow dress and two black braids. Golden-hour "
                "light, cinematic 3D animated film, 16:9."
            ),
            "video_prompt": (
                "Children play gently beneath the tree while "
                "elderly villagers rest and smile. Sara looks "
                "proudly at the tree and the happy community. "
                "Leaves sway in the breeze. Camera begins wide, "
                "then slowly cranes upward and pulls back "
                "revealing the peaceful village."
            ),
        },
    ]

    # Include the original story in the storyboard data
    storyboard = {
        "project_title": "A Drop of Kindness",
        "language": "Amharic",
        "total_scenes": len(scenes),
        "total_duration_seconds": sum(
            scene["duration_seconds"] for scene in scenes
        ),
        "original_story": story,
        "scenes": scenes,
    }

    # Save storyboard as JSON
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(STORYBOARD_FILE, "w", encoding="utf-8") as file:
        json.dump(
            storyboard,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Storyboard saved: {STORYBOARD_FILE}")
    print(f"Total scenes: {len(scenes)}")
    print(
        "Total duration:",
        storyboard["total_duration_seconds"],
        "seconds"
    )

    return storyboard


if __name__ == "__main__":
    story = STORY_FILE.read_text(encoding="utf-8")
    create_storyboard(story)
