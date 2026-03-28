"""
music_mapper.py  —  Updated with working YouTube IDs + more tracks per emotion
"""
import random

EMOTION_CATALOG = {
    "happy": {
        "genre": "Upbeat & Pop",
        "description": "Bright, feel-good energy to match your smile ✨",
        "mood_emoji": "😊",
        "gradient": "linear-gradient(135deg,#f7971e,#ffd200,#ff6b6b)",
        "bg_class": "bg-happy",
        "tracks": [
            {"id": "ZbZSe6N_BXs", "title": "Happy",                    "artist": "Pharrell Williams",          "dur": "3:53"},
            {"id": "ru0K8uYEZWw", "title": "Can't Stop the Feeling",   "artist": "Justin Timberlake",          "dur": "3:56"},
            {"id": "60ItHLz5WEA", "title": "Uptown Funk",              "artist": "Mark Ronson ft Bruno Mars",  "dur": "4:30"},
            {"id": "ktvTqknDobU", "title": "Roar",                     "artist": "Katy Perry",                 "dur": "3:43"},
            {"id": "nfWlot6h_JM", "title": "Shake It Off",             "artist": "Taylor Swift",               "dur": "3:39"},
            {"id": "OPf0YbXqDm0", "title": "Happy (Live)",             "artist": "Pharrell Williams",          "dur": "4:01"},
            {"id": "hT_nvWreIhg", "title": "Counting Stars",           "artist": "OneRepublic",                "dur": "4:17"},
            {"id": "2vjPBrBU-TM", "title": "Good as Hell",             "artist": "Lizzo",                      "dur": "2:38"},
        ],
    },

    "sad": {
        "genre": "Lo-fi & Acoustic",
        "description": "Let the music hold you through the quiet moments 🌧️",
        "mood_emoji": "😢",
        "gradient": "linear-gradient(135deg,#1a1a2e,#16213e,#0f3460)",
        "bg_class": "bg-sad",
        "tracks": [
            {"id": "5qap5aO4i9A", "title": "Lofi Hip Hop Radio",       "artist": "Lofi Girl",                  "dur": "∞"},
            {"id": "hHW1oY26kxQ", "title": "Let Her Go",               "artist": "Passenger",                  "dur": "4:13"},
            {"id": "YkgkThdzX-8", "title": "Someone Like You",         "artist": "Adele",                      "dur": "4:45"},
            {"id": "CvCLhq8okxc", "title": "The Night We Met",         "artist": "Lord Huron",                 "dur": "3:28"},
            {"id": "bo_efYhYU2A", "title": "Skinny Love",              "artist": "Bon Iver",                   "dur": "3:58"},
            {"id": "tQ0yjYMHvMI", "title": "All I Want",               "artist": "Kodaline",                   "dur": "5:01"},
            {"id": "yBV5KTKDLCM", "title": "Say Something",            "artist": "A Great Big World",          "dur": "3:49"},
            {"id": "djV11Xbc914", "title": "Africa (Slowed)",           "artist": "Toto",                       "dur": "4:55"},
        ],
    },

    "angry": {
        "genre": "Rock & Metal",
        "description": "Unleash it. Channel that fire into something powerful 🔥",
        "mood_emoji": "😠",
        "gradient": "linear-gradient(135deg,#1a0000,#8b0000,#ff4500)",
        "bg_class": "bg-angry",
        "tracks": [
            {"id": "aWxO8lMBVGk", "title": "Numb",                     "artist": "Linkin Park",                "dur": "3:05"},
            {"id": "eVTXPUF4Oz4", "title": "In The End",               "artist": "Linkin Park",                "dur": "3:36"},
            {"id": "Wy5nHbLFVLU", "title": "Enter Sandman",            "artist": "Metallica",                  "dur": "5:32"},
            {"id": "d_HlPboLRL8", "title": "Believer",                 "artist": "Imagine Dragons",            "dur": "3:24"},
            {"id": "w8KQmps-Sog", "title": "Natural",                  "artist": "Imagine Dragons",            "dur": "3:09"},
            {"id": "7wtfhZwyrcc", "title": "Monster",                  "artist": "Imagine Dragons",            "dur": "3:54"},
            {"id": "kXYiU_JCYtU", "title": "Numb Encore",             "artist": "Linkin Park & Jay-Z",        "dur": "3:08"},
            {"id": "4H4kBOkBPss", "title": "Killing Me Softly (Rock)", "artist": "Fugees",                     "dur": "4:58"},
        ],
    },

    "neutral": {
        "genre": "Ambient & Chill",
        "description": "Steady, focused, in the flow. Keep the vibe alive 🌊",
        "mood_emoji": "😐",
        "gradient": "linear-gradient(135deg,#0f0c29,#302b63,#24243e)",
        "bg_class": "bg-neutral",
        "tracks": [
            {"id": "jfKfPfyJRdk", "title": "Lofi Study Radio",         "artist": "Lofi Girl",                  "dur": "∞"},
            {"id": "4xDzrJKXOOY", "title": "Synthwave Radio",          "artist": "Lofi Girl",                  "dur": "∞"},
            {"id": "lTRiuFIWV54", "title": "Nuvole Bianche",           "artist": "Ludovico Einaudi",           "dur": "5:56"},
            {"id": "C2kHNbFQgEA", "title": "Weightless",               "artist": "Marconi Union",              "dur": "8:09"},
            {"id": "inpok4MKVLM", "title": "Clair de Lune",            "artist": "Debussy Piano",              "dur": "5:00"},
            {"id": "tNkZsRW7h2c", "title": "Experience",               "artist": "Ludovico Einaudi",           "dur": "5:13"},
            {"id": "77ZozI0rw7w", "title": "Chillhop Essentials",      "artist": "Chillhop Music",             "dur": "∞"},
            {"id": "qk2Nap_RMSM", "title": "Deep Focus",               "artist": "Study Music",                "dur": "3:22"},
        ],
    },

    "surprise": {
        "genre": "Energetic & Electronic",
        "description": "That rush of adrenaline — let's ride it ⚡",
        "mood_emoji": "😲",
        "gradient": "linear-gradient(135deg,#1a1a1a,#00c9ff,#92fe9d)",
        "bg_class": "bg-surprise",
        "tracks": [
            {"id": "uelHwf8o7_U", "title": "Levels",                   "artist": "Avicii",                     "dur": "5:37"},
            {"id": "2CZ00MaXCjI", "title": "Wake Me Up",               "artist": "Avicii",                     "dur": "4:33"},
            {"id": "y6Sxv-sUYtM", "title": "Titanium",                 "artist": "David Guetta ft. Sia",       "dur": "4:05"},
            {"id": "QK8mJJJvaes", "title": "Don't You Worry Child",    "artist": "Swedish House Mafia",        "dur": "3:44"},
            {"id": "d8_mhBUoGHA", "title": "Alive",                    "artist": "Daft Punk",                  "dur": "5:42"},
            {"id": "5NV6Rdv1h3Q", "title": "Get Lucky",                "artist": "Daft Punk",                  "dur": "4:08"},
            {"id": "vSogsGOEMGE", "title": "Faded",                    "artist": "Alan Walker",                "dur": "3:32"},
            {"id": "PT2_F-1esPk", "title": "Spectre",                  "artist": "Alan Walker",                "dur": "3:45"},
        ],
    },

    "fear": {
        "genre": "Calm & Instrumental",
        "description": "Take a breath. Let the music ease the tension 🕊️",
        "mood_emoji": "😨",
        "gradient": "linear-gradient(135deg,#0d0d0d,#1b4332,#2d6a4f)",
        "bg_class": "bg-fear",
        "tracks": [
            {"id": "lTRiuFIWV54", "title": "Nuvole Bianche",           "artist": "Ludovico Einaudi",           "dur": "5:56"},
            {"id": "czKnH25I-ME", "title": "River Flows in You",       "artist": "Yiruma",                     "dur": "3:53"},
            {"id": "4Tr0otuiQuU", "title": "Gymnopédie No.1",          "artist": "Erik Satie",                 "dur": "3:12"},
            {"id": "inpok4MKVLM", "title": "Clair de Lune",            "artist": "Debussy",                    "dur": "5:00"},
            {"id": "7maJOI3QMu0", "title": "Sleep",                    "artist": "Max Richter",                "dur": "8:06"},
            {"id": "2H_OmFAHQLA", "title": "A Thousand Years",        "artist": "Christina Perri",            "dur": "4:45"},
            {"id": "RxabLA7UQ9k", "title": "Comptine d'un autre été", "artist": "Yann Tiersen",               "dur": "2:21"},
            {"id": "tNkZsRW7h2c", "title": "Experience",               "artist": "Ludovico Einaudi",           "dur": "5:13"},
        ],
    },

    "disgust": {
        "genre": "Indie & Alternative",
        "description": "Raw, real, and refreshingly different 🎸",
        "mood_emoji": "🤢",
        "gradient": "linear-gradient(135deg,#0a0a0a,#2d1b69,#11998e)",
        "bg_class": "bg-disgust",
        "tracks": [
            {"id": "VHrLPs3_1Fs", "title": "Mr. Brightside",           "artist": "The Killers",                "dur": "3:42"},
            {"id": "d9NF2edxy-M", "title": "Seven Nation Army",        "artist": "The White Stripes",          "dur": "3:51"},
            {"id": "yKNxeF4KMsY", "title": "1901",                     "artist": "Phoenix",                    "dur": "3:32"},
            {"id": "5pidokakU4I", "title": "Take Me Out",              "artist": "Franz Ferdinand",            "dur": "3:58"},
            {"id": "u9Dg-g7t2l4", "title": "Do I Wanna Know?",        "artist": "Arctic Monkeys",             "dur": "4:32"},
            {"id": "bpOSxM0MsIk", "title": "505",                      "artist": "Arctic Monkeys",             "dur": "4:13"},
            {"id": "XFkzRNyygfk", "title": "R U Mine?",               "artist": "Arctic Monkeys",             "dur": "3:21"},
            {"id": "hGFCOxGPKkY", "title": "Sweater Weather",          "artist": "The Neighbourhood",         "dur": "4:01"},
        ],
    },
}


def get_recommendations(emotion: str, count: int = 5) -> dict:
    emotion  = emotion.lower().strip()
    catalog  = EMOTION_CATALOG.get(emotion, EMOTION_CATALOG["neutral"])
    tracks   = catalog["tracks"].copy()
    random.shuffle(tracks)
    return {
        "genre":       catalog["genre"],
        "description": catalog["description"],
        "mood_emoji":  catalog["mood_emoji"],
        "gradient":    catalog["gradient"],
        "bg_class":    catalog["bg_class"],
        "tracks":      tracks[:count],
    }

def all_emotions():
    return list(EMOTION_CATALOG.keys())
