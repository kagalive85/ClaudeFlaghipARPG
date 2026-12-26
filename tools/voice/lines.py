"""Reads the .tale scripts. Shared by every voice tool."""
import re, glob, os, hashlib
STORY = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "story"))
LINE = re.compile(r"([a-z_0-9]+)(?: \[(\w+)\])?(?: \{([^}]*)\})?: (.+)$")
SOFT = {"soft", "grief", "weary"}
STRONG = {"angry", "urgent", "grand", "fear", "cold"}


def spoken(t): return t.replace("*", "").strip()


def line_id(who, text): return hashlib.sha1((who + "|" + spoken(text)).encode()).hexdigest()[:10]


def style(tone): return "soft" if tone in SOFT else "strong" if tone in STRONG else "base"


def all_lines():
    seen, out = set(), []
    for f in sorted(glob.glob(os.path.join(STORY, "*.tale"))):
        node = ""
        for l in open(f, encoding="utf8"):
            l = l.rstrip("\n"); m = re.match(r"=== (\S+)", l)
            if m: node = m[1]; continue
            if not l.strip() or l[0] in "#@*-": continue
            m = LINE.match(l)
            if not m: continue
            i = line_id(m[1], m[4])
            if i in seen: continue
            seen.add(i); out.append(dict(id=i, who=m[1], tone=m[2] or "", style=style(m[2]), text=spoken(m[4]), node=node, file=os.path.basename(f)))
    return out


if __name__ == "__main__":
    L = all_lines(); print(len(L), "unique lines", sum(len(x["text"].split()) for x in L), "words")
