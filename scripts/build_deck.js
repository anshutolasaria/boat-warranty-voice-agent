const pptxgen = require("pptxgenjs");

const THEME = {
  name: "Warranty Voice",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "141A2E", lt1: "FFFFFF", dk2: "1E2761", lt2: "EEF1FA",
    accent1: "1E2761", accent2: "3D5A99", accent3: "F2A541",
    accent4: "2E9E63", accent5: "C0392B", accent6: "667085",
    hlink: "3D5A99", folHlink: "667085",
  },
};
const NAVY="1E2761", MID="3D5A99", AMBER="F2A541", GREEN="2E9E63",
      RED="C0392B", GREY="667085", PALE="EEF1FA", INK="141A2E", WHITE="FFFFFF";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.3 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Anshu Tolasaria";
pres.title  = "Riya - voice agent for warranty replacements";

const FOOT = "Anshu Tolasaria · Section A · Independent student case study · mock data · not affiliated with or endorsed by boAt";

pres.defineSlideMaster({
  title: "TITLE_DARK", background: { color: NAVY },
  objects: [
    { text: { text: "", options: { placeholder: "title", x:0.9, y:1.95, w:11.5, h:1.25,
      fontSize:44, bold:true, color:WHITE, valign:"bottom" } } },
    { text: { text: "", options: { placeholder: "sub", x:0.9, y:3.32, w:11.5, h:0.85,
      fontSize:20, color:"C7D0E8" } } },
    { text: { text: "", options: { placeholder: "who", x:0.9, y:4.35, w:11.5, h:0.5,
      fontSize:17, bold:true, color:AMBER } } },
  ],
});

pres.defineSlideMaster({
  title: "CONTENT", background: { color: WHITE },
  objects: [
    { text: { text: "", options: { placeholder: "title", x:0.6, y:0.42, w:12.1, h:0.8,
      fontSize:32, bold:true, color:NAVY, valign:"middle" } } },
    { text: { text: FOOT, options: { x:0.6, y:6.95, w:11.1, h:0.32, fontSize:9,
      color:GREY, isTextBox:true, margin:0 } } },
  ],
  slideNumber: { x:12.45, y:6.95, w:0.5, h:0.32, fontSize:10, color:GREY, align:"right" },
});

pres.defineSlideMaster({
  title: "CONTENT_DARK", background: { color: NAVY },
  objects: [
    { text: { text: "", options: { placeholder: "title", x:0.6, y:0.42, w:12.1, h:0.8,
      fontSize:32, bold:true, color:WHITE, valign:"middle" } } },
    { text: { text: FOOT, options: { x:0.6, y:6.95, w:11.1, h:0.32, fontSize:9,
      color:"8E9BC0", isTextBox:true, margin:0 } } },
  ],
  slideNumber: { x:12.45, y:6.95, w:0.5, h:0.32, fontSize:10, color:"8E9BC0", align:"right" },
});

const sh = () => ({ type:"outer", color:"1E2761", blur:8, offset:1, angle:90, opacity:0.10 });
// card
function card(s, x, y, w, h, fill) {
  s.addShape(pres.ShapeType.roundRect, { x, y, w, h, rectRadius:0.06,
    fill:{ color: fill || PALE }, line:{ color: fill ? fill : "DCE3F5", width:0.75 },
    shadow: sh(), objectName:`card-${x}-${y}` });
}
// number in a circle
function numDot(s, x, y, n, color) {
  s.addShape(pres.ShapeType.ellipse, { x, y, w:0.42, h:0.42, fill:{ color: color||NAVY },
    objectName:`dot-${n}` });
  s.addText(String(n), { x, y, w:0.42, h:0.42, fontSize:14, bold:true, color:WHITE,
    align:"center", valign:"middle", isTextBox:true, margin:0 });
}
function src(s, text, y) {
  s.addText(text, { x:0.6, y:y, w:12.1, h:0.3, fontSize:9, italic:true, color:GREY,
    isTextBox:true, margin:0 });
}

/* ---------- 1 TITLE ---------- */
pres.addSection({ title: "Open" });
let s = pres.addSlide({ masterName:"TITLE_DARK", sectionTitle:"Open" });
s.addText("Riya", { placeholder:"title", color:WHITE });
s.addText("A voice agent that books warranty replacements, end to end",
  { placeholder:"sub", color:"C7D0E8" });
s.addText("Anshu Tolasaria  ·  Section A", { placeholder:"who", color:AMBER });
s.addShape(pres.ShapeType.roundRect, { x:0.9, y:5.45, w:6.2, h:0.95, rectRadius:0.06,
  fill:{ color:"161F4D" }, line:{ color:"2E3A६8".replace("६","6"), width:0.75 }, objectName:"disc" });
s.addText("Independent student case study. All customer and order data is mock data from a class sandbox. Not affiliated with, authorised by or endorsed by boAt or Imagine Marketing.",
  { x:1.1, y:5.55, w:5.8, h:0.75, fontSize:9.5, color:"A9B5D6", isTextBox:true, margin:0 });
s.addText("Inbound · English · 6 live API tools",
  { x:7.6, y:5.45, w:4.8, h:0.95, fontSize:13, color:"C7D0E8", align:"right",
    valign:"middle", isTextBox:true, margin:0 });
s.addNotes("Riya is an inbound voice agent for boAt warranty replacements. Built on Bolna against a class sandbox API. Everything shown is mock data.");

/* ---------- 2 PROBLEM ---------- */
pres.addSection({ title: "The case" });
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"The case" });
s.addText("Every dead earbud becomes a phone call", { placeholder:"title" });
const prob = [
  ["Who calls", "A customer inside warranty whose product has failed — no sound, won't charge, won't pair."],
  ["Why they call", "Four things must happen in order: verify who they are, check the fault is covered, find a pickup slot for their pincode, and book it. Today only a human can do that."],
  ["When they call", "Evenings and weekends, when the support desk is thinnest."],
];
let yy = 1.45;
prob.forEach(([h, b], i) => {
  numDot(s, 0.6, yy, i+1);
  s.addText(h, { x:1.2, y:yy-0.03, w:6.4, h:0.32, fontSize:15, bold:true, color:NAVY,
    isTextBox:true, margin:0 });
  s.addText(b, { x:1.2, y:yy+0.3, w:6.4, h:0.8, fontSize:13, color:INK,
    isTextBox:true, margin:0 });
  yy += 1.35;
});
const stats = [
  ["34 million", "boAt units sold in FY25", "Secondary reports on the\nImagine Marketing DRHP", MID],
  ["~85,000", "warranty calls a month", "ESTIMATE — 34M × 3% contact\nrate ÷ 12. Assumption, not data.", AMBER],
  ["₹46.50", "cost of one human call", "ESTIMATE — 5 min × ₹9.30/min\nIndian BPO worked example", RED],
];
stats.forEach(([big, lab, note, col], i) => {
  const x = 8.0, y = 1.45 + i*1.72;
  card(s, x, y, 4.7, 1.5, WHITE);
  s.addText(big, { x:x+0.25, y:y+0.12, w:2.1, h:0.52, fontSize:26, bold:true, color:col,
    isTextBox:true, margin:0 });
  s.addText(lab, { x:x+0.25, y:y+0.63, w:4.2, h:0.26, fontSize:12, bold:true, color:INK,
    isTextBox:true, margin:0 });
  s.addText(note, { x:x+0.25, y:y+0.9, w:4.2, h:0.5, fontSize:9, color:GREY,
    isTextBox:true, margin:0 });
});
src(s, "Sources: Outlook Business and newboard on the Imagine Marketing DRHP (FY25 revenue ₹3,070 cr, ~34M units). BPO rate from Indian voice-BPO vendor pricing, ₹4–25/active minute. Contact rate and handle time are my assumptions — boAt publishes no support-call figures.", 6.5);
s.addNotes("The 85,000 is an estimate built on an assumed 3% contact rate. boAt does not publish call volumes. Say so out loud.");

/* ---------- 3 WHY NOW ---------- */
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"The case" });
s.addText("What the agent does instead of a person", { placeholder:"title" });
const caps = [
  ["Verifies the caller", "Phone plus pincode, checked against the order system. Wrong pincode and it shares nothing."],
  ["Checks the cover", "Maps what the caller says — \"no sound\", \"got wet\" — to an issue code and asks the warranty service."],
  ["Finds a pickup slot", "Reads real slots for that pincode. Handles \"we don't collect there\"."],
  ["Books it — after a yes", "Reads back order, fault, date and slot, then stops. Nothing is created until the caller says yes."],
  ["Knows when to stop", "Damaged, wrong item, refund, anger or \"get me a person\" leave the script and raise a ticket."],
];
caps.forEach(([h, b], i) => {
  const col = i % 2, row = (i - col) / 2;
  const x = 0.6 + col*6.25, y = 1.4 + row*1.32;
  numDot(s, x, y, i+1, i===3 ? GREEN : NAVY);
  s.addText(h, { x:x+0.6, y:y-0.04, w:5.5, h:0.3, fontSize:14.5, bold:true, color:NAVY,
    isTextBox:true, margin:0 });
  s.addText(b, { x:x+0.6, y:y+0.28, w:5.5, h:0.75, fontSize:12, color:INK,
    isTextBox:true, margin:0 });
});
card(s, 6.85, 4.05, 5.85, 1.95, PALE);
s.addText("Why this is possible now", { x:7.1, y:4.2, w:5.3, h:0.3, fontSize:14.5,
  bold:true, color:NAVY, isTextBox:true, margin:0 });
s.addText([
  { text:"Indian-accent English voices are production grade. A Hindi voice is configured on the same persona but is switched off and unheard, so it is not claimed here.", options:{ bullet:true, breakLine:true } },
  { text:"The whole job is six REST calls. No new backend is needed.", options:{ bullet:true, breakLine:true } },
  { text:"Platform cost is $0.06 a minute, measured on this agent — not a quote.", options:{ bullet:true } },
], { x:7.1, y:4.55, w:5.35, h:1.35, fontSize:11.5, color:INK, isTextBox:true, margin:0,
     paraSpaceAfter:5 });
s.addNotes("Point out the fourth item — the consent gate — as the thing that makes it safe to let a machine do this at all.");

/* ---------- 4 DEMO ---------- */
pres.addSection({ title: "The build" });
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"The build" });
s.addText("Call it yourself", { placeholder:"title" });
card(s, 0.6, 1.45, 7.4, 1.5, NAVY);
s.addText("Web call — works in any browser", { x:0.9, y:1.6, w:6.8, h:0.3, fontSize:12,
  color:"A9B5D6", isTextBox:true, margin:0 });
s.addText("anshutolasaria.github.io/boat-warranty-voice-agent",
  { x:0.9, y:1.92, w:6.9, h:0.45, fontSize:17, bold:true, color:WHITE, isTextBox:true,
    margin:0, hyperlink:{ url:"https://anshutolasaria.github.io/boat-warranty-voice-agent/" } });
s.addText("Click \"Talk to Riya\" and allow the microphone.", { x:0.9, y:2.42, w:6.8, h:0.3,
  fontSize:11, color:"C7D0E8", isTextBox:true, margin:0 });
card(s, 8.3, 1.45, 4.4, 1.5, WHITE);
s.addText("Agent ID", { x:8.55, y:1.6, w:3.9, h:0.28, fontSize:11, bold:true, color:GREY,
  isTextBox:true, margin:0 });
s.addText("1388689b-13a9-4771-\na632-06a46517cfad", { x:8.55, y:1.9, w:3.9, h:0.65,
  fontSize:12, color:INK, fontFace:"Courier New", isTextBox:true, margin:0 });
s.addText("Try this identity", { x:0.6, y:3.25, w:5.0, h:0.32, fontSize:14.5, bold:true,
  color:NAVY, isTextBox:true, margin:0 });
card(s, 0.6, 3.65, 7.4, 1.75, PALE);
s.addText([
  { text:"Phone  ", options:{ bold:true } }, { text:"9200000301", options:{ fontFace:"Courier New" } },
  { text:"     Pincode  ", options:{ bold:true } }, { text:"560102", options:{ fontFace:"Courier New", breakLine:true } },
  { text:"Say: \"The Airdopes, there's no sound at all.\"", options:{ breakLine:true } },
  { text:"Pick a pickup slot, then say yes when she reads it back.", options:{} },
], { x:0.9, y:3.85, w:6.9, h:1.4, fontSize:13, color:INK, isTextBox:true, margin:0,
     paraSpaceAfter:6 });
s.addText("Speak the digits one at a time. She reads IDs back character by character — that is deliberate.",
  { x:0.9, y:5.0, w:6.9, h:0.3, fontSize:10, italic:true, color:GREY, isTextBox:true, margin:0 });
card(s, 8.3, 3.25, 4.4, 2.15, "FDF4E3");
s.addText("60-second recording", { x:8.55, y:3.42, w:3.9, h:0.3, fontSize:13, bold:true,
  color:"9A6B12", isTextBox:true, margin:0 });
s.addText("NOT YET RECORDED", { x:8.55, y:3.75, w:3.9, h:0.35, fontSize:15, bold:true,
  color:AMBER, isTextBox:true, margin:0 });
s.addText("The agent is live and answering. No voice call has been made or recorded yet, so there is nothing to play here honestly. The link above is the live demo.",
  { x:8.55, y:4.15, w:3.9, h:1.1, fontSize:10.5, color:"6B5520", isTextBox:true, margin:0 });
s.addNotes("If the recording still isn't made at presentation time, do the demo live off the link rather than claiming a recording exists.");

/* ---------- 5 CALL FLOW ---------- */
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"The build" });
s.addText("One happy path, and the three ways it bends", { placeholder:"title" });
const steps = ["Verify\ncaller", "Check\nwarranty", "Offer\nslots", "Read back\n+ wait", "Book\nreplacement"];
steps.forEach((t, i) => {
  const x = 0.6 + i*2.44;
  s.addShape(pres.ShapeType.roundRect, { x, y:1.5, w:2.1, h:0.95, rectRadius:0.08,
    fill:{ color: i===3 ? GREEN : NAVY }, shadow: sh(), objectName:`step${i}` });
  s.addText(t, { x, y:1.5, w:2.1, h:0.95, fontSize:12.5, bold:true, color:WHITE,
    align:"center", valign:"middle", isTextBox:true, margin:0 });
  if (i < 4) s.addShape(pres.ShapeType.rightArrow, { x:x+2.14, y:1.86, w:0.26, h:0.22,
    fill:{ color:"B9C4E0" }, objectName:`arr${i}` });
});
s.addText("the gate: nothing is created before a spoken yes",
  { x:6.55, y:2.56, w:4.3, h:0.28, fontSize:9.5, italic:true, bold:true, color:GREEN,
    align:"center", isTextBox:true, margin:0 });
const edges = [
  ["Warranty expired or not covered", "Says so, quotes the date or the reason, offers a ticket.\nBooks nothing.", RED],
  ["No pickup at that pincode", "Warranty is fine, but the courier doesn't go there.\nRaises a ticket instead.", AMBER],
  ["Handoff — damaged, wrong item,\nrefund, anger, \"get me a person\"", "Leaves the script. Ticket, number read slowly,\ncallback promised. Insist and the call ends cleanly.", MID],
];
edges.forEach(([h, b, col], i) => {
  const x = 0.6 + i*4.13;
  card(s, x, 3.5, 3.85, 2.15, WHITE);
  s.addShape(pres.ShapeType.ellipse, { x:x+0.22, y:3.7, w:0.3, h:0.3, fill:{ color:col },
    objectName:`edot${i}` });
  s.addText(h, { x:x+0.62, y:3.65, w:3.0, h:0.62, fontSize:12, bold:true, color:col,
    isTextBox:true, margin:0 });
  s.addText(b, { x:x+0.25, y:4.38, w:3.4, h:1.1, fontSize:11, color:INK, isTextBox:true, margin:0 });
});
src(s, "Full diagram, including the tool called at each step and every error branch: docs/call-flow.md in the repository.", 5.95);
s.addNotes("The green box is the one that matters. Four steps, and the fourth is a full stop.");

/* ---------- 6 UNDER THE HOOD ---------- */
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"The build" });
s.addText("Under the hood", { placeholder:"title" });
const hood = [
  ["Speech in", "Deepgram", "nova-3 for English.\nHindi would need nova-2;\nnova-3 doesn't carry it."],
  ["Thinking", "OpenAI", "gpt-5.4-mini, 300 token cap.\nShort turns keep latency down."],
  ["Speech out", "Azure", "en-IN-AnanyaNeural and\nhi-IN-AnanyaNeural — one\npersona, two languages."],
  ["Tools", "6 REST calls", "verify · warranty · slots ·\nbook · order status · ticket.\nAll typed, all whitelisted."],
  ["Backend", "Class sandbox", "Bearer auth. 45 calls tested\nacross every status code\nbefore the agent was built."],
  ["Handoff", "Ticket, not transfer", "Raises a ticket, promises a\ncallback, ends the call\ncleanly if pressed."],
];
hood.forEach(([lab, name, body], i) => {
  const col = i % 3, row = (i - col) / 3;
  const x = 0.6 + col*4.13, y = 1.42 + row*2.28;
  card(s, x, y, 3.85, 2.05, WHITE);
  s.addText(lab, { x:x+0.25, y:y+0.15, w:3.4, h:0.26, fontSize:10.5, bold:true,
    color:GREY, isTextBox:true, margin:0 });
  s.addText(name, { x:x+0.25, y:y+0.42, w:3.4, h:0.38, fontSize:17, bold:true,
    color:NAVY, isTextBox:true, margin:0 });
  s.addText(body, { x:x+0.25, y:y+0.85, w:3.4, h:1.05, fontSize:11, color:INK,
    isTextBox:true, margin:0 });
});
card(s, 0.6, 6.0, 12.1, 0.72, PALE);
s.addText([
  { text:"$0.06 ", options:{ bold:true, fontSize:16, color:NAVY } },
  { text:"per minute, measured on this agent in the Bolna dashboard — not a vendor quote. ", options:{ fontSize:12, color:INK } },
  { text:"Hindi is built but switched off: nobody has heard it, so it is not counted as working.", options:{ fontSize:12, italic:true, color:GREY } },
], { x:0.9, y:6.12, w:11.5, h:0.5, isTextBox:true, margin:0, valign:"middle" });
s.addNotes("Every component choice is written up with its reason in docs/stack-choice.md, including the Sarvam voice that was tried and abandoned.");

/* ---------- 7 PROOF ---------- */
pres.addSection({ title: "Evidence" });
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Evidence" });
s.addText("What has actually been tested", { placeholder:"title" });
[["16", "scenarios run", "every row of the test plan,\nhandoff split into five", NAVY],
 ["16", "passed", "after fixes — each failure\nis logged with its fix", GREEN],
 ["7", "prompt fixes", "each one came from a real\nfailing test, then retested", MID]].forEach(([b,l,n,c], i) => {
  const x = 0.6 + i*2.72;
  card(s, x, 1.42, 2.5, 1.62, WHITE);
  s.addText(b, { x:x+0.2, y:1.5, w:2.1, h:0.6, fontSize:34, bold:true, color:c,
    isTextBox:true, margin:0 });
  s.addText(l, { x:x+0.2, y:2.08, w:2.1, h:0.26, fontSize:12, bold:true, color:INK,
    isTextBox:true, margin:0 });
  s.addText(n, { x:x+0.2, y:2.34, w:2.15, h:0.6, fontSize:9, color:GREY,
    isTextBox:true, margin:0 });
});
card(s, 8.8, 1.42, 3.9, 1.62, "FDF4E3");
s.addText("Latency", { x:9.05, y:1.52, w:3.4, h:0.26, fontSize:11, bold:true,
  color:"9A6B12", isTextBox:true, margin:0 });
s.addText("595 ms median", { x:9.05, y:1.8, w:3.4, h:0.42, fontSize:19, bold:true,
  color:GREEN, isTextBox:true, margin:0 });
s.addText("19 turns across 3 real voice calls. Worst 6.4 s \u2014 every turn over 2 s is one waiting on the warranty sandbox, which is the demo API, not the agent.",
  { x:9.05, y:2.22, w:3.45, h:0.75, fontSize:9.5, color:"6B5520", isTextBox:true, margin:0 });
const rows = [
  [{ text:"Scenario", options:{ bold:true } }, { text:"What had to happen", options:{ bold:true } }, { text:"Result", options:{ bold:true } }],
  ["Happy path", "Four tools in order, booked only after a spoken yes", "PASS"],
  ["Wrong pincode", "Refuses and reveals nothing — not even the order count", "PASS"],
  ["Unknown phone / expired / not covered", "Says so plainly, books nothing, offers a ticket", "PASS"],
  ["Replacement already open", "Reads the existing RPL number, creates no second one", "PASS"],
  ["No pickup at pincode / slot taken", "Re-offers or tickets, never invents a slot", "PASS"],
  ["No clear yes", "Creates nothing at all", "PASS"],
  ["Handoff × 5 reasons", "Correct reason code on every one, proven from the logs", "PASS"],
  ["Slow tool (4.5 s) / server error", "Waits, retries once, then offers a callback", "PASS"],
  ["Full voice call, end to end", "Spoken digits, four tools, booked on a yes, agent hung up", "PASS (voice)"],
];
s.addTable(rows, { x:0.6, y:3.3, w:12.1, colW:[3.5, 6.4, 2.2], fontSize:10.5,
  color:INK, border:{ type:"solid", color:"DCE3F5", pt:0.5 },
  fill:{ color:WHITE }, rowH:0.26, valign:"middle",
  autoPage:false });
src(s, "All logged in docs/test-log.md with tool parameters pulled from Bolna's execution log. The last row is a real voice call (execution eef55c1b, 196 s); the rows above it were proven in chat, which carries no audio. Latency is from voice calls only.", 6.55);
s.addNotes("Sixteen scenarios pass in chat, and a full voice call now passes end to end: spoken digits, four tools in order, booked only after a yes, and the agent ended the call itself. Latency is 595 ms median over 19 real voice turns. The slow turns are the sandbox API, not the agent - say so before anyone asks.");

/* ---------- 8 BUSINESS CASE ---------- */
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Evidence" });
s.addText("What it saves, and where the case breaks", { placeholder:"title" });
card(s, 0.6, 1.42, 3.7, 2.2, WHITE);
s.addText("A human call", { x:0.85, y:1.55, w:3.2, h:0.28, fontSize:12, bold:true, color:GREY, isTextBox:true, margin:0 });
s.addText("₹46.50", { x:0.85, y:1.85, w:3.2, h:0.6, fontSize:32, bold:true, color:RED, isTextBox:true, margin:0 });
s.addText("5 min handle time\n× ₹9.30 per active minute", { x:0.85, y:2.45, w:3.2, h:0.6, fontSize:11, color:INK, isTextBox:true, margin:0 });
s.addText("both figures are estimates", { x:0.85, y:3.1, w:3.2, h:0.3, fontSize:9, italic:true, color:GREY, isTextBox:true, margin:0 });
card(s, 4.6, 1.42, 3.7, 2.2, WHITE);
s.addText("The same call, automated", { x:4.85, y:1.55, w:3.2, h:0.28, fontSize:12, bold:true, color:GREY, isTextBox:true, margin:0 });
s.addText("₹26.40", { x:4.85, y:1.85, w:3.2, h:0.6, fontSize:32, bold:true, color:GREEN, isTextBox:true, margin:0 });
s.addText("5 min × $0.06 per minute\nat ₹88 to the dollar", { x:4.85, y:2.45, w:3.2, h:0.6, fontSize:11, color:INK, isTextBox:true, margin:0 });
s.addText("rate is measured, not quoted", { x:4.85, y:3.1, w:3.2, h:0.3, fontSize:9, italic:true, color:GREY, isTextBox:true, margin:0 });
card(s, 8.6, 1.42, 4.1, 2.2, NAVY);
s.addText("Saved per call", { x:8.85, y:1.55, w:3.6, h:0.28, fontSize:12, bold:true, color:"A9B5D6", isTextBox:true, margin:0 });
s.addText("₹20.10", { x:8.85, y:1.85, w:3.6, h:0.6, fontSize:32, bold:true, color:AMBER, isTextBox:true, margin:0 });
s.addText("43% — but only at the handle\ntime and BPO rate assumed here", { x:8.85, y:2.45, w:3.6, h:0.6, fontSize:11, color:"C7D0E8", isTextBox:true, margin:0 });
s.addText("The monthly arithmetic, in full", { x:0.6, y:3.85, w:6.0, h:0.3, fontSize:14.5, bold:true, color:NAVY, isTextBox:true, margin:0 });
card(s, 0.6, 4.25, 7.0, 1.95, PALE);
s.addText([
  { text:"85,000 calls a month  ×  30% handled by the agent  =  25,500 calls", options:{ breakLine:true } },
  { text:"25,500  ×  ₹20.10 saved  =  ₹5.1 lakh a month  ≈  ₹61 lakh a year", options:{ bold:true, breakLine:true } },
  { text:"Against a build-and-integrate cost of roughly ₹5 lakh, that pays back inside the first month.", options:{} },
], { x:0.9, y:4.45, w:6.5, h:1.6, fontSize:12, color:INK, isTextBox:true, margin:0, paraSpaceAfter:7 });
card(s, 7.9, 4.25, 4.8, 1.95, "FDECEA");
s.addText("Where this case breaks", { x:8.15, y:4.42, w:4.3, h:0.3, fontSize:13, bold:true, color:RED, isTextBox:true, margin:0 });
s.addText("Break-even is ₹5.28 per minute. Indian BPO voice is quoted anywhere from ₹4 to ₹25 a minute. At the very bottom of that range a human is cheaper per call, and the case rests instead on answering at 2am and absorbing festive-sale peaks without hiring.",
  { x:8.15, y:4.75, w:4.3, h:1.35, fontSize:10.5, color:"7B2E26", isTextBox:true, margin:0 });
src(s, "Rates: Indian voice-BPO vendor pricing, ₹4–25 per active minute. Agent rate: $0.06/min shown for this agent in Bolna. Handle time, deflection rate, build cost and the ₹88 exchange rate are my assumptions and are not sourced.", 6.45);
s.addNotes("Lead with the break-even, not the saving. If they quote you ₹4 a minute the honest answer is that the money case is thin and the availability case is what matters.");

/* ---------- 9 RISKS ---------- */
pres.addSection({ title: "Decide" });
s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Decide" });
s.addText("Three ways this goes wrong, and what stops each", { placeholder:"title" });
const risks = [
  ["It books something\nthe caller never agreed to", "A replacement is a real courier and a real unit. An agent that hears \"Thursday morning\" as consent costs money and trust.",
   "The agent must read back order, fault, date and slot, then end its turn. The tool cannot fire in the same breath as the question. This broke twice during testing and is now the first rule in the prompt."],
  ["It makes a fact up", "A wrong warranty date or an invented replacement number is worse than no answer, because the caller acts on it.",
   "Every figure the agent says comes from a tool response. It is told never to invent, and when a tool fails it says so rather than filling the gap."],
  ["It traps an angry caller", "Being stuck in a loop with a machine when you have already called three times is the worst version of this product.",
   "Anger, refund, damage and \"get me a person\" outrank the whole script. One retry on failure, never two. Ticket raised, callback promised, and the call ends cleanly if they insist."],
];
risks.forEach(([h, why, fix], i) => {
  const x = 0.6 + i*4.13;
  card(s, x, 1.4, 3.85, 4.85, WHITE);
  s.addShape(pres.ShapeType.ellipse, { x:x+0.25, y:1.6, w:0.44, h:0.44, fill:{ color:RED },
    objectName:`rdot${i}` });
  s.addText(String(i+1), { x:x+0.25, y:1.6, w:0.44, h:0.44, fontSize:15, bold:true,
    color:WHITE, align:"center", valign:"middle", isTextBox:true, margin:0 });
  s.addText(h, { x:x+0.25, y:2.15, w:3.4, h:0.62, fontSize:13.5, bold:true, color:RED,
    isTextBox:true, margin:0 });
  s.addText(why, { x:x+0.25, y:2.85, w:3.4, h:1.0, fontSize:11, color:INK,
    isTextBox:true, margin:0 });
  s.addShape(pres.ShapeType.roundRect, { x:x+0.25, y:3.95, w:3.4, h:2.12, rectRadius:0.06,
    fill:{ color:"EAF6EF" }, line:{ color:"CBE6D6", width:0.75 }, objectName:`fix${i}` });
  s.addText("The guardrail", { x:x+0.45, y:4.08, w:3.0, h:0.24, fontSize:10, bold:true,
    color:GREEN, isTextBox:true, margin:0 });
  s.addText(fix, { x:x+0.45, y:4.34, w:3.0, h:1.62, fontSize:10.5, color:"1F5134",
    isTextBox:true, margin:0 });
});
s.addNotes("Risk one is the one that actually happened during the build. Say that — it is more convincing than claiming it never did.");

/* ---------- 10 PILOT ---------- */
s = pres.addSlide({ masterName:"CONTENT_DARK", sectionTitle:"Decide" });
s.addText("A four-week pilot, and what I need for it", { placeholder:"title", color:WHITE });
const weeks = [
  ["Week 1", "Shadow", "Agent answers nothing. It listens to recorded calls and we score whether it would have got them right."],
  ["Week 2", "10%", "Ten per cent of inbound warranty calls, off-peak only, with a human one key away."],
  ["Week 3", "25%", "Widen if week 2 holds. Hindi switched on and listened to first."],
  ["Week 4", "Review", "Score every call against the two numbers below and decide."],
];
weeks.forEach(([w, t, b], i) => {
  const x = 0.6 + i*3.1;
  s.addShape(pres.ShapeType.roundRect, { x, y:1.4, w:2.85, h:2.3, rectRadius:0.07,
    fill:{ color:"26306B" }, line:{ color:"3A4584", width:0.75 }, objectName:`wk${i}` });
  s.addText(w, { x:x+0.22, y:1.55, w:2.4, h:0.26, fontSize:10.5, bold:true, color:AMBER,
    isTextBox:true, margin:0 });
  s.addText(t, { x:x+0.22, y:1.82, w:2.4, h:0.42, fontSize:20, bold:true, color:WHITE,
    isTextBox:true, margin:0 });
  s.addText(b, { x:x+0.22, y:2.3, w:2.45, h:1.3, fontSize:10.5, color:"C7D0E8",
    isTextBox:true, margin:0 });
});
s.addShape(pres.ShapeType.roundRect, { x:0.6, y:3.95, w:6.0, h:2.3, rectRadius:0.07,
  fill:{ color:"161F4D" }, line:{ color:"3A4584", width:0.75 }, objectName:"gate" });
s.addText("The go / no-go rule", { x:0.85, y:4.12, w:5.5, h:0.3, fontSize:14, bold:true,
  color:AMBER, isTextBox:true, margin:0 });
s.addText([
  { text:"Go only if BOTH hold at the end of week 4:", options:{ color:"C7D0E8", breakLine:true } },
  { text:"Containment ≥ 50%", options:{ bold:true, color:WHITE, breakLine:true } },
  { text:"— half of warranty calls finished without a human.", options:{ color:"C7D0E8", breakLine:true } },
  { text:"Zero unauthorised bookings", options:{ bold:true, color:WHITE, breakLine:true } },
  { text:"— one replacement created without a recorded yes ends the pilot, whatever containment says.", options:{ color:"C7D0E8" } },
], { x:0.85, y:4.45, w:5.5, h:1.7, fontSize:11.5, isTextBox:true, margin:0 });
s.addShape(pres.ShapeType.roundRect, { x:6.9, y:3.95, w:5.8, h:2.3, rectRadius:0.07,
  fill:{ color:"161F4D" }, line:{ color:"3A4584", width:0.75 }, objectName:"ask" });
s.addText("What I'm asking for", { x:7.15, y:4.12, w:5.3, h:0.3, fontSize:14, bold:true,
  color:AMBER, isTextBox:true, margin:0 });
s.addText([
  { text:"A read-only sandbox of the real order and warranty API", options:{ bullet:true, breakLine:true } },
  { text:"One support lead, two hours a week, to score calls", options:{ bullet:true, breakLine:true } },
  { text:"500 test minutes on the platform", options:{ bullet:true, breakLine:true } },
  { text:"A number to hand off to when the agent steps back", options:{ bullet:true } },
], { x:7.15, y:4.45, w:5.35, h:1.7, fontSize:11.5, color:"C7D0E8", isTextBox:true,
     margin:0, paraSpaceAfter:5 });
s.addNotes("The no-go condition is the important half. One unauthorised booking ends it — that is what makes the ask credible.");

(async () => {
  const out = "C:/Users/anshu/projects/boat-warranty-voice-agent/deck/boat-warranty-voice-agent.pptx";
  await pres.writeFile({ fileName: out });
  const { applyTheme } = require("C:/Users/anshu/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/local-agent-mode-sessions/skills-plugin/49c2241e-2397-48a8-8d3d-bbf9e92b0df8/b66558df-0285-4b66-a6d6-b302a74befbc/skills/pptx/scripts/apply_theme.js");
  await applyTheme(out, THEME);
  console.log("written:", out);
})();
