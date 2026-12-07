"""Plain text of an IDML's stories, in designmap order (for comparing Kindle back matter with print, which is the source).
Run: python -I idml_text.py <file.idml> [more.idml ...]   (prints one paragraph per line)"""
import re, sys, zipfile, html

sys.stdout.reconfigure(encoding="utf-8")


def idml_paragraphs(path):
    z = zipfile.ZipFile(path)
    dm = z.read("designmap.xml").decode("utf-8")
    stories = re.findall(r'<idPkg:Story src="([^"]+)"', dm)
    out = []
    for s in stories:
        x = z.read(s).decode("utf-8")
        for para in re.findall(r"<ParagraphStyleRange[^>]*>(.*?)</ParagraphStyleRange>", x, re.S):
            t = "".join(re.findall(r"<Content>(.*?)</Content>|<Br\s*/>", para, re.S) and
                        [m.group(1) if m.group(1) is not None else "\n" for m in re.finditer(r"<Content>(.*?)</Content>|(<Br\s*/>)", para, re.S)])
            for line in html.unescape(t).split("\n"):
                if line.strip():
                    out.append(line.strip())
    return out


if __name__ == "__main__":
    for f in sys.argv[1:]:
        for line in idml_paragraphs(f):
            print(line)
