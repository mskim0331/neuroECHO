"""Plain-language explanations of the 12 acoustic features, for the results page.

Each model feature is named "<TASK>_<feature>", e.g. "CTD_mfcc4_sma3_amean".
Edit the text here to change what the pop-up windows say.
"""

TASKS = {
    "CTD": {
        "short": "CTD",
        "name": "Picture Description (CTD)",
        "about": "free, connected speech while describing a picture",
    },
    "PFT": {
        "short": "PFT",
        "name": "Phonemic Fluency (PFT)",
        "about": "naming words that start with 'P', which draws on planning and quick word search",
    },
    "SFT": {
        "short": "SFT",
        "name": "Semantic Fluency (SFT)",
        "about": "naming animals, which draws on memory for word meanings",
    },
}

FEATURES = {
    "mfcc4_sma3_amean": {
        "label": "Voice timbre (MFCC 4)",
        "what": (
            "MFCCs describe the overall *shape* of the voice's sound, which is"
            " what makes two people sound different even when saying the same"
            " word. That shape comes from how the throat, tongue and lips are"
            " positioned. MFCC 4 captures one mid-level detail of it, averaged"
            " over the recording."
        ),
        "indicates": (
            "Shifts can reflect small changes in how precisely sounds are"
            " formed, or in voice quality. It is hard to interpret on its own;"
            " it matters most in combination with the other features."
        ),
    },
    "F2frequency_sma3nz_amean": {
        "label": "Vowel clarity (F2)",
        "what": (
            "F2 (the second formant) is a resonance of the mouth that depends"
            " mostly on where the tongue sits, front or back. Different vowels"
            " like 'ee' and 'oo' have very different F2 values. This is its"
            " average during speech."
        ),
        "indicates": (
            "When speech is less crisp, vowels drift toward a neutral 'uh'"
            " sound and F2 changes. Less precise articulation like this has been"
            " reported in research on early cognitive and motor changes."
        ),
    },
    "StddevUnvoicedSegmentLength": {
        "label": "Pause rhythm",
        "what": (
            "How much the length of *unvoiced* stretches varies. Those are moments"
            " with no voice vibration, such as pauses, breaths and sounds like"
            " 's' or 'f'. A high value means some gaps are short and others are"
            " long."
        ),
        "indicates": (
            "Pausing is one of the most studied speech markers in cognitive"
            " research. Irregular or long pauses can reflect extra effort to find"
            " the next word or idea."
        ),
    },
    "F1amplitudeLogRelF0_sma3nz_amean": {
        "label": "Voice resonance (F1 strength)",
        "what": (
            "How loud the first mouth resonance (F1) is compared with the base"
            " pitch of the voice. It reflects the balance of energy in the voice"
            " and how open the mouth is while speaking."
        ),
        "indicates": (
            "Changes can point to differences in voice quality, for example a"
            " softer, breathier or less energetic way of speaking."
        ),
    },
    "spectralFlux_sma3_amean": {
        "label": "Speech dynamics (spectral flux)",
        "what": (
            "How quickly the sound changes from one instant to the next."
            " Lively speech with fast transitions between sounds has high"
            " flux. Slow or flat speech has low flux."
        ),
        "indicates": (
            "Lower values can mean slower, more monotonous speech with fewer"
            " quick transitions, which has been linked to reduced speech"
            " fluency."
        ),
    },
}


def split_feature(col):
  """'CTD_mfcc4_sma3_amean' -> ('CTD', 'mfcc4_sma3_amean')."""
  task, _, base = col.partition("_")
  return task, base


def short_label(col):
  """Readable name for charts and buttons, e.g. 'CTD · Vowel clarity (F2)'."""
  task, base = split_feature(col)
  info = FEATURES.get(base)
  return f"{task} · {info['label']}" if info else col


def describe(col):
  """Everything the pop-up needs for one model feature."""
  task, base = split_feature(col)
  info = FEATURES.get(base, {})
  task_info = TASKS.get(task, {"name": task, "about": ""})
  return {
      "label": info.get("label", base),
      "task_name": task_info["name"],
      "task_about": task_info["about"],
      "what": info.get("what", ""),
      "indicates": info.get("indicates", ""),
      "raw_name": col,
  }
