"""18 Office documents are ZIPs of XML. Look for veryHidden sheets (invisible even in Excel's Unhide dialog),
white-on-white cells and document properties."""
import base64
import re
import zipfile
from openpyxl import load_workbook
from common import pub, step, show, done, find_flag

x = pub("18", "quarterly.xlsx")
z = zipfile.ZipFile(x)
show("parts", z.namelist())
wbxml = z.read("xl/workbook.xml").decode()
show("sheets in workbook.xml", re.findall(r"<sheet [^>]*/>", wbxml))
core = z.read("docProps/core.xml").decode()
show("creator / lastModifiedBy / modified", re.findall(r"<(?:dc:creator|cp:lastModifiedBy|dcterms:modified)[^>]*>([^<]+)<", core))
wb = load_workbook(x)
step("Every sheet with its state; every cell of non-visible sheets")
flag = None
for ws in wb.worksheets:
    print(f"    {ws.title}: {ws.sheet_state}")
    if ws.sheet_state != "visible":
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    print(f"      {c.coordinate} = {c.value}")
                    try:
                        flag = flag or find_flag(base64.b64decode(c.value).decode())
                    except Exception:
                        pass
white = \
        [c.coordinate for row in wb["Summary"].iter_rows() for c in row if c.value and c.font and c.font.color and c.font.color.rgb in ("FFFFFFFF", "00FFFFFF")]
show("white-font cells on Summary", white)
done(flag)
