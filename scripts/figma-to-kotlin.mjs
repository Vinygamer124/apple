// Chuyển dữ liệu Figma thành figma/tokens.json và FigmaTokens.kt
import fs from "node:fs";

const file = JSON.parse(fs.readFileSync("figma/raw/file.json", "utf8"));
const varsPath = "figma/raw/variables.json";
const vars = fs.existsSync(varsPath) ? JSON.parse(fs.readFileSync(varsPath, "utf8")) : null;

const colors = {};   // name -> "#AARRGGBB"
const floats = {};   // name -> number
const typography = {}; // name -> {...}
const radii = new Set();

const camel = (s) => {
  const parts = s.replace(/[^A-Za-z0-9]+/g, " ").trim().split(" ").filter(Boolean);
  let out = parts.map((p, i) => (i ? p[0].toUpperCase() + p.slice(1) : p[0].toLowerCase() + p.slice(1))).join("");
  if (!out) out = "token";
  return /^\d/.test(out) ? "t" + out : out;
};
const hex = ({ r, g, b, a = 1 }) => {
  const h = (v) => Math.round(v * 255).toString(16).padStart(2, "0").toUpperCase();
  return "#" + h(a) + h(r) + h(g) + h(b);
};

// 1) Variables (nếu có)
if (vars?.meta) {
  const { variables = {}, variableCollections = {} } = vars.meta;
  for (const v of Object.values(variables)) {
    const col = variableCollections[v.variableCollectionId];
    if (!col) continue;
    const multi = col.modes.length > 1;
    for (const m of col.modes) {
      const val = v.valuesByMode?.[m.modeId];
      if (val == null || typeof val === "object" && val.type === "VARIABLE_ALIAS") continue;
      const name = camel(v.name + (multi ? " " + m.name : ""));
      if (v.resolvedType === "COLOR") colors[name] = hex(val);
      else if (v.resolvedType === "FLOAT") floats[name] = val;
    }
  }
}

// 2) Styles (Fill / Text) từ cây node
const styleMap = file.styles || {};
(function walk(n) {
  const st = n.styles;
  if (st?.fill && styleMap[st.fill] && n.fills?.[0]?.type === "SOLID") {
    const f = n.fills[0];
    colors[camel(styleMap[st.fill].name)] = hex({ ...f.color, a: f.opacity ?? f.color.a ?? 1 });
  }
  if (st?.text && styleMap[st.text] && n.style) {
    const s = n.style;
    typography[camel(styleMap[st.text].name)] = {
      fontSize: s.fontSize,
      fontWeight: s.fontWeight,
      letterSpacing: +(s.letterSpacing || 0).toFixed(3),
      lineHeight: s.lineHeightPx ? +s.lineHeightPx.toFixed(2) : null,
    };
  }
  if (typeof n.cornerRadius === "number" && n.cornerRadius > 0) radii.add(n.cornerRadius);
  (n.children || []).forEach(walk);
})(file.document);

const out = { source: file.name, lastModified: file.lastModified, colors, floats, typography, radii: [...radii].sort((a, b) => a - b) };
fs.writeFileSync("figma/tokens.json", JSON.stringify(out, null, 2));

// 3) Kotlin
const kc = (h) => `Color(0x${h.slice(1)})`;
const L = [];
L.push("// FILE TỰ SINH bởi scripts/figma-to-kotlin.mjs — đừng sửa tay.");
L.push(`// Nguồn Figma: ${file.name} (${file.lastModified})`);
L.push("package com.iosui.generated", "");
L.push("import androidx.compose.ui.graphics.Color");
L.push("import androidx.compose.ui.text.TextStyle");
L.push("import androidx.compose.ui.text.font.FontWeight");
L.push("import androidx.compose.ui.unit.sp", "");
L.push("object FigmaTokens {");
L.push("    val colors: Map<String, Color> = mapOf(");
for (const [k, v] of Object.entries(colors)) L.push(`        "${k}" to ${kc(v)},`);
L.push("    )", "");
L.push("    val floats: Map<String, Float> = mapOf(");
for (const [k, v] of Object.entries(floats)) L.push(`        "${k}" to ${v}f,`);
L.push("    )", "");
L.push("    val radii: List<Float> = listOf(" + out.radii.map((r) => r + "f").join(", ") + ")", "");
L.push("    val typography: Map<String, TextStyle> = mapOf(");
for (const [k, t] of Object.entries(typography)) {
  const lh = t.lineHeight ? `, lineHeight = ${t.lineHeight}.sp` : "";
  L.push(`        "${k}" to TextStyle(fontSize = ${t.fontSize}.sp, fontWeight = FontWeight(${Math.round(t.fontWeight || 400)}), letterSpacing = ${t.letterSpacing}.sp${lh}),`);
}
L.push("    )", "");
L.push("    fun color(name: String, fallback: Color): Color = colors[name] ?: fallback");
L.push("    fun text(name: String, fallback: TextStyle): TextStyle = typography[name] ?: fallback");
L.push("}", "");
fs.mkdirSync("ios-ui/src/main/kotlin/com/iosui/generated", { recursive: true });
fs.writeFileSync("ios-ui/src/main/kotlin/com/iosui/generated/FigmaTokens.kt", L.join("\n"));
console.log(`Tokens: ${Object.keys(colors).length} màu, ${Object.keys(floats).length} số, ${Object.keys(typography).length} kiểu chữ, ${out.radii.length} bo góc`);
