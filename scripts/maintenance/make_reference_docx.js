// Builds meta/reference.docx: the style sheet + page setup that pandoc applies to every
// generated handbook (headings, code blocks, tables, callouts, header, page-number footer).
// Usage: node meta/make_reference_docx.js "<header text>" out.docx
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Header, Footer, AlignmentType,
        PageNumber, BorderStyle, ShadingType } = require("docx");

const headerText = process.argv[2] || "CTF Team Knowledge";
const out = process.argv[3] || "meta/reference.docx";
const FONT = "Calibri", MONO = "Consolas", ACCENT = "1F3864";

const heading = (size, color, before, after) => ({
  run: { font: FONT, size, bold: true, color },
  paragraph: { spacing: { before, after }, keepNext: true, keepLines: true },
});

const doc = new Document({
  creator: "CTF Team", title: headerText,
  styles: {
    default: {
      document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { after: 100, line: 276 } } },
      title: { run: { font: FONT, size: 56, bold: true, color: ACCENT }, paragraph: { spacing: { before: 0, after: 200 } } },
      heading1: heading(36, ACCENT, 360, 160),
      heading2: heading(28, "2E5597", 280, 120),
      heading3: heading(24, "2E5597", 220, 80),
      heading4: heading(22, "404040", 180, 60),
    },
    paragraphStyles: [
      { id: "SourceCode", name: "Source Code", basedOn: "Normal", quickFormat: true,
        run: { font: MONO, size: 17 },
        paragraph: { spacing: { before: 0, after: 0, line: 240 },
          shading: { type: ShadingType.CLEAR, fill: "F3F4F6", color: "auto" },
          border: { left: { style: BorderStyle.SINGLE, size: 12, color: "9CA3AF", space: 6 } } } },
      { id: "BlockText", name: "Block Text", basedOn: "Normal", quickFormat: true,
        run: { size: 21, color: "1F2937" },
        paragraph: { indent: { left: 360, right: 360 }, spacing: { before: 120, after: 120 },
          shading: { type: ShadingType.CLEAR, fill: "FFF7E6", color: "auto" },
          border: { left: { style: BorderStyle.SINGLE, size: 18, color: "F59E0B", space: 8 } } } },
      { id: "Compact", name: "Compact", basedOn: "Normal", paragraph: { spacing: { before: 0, after: 40 } } },
      { id: "FirstParagraph", name: "First Paragraph", basedOn: "Normal" },
      { id: "BodyText", name: "Body Text", basedOn: "Normal" },
      { id: "Subtitle", name: "Subtitle", basedOn: "Normal", run: { size: 30, color: "4B5563" },
        paragraph: { spacing: { after: 200 } } },
    ],
    characterStyles: [
      { id: "VerbatimChar", name: "Verbatim Char", run: { font: MONO, size: 19, color: "9F1239" } },
      { id: "Hyperlink", name: "Hyperlink", run: { color: "1D4ED8", underline: {} } },
    ],
  },
  sections: [{
    properties: { page: { margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },  // 2 cm, A4
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "D1D5DB", space: 4 } },
      children: [new TextRun({ text: headerText, size: 16, color: "6B7280" })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: ["Page ", PageNumber.CURRENT, " of ", PageNumber.TOTAL_PAGES], size: 16, color: "6B7280" })] })] }) },
    children: [new Paragraph("reference")],
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log("wrote", out); });
