"""Retail eBook EPUB (full-distribution printer).
Takes the approved Kindle EPUB (built by kindle_build.py) and makes the retail variant. Only these change:
  - the package identifier becomes the eBook ISBN (urn:isbn:<13 digits>), also in toc.ncx;
  - the metadata gets the configured subtitle as a refined title;
  - the copyright page gets the line "eBook ISBN <isbn>" after "All rights reserved.";
  - the front cover image (retailEpub.cover) goes inside as the cover-image, with a cover page first in the spine.
Every other file is copied byte for byte. Output: <out>/eBook/<retailEpub.outputName>
    python -I -B retail_epub_build.py --config volume_config.json [--out <dir>]
Checks: well-formed XML, manifest vs files both ways, spine idrefs, every internal link and image source resolves, no remote
resources, mimetype first and stored, ISBN in the package/NCX/copyright page, the name never carries a registered mark.
(The retailer runs EPUBCheck on upload.)"""
import datetime
import html
import io
import json
import pathlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import volcfg
from PIL import Image

cfg, _ = volcfg.parse_args("Build the retail EPUB from the Kindle EPUB.")
re_ = cfg.need("retailEpub")
SRC = cfg.out(f"Kindle/{cfg['kindle']['stem']}.epub")
COVER = cfg.release_file(re_["cover"])
OUT = cfg.out("eBook") / re_["outputName"]
ISBN = re_["isbn"]
ISBN13 = ISBN.replace("-", "")
SUBTITLE = html.escape(re_["subtitle"], quote=False)
cfg.require([SRC, COVER])

zin = zipfile.ZipFile(SRC)
files = {n: zin.read(n) for n in zin.namelist()}
opf_name = "OEBPS/content.opf"
opf = files[opf_name].decode("utf-8")
old_uid = re.search(r'<dc:identifier id="bookid">([^<]+)</dc:identifier>', opf).group(1)

# package metadata
opf = opf.replace(f'<dc:identifier id="bookid">{old_uid}</dc:identifier>', f'<dc:identifier id="bookid">urn:isbn:{ISBN13}</dc:identifier>')
opf = re.sub(r"<dc:title>([^<]+)</dc:title>",
             lambda m: f'<dc:title id="t-main">{m.group(1)}</dc:title><meta refines="#t-main" property="title-type">main</meta>'
                       f'<dc:title id="t-sub">{SUBTITLE}</dc:title><meta refines="#t-sub" property="title-type">subtitle</meta>', opf, count=1)
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
opf = re.sub(r'<meta property="dcterms:modified">[^<]+</meta>', f'<meta property="dcterms:modified">{now}</meta><meta name="cover" content="cover-image"/>', opf)
opf = opf.replace('<item id="css"', '<item id="cover-image" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>'
                                    '<item id="x-cover" href="cover.xhtml" media-type="application/xhtml+xml"/><item id="css"', 1)
opf = opf.replace('<spine toc="ncx">', '<spine toc="ncx"><itemref idref="x-cover" linear="yes"/>', 1)
opf = opf.replace('<guide>', '<guide><reference type="cover" title="Cover" href="cover.xhtml"/>', 1)
files[opf_name] = opf.encode("utf-8")

ncx = files["OEBPS/toc.ncx"].decode("utf-8").replace(f'content="{old_uid}"', f'content="urn:isbn:{ISBN13}"')
files["OEBPS/toc.ncx"] = ncx.encode("utf-8")

cp = files["OEBPS/copyright.xhtml"].decode("utf-8")
anchor = "All rights reserved.</p>"
assert cp.count(anchor) == 1, "copyright anchor not found exactly once"
cp = cp.replace(anchor, anchor + f"\n<p>eBook ISBN {ISBN}</p>")
files["OEBPS/copyright.xhtml"] = cp.encode("utf-8")

wpx = re_.get("coverWidthPx", 1600)
im = Image.open(COVER).convert("RGB")          # inside the EPUB: ~3.3 MP at 1600 px wide, under the 4 MP cap some readers apply
im = im.resize((wpx, round(im.height * wpx / im.width)), Image.LANCZOS)
buf = io.BytesIO()
im.save(buf, "JPEG", quality=90, optimize=True)
files["OEBPS/images/cover.jpg"] = buf.getvalue()
alt = re_["coverAlt"].replace("&", "&amp;").replace('"', "&quot;")
files["OEBPS/cover.xhtml"] = (f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en-US" xml:lang="en-US">
<head><meta charset="utf-8"/><title>Cover</title>
<style>html,body{{margin:0;padding:0;height:100%;}} div.cover{{text-align:center;height:100%;}} div.cover img{{max-width:100%;max-height:100%;height:auto;}}</style></head>
<body epub:type="cover"><div class="cover"><img src="images/cover.jpg" alt="{alt}"/></div></body>
</html>
""").encode("utf-8")

# write: mimetype first, stored
order = ["mimetype"] + [n for n in files if n != "mimetype"]
OUT.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(OUT, "w") as z:
    z.writestr(zipfile.ZipInfo("mimetype"), files["mimetype"], compress_type=zipfile.ZIP_STORED)
    for n in order[1:]:
        z.writestr(n, files[n], compress_type=zipfile.ZIP_DEFLATED)

# ---- checks on the written file
probs = []
z = zipfile.ZipFile(OUT)
names = z.namelist()
if names[0] != "mimetype" or z.getinfo("mimetype").compress_type != zipfile.ZIP_STORED or z.read("mimetype") != b"application/epub+zip":
    probs.append("mimetype not first/stored/correct")
for n in names:
    if n.endswith((".xhtml", ".opf", ".ncx", ".xml")):
        try:
            ET.fromstring(z.read(n))
        except ET.ParseError as e:
            probs.append(f"not well-formed: {n}: {e}")
popf = z.read(opf_name).decode("utf-8")
manifest = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', popf))
mfiles = {"OEBPS/" + h for h in manifest.values()}
zfiles = {n for n in names if n.startswith("OEBPS/")} - {opf_name}
if mfiles - zfiles:
    probs.append(f"in manifest, missing from zip: {sorted(mfiles - zfiles)}")
if zfiles - mfiles:
    probs.append(f"in zip, missing from manifest: {sorted(zfiles - mfiles)}")
for idref in re.findall(r'<itemref idref="([^"]+)"', popf):
    if idref not in manifest:
        probs.append(f"spine idref {idref} not in manifest")
ids = {}
for n in names:
    if n.endswith(".xhtml"):
        ids[n[6:]] = set(re.findall(r'\sid="([^"]+)"', z.read(n).decode("utf-8")))
broken = 0
for n in names:
    if not n.endswith((".xhtml", ".ncx")):
        continue
    t = z.read(n).decode("utf-8")
    if re.search(r'<(img|link|script)[^>]+(src|href)="https?://', t):
        probs.append(f"remote resource in {n}")
    for attr, ref in re.findall(r'\s(href|src)="([^"#][^"]*|#[^"]*)"', t):
        if ref.startswith(("http://", "https://", "mailto:")):
            continue
        f, _, frag = ref.partition("#")
        f = f or n[6:]
        if ("OEBPS/" + f) not in names:
            broken += 1
            probs.append(f"{n}: missing file {ref}")
        elif frag and f.endswith(".xhtml") and frag not in ids.get(f, set()):
            broken += 1
            probs.append(f"{n}: missing anchor {ref}")
if f"urn:isbn:{ISBN13}" not in popf or f"urn:isbn:{ISBN13}" not in z.read("OEBPS/toc.ncx").decode():
    probs.append("ISBN identifier missing from OPF or NCX")
if ISBN not in z.read("OEBPS/copyright.xhtml").decode():
    probs.append("ISBN missing from copyright page")
allx = " ".join(z.read(n).decode("utf-8") for n in names if n.endswith(".xhtml"))
if re.search(cfg["book"]["noRegisteredMarkPattern"], allx):
    probs.append("the title carries a registered mark")
rep = {"file": OUT.name, "MB": round(OUT.stat().st_size / 1e6, 1), "entries": len(names), "spine": len(re.findall("<itemref", popf)),
       "brokenLinks": broken, "problems": probs[:30]}
(OUT.parent / f"{OUT.stem}_BuildReport.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(rep, ensure_ascii=False))
