#!/usr/bin/env python3
"""Generates core JSON data (subjects, examinations, empty schemas). Run once / when editing core lists."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# slug, name, group, description, related exam slugs
SUBJECTS = [
 ("english-grammar","English Grammar","English","Sentence structure, tenses, voice, narration and correct usage — tested in almost every recruitment test in Pakistan.",["fpsc","ppsc","css","nts","police","banking"]),
 ("english-vocabulary","English Vocabulary","English","Synonyms, antonyms, idioms, one-word substitution and spelling for verbal-ability sections.",["fpsc","ppsc","css","nts","banking"]),
 ("precis-and-composition","Precis and Composition","English","Precis writing, comprehension, essay and paragraph writing skills for CSS, PMS and other written examinations.",["css","pms","fpsc"]),
 ("general-knowledge","General Knowledge","General","World geography, organisations, history, personalities, inventions and everyday facts.",["ppsc","kppsc","spsc","bpsc","nts","police"]),
 ("pakistan-affairs","Pakistan Affairs","Pakistan","Pakistan Movement, ideology, constitutions, foreign policy and national institutions.",["css","pms","fpsc","ppsc"]),
 ("pakistan-studies","Pakistan Studies","Pakistan","Geography, provinces, rivers, agriculture, economy and national symbols of Pakistan.",["ppsc","kppsc","spsc","bpsc","teaching"]),
 ("current-affairs","Current Affairs","General","Pakistan and international current affairs, organisations, economy and important events — with dated, sourced entries only.",["css","pms","fpsc"]),
 ("islamic-studies","Islamic Studies","General","Basic beliefs, Quran, Seerah, pillars of Islam, Islamic history and ethics.",["css","ppsc","kppsc","teaching"]),
 ("everyday-science","Everyday Science","Science","Human body, health, physics and chemistry of daily life, energy, light, sound and electricity.",["ppsc","kppsc","spsc","bpsc","nts"]),
 ("general-science","General Science","Science","Biology basics, earth and space, weather, climate and the scientific method.",["nts","ots","pts","teaching"]),
 ("computer-science","Computer Science","Computer","Computer fundamentals, hardware, software, networking, databases and programming basics.",["fpsc","ppsc","banking","federal-government"]),
 ("information-technology","Information Technology","Computer","MS Office basics, internet, cyber security, abbreviations and digital literacy.",["ppsc","nts","banking","teaching"]),
 ("mathematics","Mathematics","Maths & Reasoning","Number system, fractions, algebra, geometry and mensuration.",["nts","ots","pts","armed-forces","banking"]),
 ("quantitative-aptitude","Quantitative Aptitude","Maths & Reasoning","Percentages, ratio, averages, profit and loss, interest, time-work and speed-distance.",["banking","nts","fpsc","armed-forces"]),
 ("analytical-reasoning","Analytical Reasoning","Maths & Reasoning","Number and letter series, coding-decoding and pattern recognition.",["css","nts","banking","armed-forces"]),
 ("logical-reasoning","Logical Reasoning","Maths & Reasoning","Blood relations, direction sense, statements and logical puzzles.",["css","nts","banking"]),
 ("geography","Geography","General","Physical and human geography basics, maps, continents, oceans and climate zones.",["css","ppsc","teaching"]),
 ("world-history","World History","General","Major civilisations, world wars and turning points in modern history.",["css","fpsc"]),
 ("international-relations","International Relations","General","States, diplomacy, international organisations and Pakistan's foreign relations concepts.",["css","fpsc"]),
 ("economics","Economics","General","Demand and supply, markets, money, banking and basic economic concepts.",["css","banking","fpsc"]),
 ("political-science","Political Science","General","State, government, democracy, political systems and ideologies.",["css","pms"]),
 ("constitution-and-governance","Constitution and Governance","Pakistan","Constitutions of Pakistan, federal system, parliament, judiciary and governance.",["css","pms","fpsc","ppsc"]),
 ("basic-law","Basic Law","General","Basic legal concepts, courts, rights and legal terminology for law-related posts.",["fpsc","ppsc","police"]),
 ("general-intelligence","General Intelligence","Maths & Reasoning","Verbal and non-verbal intelligence, odd-one-out, analogies and pattern questions.",["armed-forces","police","nts","sts"]),
]
subjects = [{"slug":s,"name":n,"group":g,"description":d,"related_exams":e,
             "revision_guidance":"Revise topic by topic: read the module, note the key points, then attempt the linked practice MCQs and review every explanation — including for questions you answered correctly."}
            for s,n,g,d,e in SUBJECTS]

# slug, name, short, type, official_url (only confident), description, typical preparation subject slugs
EXAMS = [
 ("fpsc","Federal Public Service Commission","FPSC","commission","https://www.fpsc.gov.pk","FPSC conducts competitive examinations and recruitment tests for federal government posts, including the CSS examination. Always confirm advertisements, eligibility and syllabus on the official FPSC website.",["english-grammar","english-vocabulary","pakistan-affairs","general-knowledge","computer-science","quantitative-aptitude"]),
 ("css","CSS Examination","CSS","exam","https://www.fpsc.gov.pk","The Central Superior Services (CSS) competitive examination is conducted by FPSC for recruitment to federal civil service groups. It includes compulsory and optional written papers followed by psychological assessment and interview. Confirm the current syllabus, rules and dates only on the official FPSC website.",["english-grammar","precis-and-composition","pakistan-affairs","current-affairs","islamic-studies","general-knowledge"]),
 ("pms","Provincial Management Service","PMS","exam",None,"PMS examinations are conducted by provincial public service commissions for provincial civil service posts. Syllabus, eligibility and schedule differ by province and advertisement — confirm on your provincial commission's official website.",["english-grammar","precis-and-composition","pakistan-affairs","current-affairs","islamic-studies","general-knowledge"]),
 ("ppsc","Punjab Public Service Commission","PPSC","commission","https://www.ppsc.gop.pk","PPSC conducts recruitment examinations and tests for Punjab government posts across many departments. Confirm advertisements, syllabus and eligibility on the official PPSC website.",["english-grammar","general-knowledge","pakistan-studies","islamic-studies","everyday-science","computer-science"]),
 ("kppsc","Khyber Pakhtunkhwa Public Service Commission","KPPSC","commission","https://www.kppsc.gov.pk","KPPSC conducts recruitment for Khyber Pakhtunkhwa government posts, including PMS (KP). Confirm advertisements and syllabus on the official KPPSC website.",["english-grammar","general-knowledge","pakistan-studies","islamic-studies","everyday-science"]),
 ("spsc","Sindh Public Service Commission","SPSC","commission","https://www.spsc.gov.pk","SPSC conducts recruitment examinations for Sindh government posts. Confirm advertisements, syllabus and eligibility on the official SPSC website.",["english-grammar","general-knowledge","pakistan-studies","islamic-studies","everyday-science"]),
 ("bpsc","Balochistan Public Service Commission","BPSC","commission","https://www.bpsc.gob.pk","BPSC conducts recruitment examinations for Balochistan government posts. Confirm advertisements and syllabus on the official BPSC website.",["english-grammar","general-knowledge","pakistan-studies","islamic-studies","everyday-science"]),
 ("nts","National Testing Service","NTS","testing-service","https://www.nts.org.pk","NTS conducts admission and recruitment tests for many public and private organisations. Test content depends on the client organisation and advertisement — confirm on the official NTS website.",["english-grammar","english-vocabulary","mathematics","analytical-reasoning","general-knowledge","computer-science"]),
 ("ots","Open Testing Service","OTS","testing-service","https://www.ots.org.pk","OTS conducts recruitment tests for various government departments and organisations. Confirm test details in the official advertisement and on the OTS website.",["english-grammar","mathematics","general-knowledge","pakistan-studies","computer-science"]),
 ("pts","Pakistan Testing Service","PTS","testing-service","https://www.pts.org.pk","PTS conducts recruitment and admission tests for public-sector organisations. Confirm details in the official advertisement and on the PTS website.",["english-grammar","mathematics","general-knowledge","pakistan-studies"]),
 ("sts","Sindh Testing Service","STS","testing-service",None,"STS (operated through IBA Sukkur testing services) conducts recruitment tests for Sindh government departments, including education posts. Confirm details in the official advertisement; official website link to be verified.",["english-grammar","mathematics","general-knowledge","pakistan-studies","general-science"]),
 ("police","Police Recruitment Examinations","Police","category",None,"Police constable, ASI and other police recruitment tests are announced by provincial police departments and public service commissions. Pattern and eligibility vary by province and advertisement — always follow the official advertisement.",["english-grammar","general-knowledge","pakistan-studies","islamic-studies","mathematics","general-intelligence"]),
 ("federal-government","Federal Government Recruitment Tests","Federal Govt","category",None,"Federal ministries, divisions and attached departments recruit through FPSC and testing services. Requirements vary by post and advertisement.",["english-grammar","general-knowledge","pakistan-affairs","computer-science","quantitative-aptitude"]),
 ("armed-forces","Armed Forces Recruitment","Armed Forces","category",None,"Pakistan Army, Navy and Air Force recruitment includes written/intelligence tests, medical and interview stages that vary by entry type. Follow only the official service recruitment advertisements and centres.",["english-grammar","mathematics","general-intelligence","analytical-reasoning","general-knowledge"]),
 ("banking","Banking and Financial Institution Tests","Banking","category",None,"Banks and financial institutions test English, quantitative aptitude, reasoning and general knowledge, with patterns varying by institution and post.",["english-grammar","english-vocabulary","quantitative-aptitude","analytical-reasoning","logical-reasoning","economics"]),
 ("teaching","Teaching and Education Recruitment Tests","Teaching","category",None,"Teaching recruitment (school education departments, testing services and commissions) typically tests subject knowledge plus English, maths, science and Pakistan Studies. Follow the official advertisement for your province.",["english-grammar","mathematics","general-science","pakistan-studies","islamic-studies","information-technology"]),
 ("fia","Federal Investigation Agency","FIA","agency",None,"FIA recruitment (for example Assistant Director, Inspector, Sub-Inspector and constable posts) is generally conducted through FPSC or as stated in the official advertisement. Confirm eligibility, syllabus and schedule only from the official advertisement.",["english-grammar","general-knowledge","pakistan-affairs","basic-law","computer-science","mathematics"]),
 ("asf","Airports Security Force","ASF","agency",None,"ASF recruitment for security and supporting posts is announced through official advertisements, often via testing services. Confirm details only from the official advertisement.",["english-grammar","general-knowledge","pakistan-studies","mathematics","islamic-studies"]),
 ("anf","Anti-Narcotics Force","ANF","agency",None,"ANF recruitment is announced through official advertisements, often via testing services. Confirm eligibility, syllabus and schedule only from the official advertisement.",["english-grammar","general-knowledge","pakistan-studies","mathematics","islamic-studies"]),
 ("other-public-sector","Other Public-Sector Recruitment Examinations","Other Public Sector","category",None,"Autonomous bodies, authorities, universities and other public-sector organisations announce recruitment through commissions and testing services. Always follow the official advertisement for the specific post.",["english-grammar","general-knowledge","pakistan-studies","computer-science","mathematics"]),
]
exams = []
for slug,name,short,typ,url,desc,subs in EXAMS:
    exams.append({"slug":slug,"name":name,"short_name":short,"type":typ,"description":desc,
      "conducting_authority":name if typ in ("commission","testing-service","agency") else "As stated in the official advertisement",
      "official_url":url,"official_url_status":"verified-known" if url else "to-verify",
      "eligibility":"See official advertisement","marks":"See official advertisement",
      "duration":"See official advertisement","syllabus_status":"indicative-outline",
      "syllabus_note":"Indicative preparation outline — not the official syllabus; confirm on the official website / advertisement.",
      "typical_preparation_subjects":subs,
      "verification_status":"general-information"})

(DATA/"subjects.json").write_text(json.dumps(subjects,indent=1,ensure_ascii=False))
(DATA/"examinations.json").write_text(json.dumps(exams,indent=1,ensure_ascii=False))

schemas = {
 "past-papers.json":{"schema":{"id":"string","commission":"string","organization":"string","exam_slug":"string","post":"string","subject_slug":"string","year":"number|null","title":"string","pdf_url":"string|null","online_practice":False,"answer_key_status":"verified|unverified|none","source_url":"string|null","verification_status":"verified|unverified","authenticity_note":"string"},"items":[]},
 "current-affairs.json":{"schema":{"id":"string","headline":"string","explanation":"string","category":"string","subcategory":"string","event_date":"YYYY-MM-DD|null","publication_date":"YYYY-MM-DD","key_facts":["string"],"exam_relevance":"string","source_links":[{"title":"string","url":"string"}],"verification_status":"verified|to-verify"},"items":[]},
 "notifications.json":{"schema":{"id":"string","title":"string","organization":"string","exam_slug":"string","announcement_date":"YYYY-MM-DD","last_date":"YYYY-MM-DD|null","official_url":"string","verification_status":"verified|to-verify"},"items":[]},
 "sources.json":{"note":"Official sources preferred. Only URLs we are confident are official are listed; others are marked to-verify in examinations.json.",
   "items":[{"name":e["name"],"url":e["official_url"],"status":e["official_url_status"]} for e in exams if e["official_url"]]},
}
for fn,obj in schemas.items():
    (DATA/fn).write_text(json.dumps(obj,indent=1,ensure_ascii=False))
print("subjects",len(subjects),"exams",len(exams))
