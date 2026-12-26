"""The words each reference clip says."""
import json, os
V = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voices.json")))
TONE = {"soft": ("It's all right. You don't have to say anything. Just sit here with me for a while, and listen to the rain. There's nowhere else that either of us needs to be.", " Speaking very softly, slowly and tenderly, close to tears, almost whispering."),
        "strong": ("No. Don't you turn away from me! You knew. All this time you knew, and you stood there and said nothing! How could you stand there, and say nothing at all?", " Speaking with fierce, raw intensity, voice raised in anger and pain.")}


def text(who, tone): return V[who]["ref"] if tone == "base" else TONE[tone][0]
