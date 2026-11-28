"""Generate the theme's block patterns from blocks.py.

usage: python3 tools/build.py theme/hearth-wisdom
"""
import sys
from pathlib import Path
from blocks import (p, h2, scripture, defn, cards, lessons, illust, history,
                    reflection, related, disclaimer, spectrum)

theme = Path(sys.argv[1])
(theme / "patterns").mkdir(parents=True, exist_ok=True)


def pattern(slug, title, desc, body, inserter=True, block_types=None, post_types=None):
    head = ["<?php", "/**", f" * Title: {title}", f" * Slug: hearth-wisdom/{slug}",
            " * Categories: hearth-wisdom", f" * Description: {desc}"]
    if block_types:
        head.append(f" * Block Types: {block_types}")
    if post_types:
        head.append(f" * Post Types: {post_types}")
    if not inserter:
        head.append(" * Inserter: no")
    head += [" *", " * @package Hearth Wisdom", " */", "?>"]
    (theme / "patterns" / f"{slug}.php").write_text("\n".join(head) + "\n" + body + "\n", encoding="utf-8")


# ---- pattern placeholders --------------------------------------------
P_SCRIPTURE = scripture("“Scripture text goes here.”", "Book 0:0 · NIV")
P_DEFN = defn("Concept, in plain words", [("Term", "What it means, in one line"),
                                          ("Term", "What it means, in one line"),
                                          ("Term", "What it means, in one line")])
P_CARDS = cards([
    ("bad", "FIRST", "Option one", "Short +, long −", "What happens on this path.", "One-line result."),
    ("mid", "SECOND", "Option two", "Break even", "What happens on this path.", "One-line result."),
    ("good", "THIRD", "Option three", "Compounds", "What happens on this path.", "One-line result."),
])
P_LESSONS = lessons([("Lesson title", "One or two sentences."),
                     ("Lesson title", "One or two sentences."),
                     ("Lesson title", "One or two sentences.")])
P_ILLUST = illust("①", "Scene description for the illustration — replace this block with an Image block.")
P_HISTORY = history("⏳ Through the time machine", [
    "<strong>Year: What happened.</strong> Tell it as a short story.",
    "<strong>Year: What happened.</strong> Tell it as a short story."])
P_REFLECT = reflection("🕰 Questions to sit with", ["Question one?", "Question two?", "Question three?"])
P_CLOSING = scripture("“Closing verse goes here.”", "Book 0:0 · NIV", closing=True)
P_RELATED = related("📚 Keep reading", [("Article title", "#", "Published"),
                                       ("Article title", "#", "Coming soon")])

pattern("scripture", "Scripture quote", "Bible verse with reference.", P_SCRIPTURE)
pattern("definition", "Concept box", "Key terms explained in plain words.", P_DEFN)
pattern("compare-cards", "Three outcomes", "Three cards: bad / middle / good outcome.", P_CARDS)
pattern("lessons", "Lessons", "Numbered lessons, then and now.", P_LESSONS)
pattern("illustration", "Illustration slot", "Placeholder for Soon's illustration.", P_ILLUST)
pattern("history", "Time machine history", "Dark box with two historical stories.", P_HISTORY)
pattern("reflection", "Reflection questions", "Three questions to sit with.", P_REFLECT)
pattern("closing-scripture", "Closing verse", "Centered closing verse.", P_CLOSING)
pattern("related", "Keep reading", "Hand-picked related articles.", P_RELATED)
pattern("spectrum", "Spectrum", "Three-level scale: good / middle / bad, each with a short description.",
        spectrum("The spectrum — label", [("good", "Good", "Description."), ("mid", "Middle", "Description."), ("bad", "Bad", "Description.")]))
pattern("disclaimer", "Disclaimer", "Not-financial-advice and NIV notice.", disclaimer(), inserter=False)

STARTER = "\n\n".join([
    p("Open with a short story. Ask a question. Keep sentences short."),
    P_SCRIPTURE,
    h2("What does this have to do with money?"),
    p("Bridge from the verse to everyday money."),
    P_DEFN, P_ILLUST,
    h2("Three paths. Three endings."),
    P_CARDS, illust("②", "Second scene."),
    h2("What this teaching really says"),
    p("Interpretation."), scripture("“Second verse.”", "Book 0:0 · NIV"),
    h2("Lessons — then and now"),
    P_LESSONS, illust("③", "Third scene."),
    h2("Echoes through history, seen from the time machine"),
    P_HISTORY,
    h2("The question this leaves us with"),
    p("<strong>One bold question.</strong>"), p("Closing thought."),
    P_REFLECT, P_CLOSING, P_RELATED,
])
pattern("article", "Hearth Wisdom article (full structure)",
        "Complete article skeleton: story → verse → concept → cards → lessons → history → questions.",
        STARTER, block_types="core/post-content", post_types="post")

print("patterns ok")
