
from pathlib import Path


# Find the main project folder
BASE_DIR = Path(__file__).parent.parent

# Location where the story will be saved
SCRIPTS_DIR = BASE_DIR / "assets" / "scripts"
STORY_FILE = SCRIPTS_DIR / "story.txt"


def generate_script():
    # Our Amharic film story
    story = """
የአንድ ጠብታ ተስፋ

በአንድ ትንሽ የኢትዮጵያ መንደር
ሳራ የምትባል ትጉህ ልጅ ከእናቷ ጋር ትኖር ነበር።

አንድ ቀን ከትምህርት ቤት ስትመለስ፣
አንድ አረጋዊት ሴት ከባድ የውሃ ጀሪካን
ተሸክማ ስትሄድ አየች።

ሳራ ወደ እሷ ቀረበችና
"እናቴ፣ እርዳታ ይፈልጋሉ?" ብላ ጠየቀቻት።

አረጋዊቷ "እጄ ደክሞኛል ልጄ" አለች።

ሳራ የውሃውን ጀሪካን ተቀብላ
እስከ ቤቷ ድረስ አገዛት።

በሚቀጥለው ቀን አረጋዊቷ
ትንሽ የዛፍ ችግኝ ለሳራ ሰጠቻት።

"ይህን ተክይ። እንደ ደግነትሽ ያድጋል" አለች።

ሳራ ችግኙን ተከለች፣
በየቀኑም ውሃ አጠጣችው።

ወራት አለፉ። ችግኙ ትልቅ ዛፍ ሆነ።

ከዛ በኋላ የመንደሩ ልጆች
ከዛፉ ጥላ ስር ይጫወቱ ነበር፣
አዛውንቶችም እዚያ ያርፉ ነበር።

ሳራ በደስታ ተመለከተችው።

አንድ ትንሽ ደግነት እንደ ዛፍ ያድጋል፤
ጥላውም ለብዙዎች ይሆናል።
"""

    # Make sure the scripts folder exists
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save the story as a text file
    STORY_FILE.write_text(story.strip(), encoding="utf-8")

    print(f"Story saved successfully: {STORY_FILE}")

    # Return the story so other pipeline stages can use it
    return story.strip()


if __name__ == "__main__":
    generate_script()
