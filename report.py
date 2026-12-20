from fpdf import FPDF
from docx import Document
from docx.shared import Mm,Pt,RGBColor
from pathlib import Path
import json
trial=json.loads(Path("experiments/baseline.json").read_text())
latencies=", ".join(str(r["ms"]) for r in trial["search"] if r["rows"]==10000)
pdf=FPDF()
pdf.set_auto_page_break(False)
pdf.set_margins(17,15,17)
doc=Document()
sec=doc.sections[0]
sec.page_height=Mm(297);sec.page_width=Mm(210)
sec.left_margin=sec.right_margin=Mm(18)
sec.top_margin=sec.bottom_margin=Mm(17)
doc.styles["Normal"].font.name="Calibri"
doc.styles["Normal"].font.size=Pt(10.5)
dark=(16,28,43)
teal=(18,107,89)
def label(x,y,s,size=10,bold=False,color=dark):
    pdf.set_font("Helvetica","B" if bold else "",size)
    pdf.set_text_color(*color)
    pdf.text(x,y,s)
def start(title):
    global y
    if pdf.page_no():doc.add_page_break()
    doc.add_heading(title,0)
    pdf.add_page()
    pdf.set_fill_color(*dark)
    pdf.rect(0,0,210,39,"F")
    label(17,14,"SENTINEL AI     /     AUTONOMOUS DRONE INTELLIGENCE",10,True,(56,199,165))
    label(17,30,title,22,True,(255,255,255))
    label(17,286,"FLYTBASE     /     ENGINEERING CASE STUDY                                          LOCAL BUILD     /     0"+str(pdf.page_no()),9,True,teal)
    y=53
def para(title,text):
    global y
    doc.add_heading(title,2)
    doc.add_paragraph(text)
    label(17,y,title,13,True,teal)
    pdf.set_xy(16,y+3)
    pdf.set_font("Helvetica","",11)
    pdf.set_text_color(*dark)
    pdf.multi_cell(177,5.6,text)
    y=pdf.get_y()+11
    assert y<287,y
def screen(path,text):
    global y
    pdf.image(path,17,y-4,w=176)
    doc.add_picture(path,width=Mm(155))
    doc.add_paragraph(text)
    y+=125
    label(17,y,text,9,True,teal)
    y+=13
start("What happened at midnight?")
para("A patrol that can explain its decisions","A property owner needs three things: a record of each observation, timely security and safety alerts, and a way to verify each decision. Sentinel combines text frames with telemetry and retains quiet frames as well as incidents.")
screen("dashboard.png","Mission Control   /   24 synthetic samples   /   22 sightings   /   4 tracks   /   5 visits")
para("One vehicle, two visits","Nine truck sightings correspond to two visits by T1. An explicit exit separates the visits. P1 appears at 23:59:58. Five seconds later the gate alert opens. At 00:00:07 the drone is at 3 m with P2 on the pad. A separate safety rule recommends checking clearance. Human operators retain control.")
start("From observations to evidence")
for i,s in enumerate(["Input + time","Track memory","Evaluate rules","Index + review"]):
    x=17+i*45
    pdf.set_fill_color(224,241,238);pdf.rect(x,y-5,41,13,"F")
    label(x+4,y+3,s,10,True,teal)
    if i<3:label(x+41,y+3,">",9,True)
doc.add_paragraph("Input + time  >  Track memory  >  Evaluate rules  >  Index + review")
y+=22
para("Why a stateful service","A browser-only simulation would depend on an open tab. Mandatory model calls would add cost and network failure modes. FastAPI advances the patrol independently. A Python reducer makes temporal rules inspectable without a graph runtime. SQLite stores the frame, objects, memory and alert updates in a transaction. React receives SSE notifications and reads snapshots.")
para("Two input paths","Simulations use named zones, controlled descriptions and synthetic IDs. For local video, OpenCV samples frames, YOLOX Tiny detects supported classes and ByteTrack estimates continuity. The worker retains source frame numbers, confidences and previews. Supplied readings are aligned by media offset and expire after two seconds. Missing input is explicitly simulated.")
para("Reasoning over time","The reducer validates order, retrieves previous visits, updates presence, evaluates conditions and stores recommendations. Interrupted dwell resets the timer. An incident can be acknowledged or resolved separately from the observed condition. At a six-second gate threshold the same patrol yields only the pad alert. Fewer notifications can hide a qualifying episode.")
para("Search and dialogue","Frame Explorer combines time, class, track, zone and alert filters with FTS5 text search. The analyst uses stored facts, SQL counts and clickable frame references. A preceding-event question uses the prior evidence anchor. Local answers use bounded intents. Optional Gemini drafts remain separate from decisions.")
para("Traceability","The ingestion requirement maps to Missions and Mission Control. Logging and retrieval map to Frame Explorer and Object Intelligence. Alert reasoning maps to Incident Center. The analyst, experimental comparisons, automated checks and walkthrough provide supporting evidence.")
start("When does a stricter rule miss an event?")
para("One variable at a time","Five scripted gate stays lasted 15, 45, 61, 90 and 130 seconds. Independent labels define three positives at a 60-second policy. The lab replays each trace with multiple thresholds. These results measure a policy on synthetic inputs, not visual recognition accuracy.")
screen("lab.png","Experimentation Lab   /   threshold comparison and event aggregation   /   actual local run")
para("Reading the trade-off","At 30 seconds there was one false positive. At 60 seconds all three expected episodes were detected, with 104 qualifying frames reduced to three alerts. At 120 seconds two positives were missed. The 60-second result reflects the chosen reference policy. It does not establish an optimal threshold for a real property.")
start("Verification and operating limits")
para("Sampling and retrieval","Four scripted activity intervals yielded three misses at 1 Hz, one at 5 Hz and none at 10 Hz. This probes interval coverage. At 10,000 synthetic rows, median scan, indexed SQL and FTS5 retrieval times were "+latencies+" ms respectively over 15 repetitions. All returned the expected truck rows. The in-memory database used 596 KiB. These timings exclude video, disk and network overhead.")
para("What was tested","29 Python tests passed. Cases included midnight timing, lost telemetry, duplicate inputs, mission isolation, invalid files, API failure and unsupported questions. Chrome exercised all eight pages, evidence recovery, policy replay and mobile width. Inference checks covered a blank video and a positive still image. Neither measures aerial tracking quality.")
para("How AI assisted development","The first prompt required Codex to inspect the brief and compare architectures before coding. After approval, Codex generated the reducer, APIs, dashboard, tests, experiments and this draft. The expanded brief added video and incident review. A failed test exposed a mistaken reference label. Rechecking T1's second visit separated four IDs from five visits.")
para("Scaling to 1,000 feeds","At five samples per second, the design target would be 5,000 samples per second. Partition ingestion by drone, batch GPU inference, preserve ordering for policy decisions and checkpoint offsets. Store evidence in object storage and shared records in PostgreSQL. Measure queue delay, missed episodes, retention cost and time to alert. This throughput was not tested.")
para("Limits and next experiment","Local delivery requires no paid services. Public deployment and live Gemini were not tested. Named zones, controlled text and synthetic IDs simplify reasoning. Evaluate labeled drone footage with occlusions, changing altitude and short visits before relying on real-world tracking. Compare identity switches, missed incidents and alert latency by sampling rate.")
pdf.output("Sentinel-AI-Report.pdf")
doc.save("Sentinel-AI-Report.docx")
