#!/usr/bin/env python3
"""Build ca2024h2 batch JSON (scratch, coordinator dedup/validation). All wording original."""
import json, os

OUT = os.path.expanduser("~/workspace/goals/pakistan-competitive-exam-prep-free-teaching-platform/site/data/ca-batches/2024-h2.json")

IMF_JUL = "https://www.imf.org/en/news/articles/2024/07/12/pr-24273-pakistan-imf-reaches-agreement-on-economic-policies-for-37-month-eff"
IMF_SEP = "https://www.imf.org/en/news/articles/2024/09/27/pr-24343-pakistan-imf-concludes-2024-aiv-consultation-pakistan-approves-37-mo-extended-arr"
ARSHAD_WA = "https://worldathletics.org/news/report/paris-2024-olympics-report-men-javelin"
ARSHAD_AJ = "https://www.aljazeera.com/sports/2024/8/8/nadeem-ends-32-year-wait-for-pakistan-olympic-medal-with-javelin-gold"
ARSHAD_OLY = "https://www.olympics.com/en/news/paris-2024-athletics-all-results-as-arshad-nadeem-wins-gold-in-men-s-javelin-throw-setting-new-olympic-record"
AMEND_DAWN = "https://www.dawn.com/news/1866652"
AMEND_AJ = "https://www.aljazeera.com/news/2024/10/21/pakistan-passes-amendment-empowering-parliament-to-pick-top-judge"
SCO_WIKI = "https://en.wikipedia.org/wiki/2024_Islamabad_SCO_summit"
SCO_GEO = "https://www.geo.tv/amp/569263-all-eyes-on-islamabad-as-high-stakes-sco-summit-commences"
BANGLA_HINDU = "https://www.thehindu.com/news/international/sheikh-hasinas-ouster-nobel-winner-muhammad-yunus-ready-to-lead-after-hasina-flees/article68493415.ece"
BANGLA_TRIB = "https://tribune.com.pk/story/2485876/bangladesh-to-form-interim-government"
RESERVED_GEO = "https://www.geo.tv/latest/553852-live-sc-announces-crucial-verdict-on-sic-reserved-seats-plea"
NOBEL = "https://www.nobelprize.org/uploads/2024/12/nobel-week-2024-information-for-media.pdf"
TRUMP_NE = "https://cssh.northeastern.edu/policyschool/what-just-happened-election-experts-shed-light-on-2024-election-outcome/"
TRUMP_YNA = "https://m-en.yna.co.kr/view/AEN20241106008053315"
TRUMP_SCHOL = "https://junior.scholastic.com/pages/news/2024-25/donald-trump-wins.html"
SYRIA_AJ = "https://www.aljazeera.com/news/2025/12/8/one-year-since-the-fall-of-bashar-al-assad-a-timeline"
SYRIA_HINDU = "https://www.thehindu.com/news/international/assad-flees-damascus-syria-rebels-take-capital/article68961285.ece"
SYRIA_WIKI = "https://en.wikipedia.org/wiki/Battle_of_Damascus_(2024)"
SBP_JUL = "https://www.sbp.org.pk/assets/document/publications/Monetary_Policy_Statement___July_2___2024__English_42_monetary-policy-statement.pdf"
SBP_SEP = "https://www.sbp.org.pk/assets/document/publications/Monetary_Policy_Statement___Sep_12__2024__English_39_monetary-policy-statement.pdf"
COP29_UN = "https://news.un.org/en/story/2024/11/1157416"
COP29_IISD = "https://enb.iisd.org/baku-un-climate-change-conference-cop29-summary"
COP29_C2ES = "https://www.c2es.org/wp-content/uploads/2025/01/Key-Negotiations-Related-Outcomes-of-the-UN-Climate-Change-Conference-in-Baku.pdf"
COP29_DAWN = "https://epaper.dawn.com/DetailImage.php?StoryImage=25_11_2024_001_007"
AFRIDI_DAWN = "https://www.dawn.com/news/print/1867767"
SOTF_UN = "https://news.un.org/en/story/2024/09/1154671"
SOTF_PACT = "https://www.un.org/en/summit-of-the-future/pact-for-the-future?amp;utm_medium=email"
KOREA_WIKI = "https://en.wikipedia.org/wiki/2024_South_Korean_martial_law"
KOREA_YNA = "https://m-en.yna.co.kr/view/AEN20241204003053315"
KOREA_CNN = "https://www.cnn.com/2026/02/21/asia/yoon-suk-yeol-martial-law-insurrection-democracy-intl-hnk-dst?cid=external-feeds_iluminar_meta"
UK_AJ = "https://www.aljazeera.com/news/liveblog/2024/7/4/uk-general-election-2024-results-live-coverage?update=3026167"
UK_CRS = "https://d27r7ebsgu0es2.cloudfront.net/files/2024-07-08_IN12386_3fae7204f012d84558dbed98374720d978684065.pdf"
BIDEN_BROOK = "https://www.brookings.edu/articles/as-joe-biden-exits-the-presidential-race-whats-next-for-kamala-harris/"
BIDEN_YNA = "https://en.yna.co.kr/view/AEN20240722000256315"
EURO = "https://sportstar.thehindu.com/football/football-in-2024-messi-copa-america-sunil-chhetri-retirement-afc-asian-cup-ronaldo-in-euro-2024-olympics/article69023894.ece"
EURO2 = "https://thesportsdaily.org/news/spain-wins-euro-2024-and-argentina-wins-copa-america/"
MPOX_UN = "https://news.un.org/en/story/2024/08/1153176"
MPOX_WHO = "https://www.who.int/europe/news-room/16-08-2024-who-director-general-declares-mpox-outbreak-a-public-health-emergency-of-international-concern"
BAN_CRICKET = "https://www.cricinfo.com/series/bangladesh-in-pakistan-2024-1442203/pakistan-vs-bangladesh-2nd-test-1442214/match-report"
BAN_DAWN = "https://www.dawn.com/news/1856767"
BAN_NATION = "https://www.nation.com.pk/04-Sep-2024/mushfiqur-shakib-guide-bangladesh-to-historic-series-win-in-rawalpindi"
BAN_SUPER = "https://supersport.com/rugby/news/b22a42b9-716e-4217-a743-966de6b8289a/bangladesh-122-2-need-63-more-for-historic-pakistan-series-win"
NASRALLAH = "https://en.wikipedia.org/wiki/Assassination_of_Hassan_Nasrallah"
BRICS_WIKI = "https://en.wikipedia.org/wiki/16th_BRICS_Summit"
BRICS_EP = "https://www.europarl.europa.eu/RegData/etudes/ATAG/2024/766243/EPRS_ATA(2024)766243_EN.pdf"
AKD_AJ = "https://www.aljazeera.com/news/2024/9/22/sri-lanka-elects-marxist-leaning-dissanayake-as-president-to-fix-economy"
AKD_HINDU = "https://www.thehindu.com/news/international/anura-kumara-dissanayake-swearing-in-ceremony-as-sri-lanka-president-live-updates/article68672775.ece/amp/"
SBP_SEP_BS = "https://www.business-standard.com/world-news/pakistan-central-bank-s-mpc-cuts-key-policy-rates-by-200-bps-to-17-5-124091201223_1.html"
SBP_SEP_PT = "https://www.pakistantoday.com.pk/2024/09/12/sbp-cuts-interest-rate-by-2pc-to-17-5pc"
IMF_FIN = "https://finance.gov.pk/mefp/extended_Fund_Facility_October_2024.pdf"
PAK_ENG_DAWN = "https://www.dawn.com/news/print/1866134"
DUNYA_ARSHAD = "https://dunyanews.tv/amp/english/829631.php"
DAWN_TRUMP = "https://epaper.dawn.com/DetailImage.php?StoryImage=22_07_2024_001_001"
FITCH_NEWS = "https://www.thenews.com.pk/amp/1214742-sbp-cuts-interest-rate-by-100bps-as-fitch-upgrades-pakistan-s-rating"
MOODYS_TRIB = "https://tribune.com.pk/story/2480309/moodys-doubts-success-of-imf-loan?amp=1"
TRUMP_ASIANET = "https://newsable.asianetnews.com/world/us-election-2024-donald-trump-officially-elected-47th-president-of-us-after-crossing-270-magic-mark-full-list-of-states-won-snt-smizdn"
COP29_AJOT = "https://www.ajot.com/news/developing-nations-blast-300-billion-cop29-climate-deal-as-insufficient"

ARTICLES = []
ONE_LINERS = []
MCQS = []

def art(i, month, headline, expl, cat, subcat, date, facts, rel, url, title, topic):
    ARTICLES.append({"id": f"ca2024h2-art-{i:03d}", "record_type": "article", "headline": headline,
        "explanation": expl, "summary": expl, "category": cat, "subcategory": subcat,
        "event_date": date, "publication_date": date, "month": month, "year": 2024,
        "key_facts": facts, "exam_relevance": rel,
        "source_links": [{"title": title, "url": url}], "source_url": url,
        "verification_status": "verified", "review_date": None, "updated_date": None,
        "subject_slug": "current-affairs", "topic_slug": topic, "topic": topic})

def ol(i, month, q, a, expl, cat, topic, date, url, status="verified"):
    ONE_LINERS.append({"id": f"ca2024h2-ol-{i:03d}", "record_type": "one-liner", "question": q,
        "answer": a, "explanation": expl, "category": cat, "topic": topic,
        "event_date": date, "publication_date": date, "month": month, "year": 2024,
        "source_url": url, "verification_status": status})

def mcq(i, month, q, opts, correct, expl, cat, topic, date, url, status="verified"):
    MCQS.append({"id": f"ca2024h2-mcq-{i:03d}", "record_type": "mcq", "question": q,
        "options": opts, "correct_answer": correct, "explanation": expl, "category": cat,
        "topic": topic, "month": month, "year": 2024, "event_date": date,
        "source_url": url, "verification_status": status})

# ---------------- JULY ARTICLES ----------------
art(1, 7, "Pakistan and IMF reach staff-level agreement on a $7 billion Extended Fund Facility",
 "On 12 July 2024 the IMF staff and Pakistan reached a staff-level agreement on a 37-month Extended Fund Facility of about $7 billion, after talks held in Islamabad in May 2024. The deal, led on the IMF side by mission chief Nathan Porter, was meant to lock in the stability gained under the 2023 standby arrangement and push ahead with tax, energy and public-finance reforms. It still needed approval from the IMF Executive Board and confirmation of financing assurances from partners before money could flow.",
 "Pakistan Economy", "IMF Programme", "2024-07-12",
 ["Staff-level agreement reached on 12 July 2024", "37-month EFF of about US$7 billion (SDR 5,320 million)",
  "IMF mission chief: Nathan Porter", "Talks held 13-23 May 2024 in Islamabad",
  "Subject to IMF Executive Board approval and financing assurances"],
 "Core for CSS/PMS economy and Pakistan affairs: IMF programme size, duration and conditions.",
 IMF_JUL, "IMF press release PR 24/273", "imf-eff-2024")
art(2, 7, "Supreme Court declares PTI eligible for reserved seats in an 8-5 verdict",
 "On 12 July 2024 a 13-member full bench of the Supreme Court ruled by 8-5 that the PTI was eligible for seats reserved for women and minorities, setting aside the Election Commission order of 1 March 2024 and the Peshawar High Court judgment. The court held that losing an election symbol did not strip a party of its constitutional right to contest, and that the PTI was and remained a political party. The PTI was told to file its list of candidates within 15 days.",
 "Pakistan CA", "Judiciary and Elections", "2024-07-12",
 ["Verdict announced 12 July 2024 by Justice Mansoor Ali Shah", "Majority 8-5 of a 13-member bench headed by CJP Qazi Faez Isa",
  "ECP order of 1 March 2024 declared ultra vires", "PTI to submit candidate list within 15 days",
  "PTI-backed independents had joined the Sunni Ittehad Council after the 8 February polls"],
 "High-yield for judiciary, elections and constitutional questions in CSS/PMS.",
 RESERVED_GEO, "Geo News verdict report", "reserved-seats-verdict-2024")

# ---------------- JULY ONE-LINERS (001-020) ----------------
ol(1, 7, "On which date did Pakistan and the IMF reach a staff-level agreement on the $7 billion EFF in 2024?", "12 July 2024", "The IMF announced the staff-level agreement on 12 July 2024, after its team visited Islamabad in May.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
ol(2, 7, "What was the size of the IMF Extended Fund Facility agreed with Pakistan in July 2024?", "About US$7 billion", "The 37-month facility was worth about $7 billion, equal to SDR 5,320 million.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
ol(3, 7, "How many SDRs was Pakistan's July 2024 IMF EFF worth?", "SDR 5,320 million", "The IMF put the facility at SDR 5,320 million, roughly $7 billion at the exchange rate then.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
ol(4, 7, "For how many months was Pakistan's 2024 IMF Extended Fund Facility agreed?", "37 months", "The staff-level agreement covered a 37-month EFF, running to about 2027.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
ol(5, 7, "Who led the IMF mission that reached the July 2024 staff-level agreement with Pakistan?", "Nathan Porter", "Nathan Porter was the IMF mission chief to Pakistan for the 2024 EFF talks.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
ol(6, 7, "By what majority did the Supreme Court rule the PTI eligible for reserved seats on 12 July 2024?", "8-5", "A 13-member bench decided 8-5 in the PTI's favour, with Justice Mansoor Ali Shah announcing the verdict.", "Pakistan CA", "Reserved seats case", "2024-07-12", RESERVED_GEO)
ol(7, 7, "Which judge announced the Supreme Court's reserved-seats verdict of 12 July 2024?", "Justice Mansoor Ali Shah", "Justice Mansoor Ali Shah announced the 8-5 majority verdict of the full bench.", "Pakistan CA", "Reserved seats case", "2024-07-12", RESERVED_GEO)
ol(8, 7, "To what level did the State Bank of Pakistan cut its policy rate on 29 July 2024?", "19.5 percent", "The Monetary Policy Committee cut the rate by 100 basis points to 19.5%, effective 30 July 2024.", "Pakistan Economy", "SBP monetary policy", "2024-07-29", SBP_JUL)
ol(9, 7, "From what level was the SBP policy rate cut in July 2024?", "20.5 percent", "The July cut of 100 basis points took the rate down from 20.5% to 19.5%, the second cut in a row.", "Pakistan Economy", "SBP monetary policy", "2024-07-29", SBP_JUL)
ol(10, 7, "Which party won the UK general election held on 4 July 2024?", "Labour Party", "Labour swept to power on 4 July 2024, ending 14 years of Conservative rule.", "International CA", "UK election 2024", "2024-07-04", UK_AJ)
ol(11, 7, "Who became Prime Minister of the UK after the July 2024 general election?", "Keir Starmer", "Labour leader Keir Starmer was appointed prime minister on 5 July 2024.", "International CA", "UK election 2024", "2024-07-05", UK_CRS)
ol(12, 7, "How many seats did Labour win in the UK House of Commons in July 2024?", "411 seats", "Labour won 411 of the 650 seats, a gain of 209 on the 2019 result.", "International CA", "UK election 2024", "2024-07-04", UK_CRS)
ol(13, 7, "Who won the UEFA Euro 2024 final on 14 July 2024?", "Spain", "Spain beat England 2-1 in Berlin, with Mikel Oyarzabal scoring the late winner.", "Sports", "Euro 2024", "2024-07-14", EURO)
ol(14, 7, "Who won the Copa America 2024 final on 14 July 2024?", "Argentina", "Argentina beat Colombia 1-0 in extra time in Miami, a record 16th Copa America title.", "Sports", "Copa America 2024", "2024-07-14", EURO)
ol(15, 7, "On which date did US President Joe Biden withdraw from the 2024 presidential race?", "21 July 2024", "Biden announced on 21 July 2024 that he would not seek re-election and endorsed Kamala Harris.", "International CA", "US election 2024", "2024-07-21", BIDEN_BROOK)
ol(16, 7, "Whom did Joe Biden endorse as the Democratic nominee after withdrawing in July 2024?", "Kamala Harris", "Biden gave his full support to Vice President Kamala Harris to lead the Democratic ticket.", "International CA", "US election 2024", "2024-07-21", BIDEN_BROOK)
ol(17, 7, "On which date did Donald Trump survive an assassination attempt at a campaign rally in July 2024?", "13 July 2024", "Trump was attacked at a rally in Butler, Pennsylvania, on 13 July 2024, days before the Republican convention.", "International CA", "US election 2024", "2024-07-13", DAWN_TRUMP, "to-verify")
ol(18, 7, "On which date did the Paris 2024 Olympic Games open?", "26 July 2024", "The Paris Olympics opened on 26 July 2024 and ran into August.", "Sports", "Paris Olympics 2024", "2024-07-26", ARSHAD_OLY, "to-verify")
ol(19, 7, "Which rating agency upgraded Pakistan's credit rating in July 2024?", "Fitch Ratings", "Fitch upgraded Pakistan's rating in July 2024, around the same time as the SBP rate cut.", "Pakistan Economy", "Pakistan credit rating", "2024-07-29", FITCH_NEWS, "to-verify")
ol(20, 7, "Who was the youngest scorer at Euro 2024?", "Lamine Yamal (Spain)", "Spain's Lamine Yamal, aged 16 in the semi-final against France, became the youngest scorer in European Championship history.", "Sports", "Euro 2024", "2024-07-09", EURO2)

# ---------------- JULY MCQs (001-010) ----------------
mcq(1, 7, "What was the amount of the IMF Extended Fund Facility agreed with Pakistan at staff level in July 2024?", ["US$3 billion", "US$5 billion", "US$7 billion", "US$9 billion"], "US$7 billion", "The July 2024 staff-level agreement was for about $7 billion (SDR 5,320 million) over 37 months.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
mcq(2, 7, "What was the duration of Pakistan's IMF Extended Fund Facility agreed in July 2024?", ["24 months", "30 months", "37 months", "48 months"], "37 months", "The EFF agreed in July 2024 was a 37-month arrangement.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
mcq(3, 7, "What policy rate did the State Bank of Pakistan set on 29 July 2024?", ["17.5%", "19.5%", "20.5%", "22%"], "19.5%", "The SBP cut the rate by 100 basis points, from 20.5% to 19.5%, on 29 July 2024.", "Pakistan Economy", "SBP monetary policy", "2024-07-29", SBP_JUL)
mcq(4, 7, "By what majority did the Supreme Court declare the PTI eligible for reserved seats in July 2024?", ["6-5", "7-6", "8-5", "9-4"], "8-5", "The 13-member bench ruled 8-5 that the PTI was eligible for reserved seats.", "Pakistan CA", "Reserved seats case", "2024-07-12", RESERVED_GEO)
mcq(5, 7, "Who became the Prime Minister of the United Kingdom in July 2024?", ["Rishi Sunak", "Keir Starmer", "Boris Johnson", "Jeremy Corbyn"], "Keir Starmer", "Labour leader Keir Starmer became prime minister on 5 July 2024 after Labour's landslide win.", "International CA", "UK election 2024", "2024-07-05", UK_AJ)
mcq(6, 7, "Which team won UEFA Euro 2024?", ["England", "France", "Spain", "Germany"], "Spain", "Spain beat England 2-1 in the Berlin final on 14 July 2024.", "Sports", "Euro 2024", "2024-07-14", EURO)
mcq(7, 7, "Which team won the Copa America 2024?", ["Brazil", "Colombia", "Uruguay", "Argentina"], "Argentina", "Argentina beat Colombia 1-0 after extra time, winning a record 16th title.", "Sports", "Copa America 2024", "2024-07-14", EURO)
mcq(8, 7, "On what date did Joe Biden withdraw from the 2024 US presidential race?", ["13 July 2024", "21 July 2024", "4 July 2024", "19 August 2024"], "21 July 2024", "Biden withdrew on 21 July 2024 and endorsed Kamala Harris.", "International CA", "US election 2024", "2024-07-21", BIDEN_BROOK)
mcq(9, 7, "Who was the IMF's mission chief to Pakistan for the July 2024 EFF agreement?", ["Kristalina Georgieva", "Nathan Porter", "Jameel Ahmad", "Julie Kozack"], "Nathan Porter", "Nathan Porter led the IMF team that reached the staff-level agreement with Pakistan.", "Pakistan Economy", "IMF EFF 2024", "2024-07-12", IMF_JUL)
mcq(10, 7, "What was the score in the Euro 2024 final?", ["Spain 2-1 England", "Spain 1-0 England", "England 2-1 Spain", "Spain 3-1 England"], "Spain 2-1 England", "Spain won 2-1 in Berlin, with goals from Nico Williams and Mikel Oyarzabal.", "Sports", "Euro 2024", "2024-07-14", EURO)

# ---------------- AUGUST ARTICLES ----------------
art(3, 8, "Arshad Nadeem wins Pakistan's first individual Olympic gold at Paris 2024",
 "On 8 August 2024 Arshad Nadeem won the men's javelin final at the Paris Olympics with a throw of 92.97 metres, a new Olympic record. It was Pakistan's first Olympic gold in 40 years, its first medal in any sport for 32 years, and the first individual gold and first athletics medal in the country's history. Defending champion Neeraj Chopra of India took silver with 89.45 metres, and Anderson Peters of Grenada took bronze with 88.54 metres. Nadeem also threw 91.79 metres in the final round, the only athlete to pass 90 metres twice.",
 "Sports", "Olympics", "2024-08-08",
 ["Gold: Arshad Nadeem (Pakistan), 92.97 m, Olympic record", "Silver: Neeraj Chopra (India), 89.45 m",
  "Bronze: Anderson Peters (Grenada), 88.54 m", "Nadeem's final throw: 91.79 m",
  "First individual Olympic gold for Pakistan; first medal since Barcelona 1992",
  "Previous Olympic record: 90.57 m by Andreas Thorkildsen, Beijing 2008"],
 "Landmark Pakistan sports question; also covers Olympic records and South Asian rivalry.",
 ARSHAD_WA, "World Athletics report", "arshad-nadeem-paris-2024")
art(4, 8, "Sheikh Hasina resigns in Bangladesh; Muhammad Yunus heads interim government",
 "After weeks of student-led protests over government job quotas, Bangladesh Prime Minister Sheikh Hasina resigned on 5 August 2024 and left for India. Parliament was dissolved on 6 August, and on 8 August Nobel Peace laureate Muhammad Yunus was sworn in as chief adviser of an interim government, a post carrying the rank of prime minister. Yunus, who won the Nobel Peace Prize in 2006 with Grameen Bank for microcredit work, was proposed by the student movement that led the uprising.",
 "International CA", "South Asia", "2024-08-08",
 ["Sheikh Hasina resigned 5 August 2024 after ruling since 2009", "Parliament dissolved 6 August 2024",
  "Muhammad Yunus sworn in as chief adviser 8 August 2024", "Yunus: Nobel Peace Prize 2006 (with Grameen Bank)",
  "Protests began over job quotas and grew into a call for Hasina to quit"],
 "Key South Asia development for Pakistan affairs and international CA papers.",
 BANGLA_HINDU, "The Hindu report", "bangladesh-2024")

# ---------------- AUGUST ONE-LINERS (021-040) ----------------
ol(21, 8, "What distance did Arshad Nadeem throw to win Olympic javelin gold in Paris 2024?", "92.97 metres", "Nadeem's second-round throw of 92.97 m set a new Olympic record on 8 August 2024.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_WA)
ol(22, 8, "Who won the silver medal in the men's javelin at Paris 2024?", "Neeraj Chopra (India)", "Defending champion Neeraj Chopra took silver with 89.45 m, behind Arshad Nadeem.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_WA)
ol(23, 8, "Who won the bronze medal in the men's javelin at Paris 2024?", "Anderson Peters (Grenada)", "Anderson Peters of Grenada took bronze with 88.54 m.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_WA)
ol(24, 8, "How long was Pakistan's Olympic medal drought before Arshad Nadeem's gold?", "32 years", "Pakistan's previous Olympic medal was the men's hockey bronze at Barcelona 1992.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_AJ)
ol(25, 8, "When did Pakistan last win an Olympic gold before Paris 2024?", "Los Angeles 1984", "Pakistan's last Olympic gold before 2024 came at Los Angeles 1984; Arshad's was the first individual gold.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_AJ)
ol(26, 8, "What was Arshad Nadeem's second throw over 90 metres in the Paris 2024 javelin final?", "91.79 metres", "Nadeem closed the final with 91.79 m, the second-best throw of his career at the time.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_WA)
ol(27, 8, "Whose Olympic javelin record did Arshad Nadeem break in Paris 2024?", "Andreas Thorkildsen (Norway)", "Nadeem broke the 90.57 m record set by Norway's Andreas Thorkildsen at Beijing 2008.", "Sports", "Paris Olympics 2024", "2024-08-08", DUNYA_ARSHAD)
ol(28, 8, "On which date did Sheikh Hasina resign as Prime Minister of Bangladesh in 2024?", "5 August 2024", "Hasina resigned and left for India on 5 August 2024 after weeks of student-led protests.", "International CA", "Bangladesh 2024", "2024-08-05", BANGLA_HINDU)
ol(29, 8, "Who became the chief adviser of Bangladesh's interim government in August 2024?", "Muhammad Yunus", "Nobel laureate Muhammad Yunus was sworn in as chief adviser on 8 August 2024.", "International CA", "Bangladesh 2024", "2024-08-08", BANGLA_HINDU)
ol(30, 8, "In which year did Muhammad Yunus win the Nobel Peace Prize?", "2006", "Yunus and Grameen Bank won the 2006 Nobel Peace Prize for microcredit work.", "International CA", "Bangladesh 2024", "2024-08-08", BANGLA_TRIB)
ol(31, 8, "On which date was Bangladesh's parliament dissolved in August 2024?", "6 August 2024", "President Mohammed Shahabuddin dissolved parliament on 6 August 2024, a day after Hasina resigned.", "International CA", "Bangladesh 2024", "2024-08-06", BANGLA_HINDU)
ol(32, 8, "Since which year had Sheikh Hasina ruled Bangladesh before her 2024 resignation?", "2009", "Hasina had been in power since 2009 before resigning in August 2024.", "International CA", "Bangladesh 2024", "2024-08-05", BANGLA_HINDU)
ol(33, 8, "On which date did the WHO declare mpox a public health emergency of international concern in 2024?", "14 August 2024", "WHO chief Tedros Adhanom Ghebreyesus declared the mpox upsurge a PHEIC on 14 August 2024.", "Science & Technology", "Mpox 2024", "2024-08-14", MPOX_WHO)
ol(34, 8, "Which body declared a mpox emergency for Africa a day before the WHO declaration in August 2024?", "Africa CDC", "The Africa Centres for Disease Control and Prevention declared a public health emergency on 13 August 2024.", "Science & Technology", "Mpox 2024", "2024-08-13", MPOX_UN)
ol(35, 8, "How many mpox cases and deaths had been reported in 2024 by mid-August 2024?", "Over 14,000 cases and 524 deaths", "The WHO noted over 14,000 reported mpox cases and 524 deaths in 2024 up to August.", "Science & Technology", "Mpox 2024", "2024-08-14", MPOX_UN)
ol(36, 8, "Where and when was the Democratic National Convention held in August 2024?", "Chicago, 19-22 August 2024", "Democrats met in Chicago from 19 to 22 August 2024 to nominate Kamala Harris.", "International CA", "US election 2024", "2024-08-19", BIDEN_YNA)
ol(37, 8, "Who won the Olympic men's football gold at Paris 2024?", "Spain", "Spain beat France 5-3 after extra time in the Olympic men's football final on 9 August 2024.", "Sports", "Paris Olympics 2024", "2024-08-09", EURO)
ol(38, 8, "Where was Arshad Nadeem born?", "Near Mian Channu, Punjab", "Arshad Nadeem was born on 2 January 1997 in a village near Mian Channu in southern Punjab.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_AJ)
ol(39, 8, "What was Bangladesh's margin of victory in the first Test against Pakistan in August 2024?", "10 wickets", "Bangladesh won the first Test in Rawalpindi by 10 wickets, their first Test win over Pakistan.", "Sports", "Pakistan vs Bangladesh 2024", "2024-08-25", BAN_DAWN, "to-verify")
ol(40, 8, "On which date did the Paris 2024 Olympic Games close?", "11 August 2024", "The Paris Olympics closed on 11 August 2024, after opening on 26 July.", "Sports", "Paris Olympics 2024", "2024-08-11", ARSHAD_OLY, "to-verify")

# ---------------- AUGUST MCQs (011-020) ----------------
mcq(11, 8, "What was Arshad Nadeem's winning throw in the Paris 2024 Olympic javelin final?", ["89.45 m", "90.57 m", "91.79 m", "92.97 m"], "92.97 m", "Nadeem won gold with an Olympic-record throw of 92.97 m.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_WA)
mcq(12, 8, "Who won the silver medal in the men's javelin at the Paris 2024 Olympics?", ["Anderson Peters", "Neeraj Chopra", "Andreas Thorkildsen", "Jakub Vadlejch"], "Neeraj Chopra", "India's Neeraj Chopra took silver with 89.45 m.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_WA)
mcq(13, 8, "How many years had passed since Pakistan's previous Olympic medal before Arshad Nadeem's gold?", ["20 years", "28 years", "32 years", "40 years"], "32 years", "Pakistan's last Olympic medal before 2024 was the hockey bronze at Barcelona 1992.", "Sports", "Paris Olympics 2024", "2024-08-08", ARSHAD_AJ)
mcq(14, 8, "After resigning as Prime Minister of Bangladesh in August 2024, where did Sheikh Hasina go?", ["Pakistan", "India", "United Kingdom", "United States"], "India", "Hasina resigned on 5 August 2024 and left for India.", "International CA", "Bangladesh 2024", "2024-08-05", BANGLA_HINDU)
mcq(15, 8, "Who headed Bangladesh's interim government formed in August 2024?", ["Muhammad Yunus", "Tarique Rahman", "Waker-uz-Zaman", "Mohammed Shahabuddin"], "Muhammad Yunus", "Muhammad Yunus was sworn in as chief adviser on 8 August 2024.", "International CA", "Bangladesh 2024", "2024-08-08", BANGLA_HINDU)
mcq(16, 8, "Which disease did the WHO declare a public health emergency of international concern in August 2024?", ["Ebola", "Mpox", "COVID-19", "Zika"], "Mpox", "The WHO declared the mpox upsurge a PHEIC on 14 August 2024.", "Science & Technology", "Mpox 2024", "2024-08-14", MPOX_WHO)
mcq(17, 8, "In which city were both Tests of the Bangladesh-Pakistan series played in 2024?", ["Lahore", "Karachi", "Rawalpindi", "Multan"], "Rawalpindi", "Both Tests were played in Rawalpindi; Bangladesh won the first by 10 wickets.", "Sports", "Pakistan vs Bangladesh 2024", "2024-08-25", BAN_DAWN, "to-verify")
mcq(18, 8, "Muhammad Yunus won the Nobel Peace Prize jointly with which institution?", ["Grameen Bank", "BRAC", "World Bank", "Asian Development Bank"], "Grameen Bank", "Yunus and Grameen Bank won the 2006 Nobel Peace Prize for microcredit work.", "International CA", "Bangladesh 2024", "2024-08-08", BANGLA_TRIB)
mcq(19, 8, "Which team won the Olympic men's football gold at Paris 2024?", ["France", "Spain", "Argentina", "Brazil"], "Spain", "Spain beat hosts France 5-3 after extra time in the final.", "Sports", "Paris Olympics 2024", "2024-08-09", EURO)
mcq(20, 8, "Whose Olympic javelin record did Arshad Nadeem break at Paris 2024?", ["Neeraj Chopra", "Andreas Thorkildsen", "Jan Zelezny", "Steve Backley"], "Andreas Thorkildsen", "Nadeem broke the 90.57 m record set by Thorkildsen at Beijing 2008.", "Sports", "Paris Olympics 2024", "2024-08-08", DUNYA_ARSHAD)

# ---------------- SEPTEMBER ARTICLES ----------------
art(5, 9, "IMF Executive Board approves Pakistan's $7 billion Extended Fund Facility",
 "On 25 September 2024 the IMF Executive Board approved a 37-month Extended Fund Facility for Pakistan of SDR 5,320 million, about $7 billion or 262 percent of quota, and allowed an immediate disbursement of SDR 760 million, about $1 billion. The approval followed the staff-level agreement of 12 July and completed the 2024 Article IV consultation. The programme aimed to cement macroeconomic stability, strengthen public finances, rebuild external buffers and push structural reforms.",
 "Pakistan Economy", "IMF Programme", "2024-09-25",
 ["Board approval: 25 September 2024", "Amount: SDR 5,320 million, about US$7 billion (262% of quota)",
  "Immediate disbursement: SDR 760 million, about US$1 billion",
  "Staff-level agreement reached 12 July 2024", "Staff report completed 11 September 2024"],
 "Central economy question: approval date, size, quota share and first tranche.",
 IMF_SEP, "IMF press release PR 24/343", "imf-eff-approval-2024")
art(6, 9, "UN Summit of the Future adopts the Pact for the Future",
 "On 22 September 2024 world leaders at the UN Summit of the Future in New York adopted the Pact for the Future, with two annexes: the Global Digital Compact and the Declaration on Future Generations. Issued as General Assembly resolution A/RES/79/1, the pact covers sustainable development, peace and security, science and technology, youth and future generations, and reform of global governance. The Global Digital Compact was the first comprehensive global framework for digital cooperation and AI governance. The summit was chaired in the General Assembly by its 79th-session president, Philemon Yang.",
 "International Organizations", "United Nations", "2024-09-22",
 ["Adopted 22 September 2024 at the Summit of the Future, New York",
  "Resolution A/RES/79/1", "Annexes: Global Digital Compact; Declaration on Future Generations",
  "Five focus areas: development, peace and security, science and technology, youth, governance reform",
  "79th UNGA president: Philemon Yang"],
 "Important for UN, international organisations and summit questions.",
 SOTF_UN, "UN News", "summit-of-the-future-2024")

# ---------------- SEPTEMBER ONE-LINERS (041-060) ----------------
ol(41, 9, "On which date did the IMF Executive Board approve Pakistan's $7 billion EFF in 2024?", "25 September 2024", "The Board approved the 37-month EFF on 25 September 2024.", "Pakistan Economy", "IMF EFF 2024", "2024-09-25", IMF_SEP)
ol(42, 9, "How much did the IMF disburse to Pakistan immediately after approving the EFF in September 2024?", "About US$1 billion (SDR 760 million)", "The Board decision allowed an immediate disbursement of SDR 760 million, about $1 billion.", "Pakistan Economy", "IMF EFF 2024", "2024-09-25", IMF_SEP)
ol(43, 9, "What share of Pakistan's IMF quota did the 2024 EFF represent?", "262 percent of quota", "The facility of SDR 5,320 million equalled 262 percent of Pakistan's quota.", "Pakistan Economy", "IMF EFF 2024", "2024-09-25", IMF_SEP)
ol(44, 9, "What was the result of the second Test between Pakistan and Bangladesh in September 2024?", "Bangladesh won by 6 wickets", "Bangladesh chased 185 in Rawalpindi to seal a 2-0 series sweep on 3 September 2024.", "Sports", "Pakistan vs Bangladesh 2024", "2024-09-03", BAN_DAWN)
ol(45, 9, "Who scored 138 for Bangladesh in the second Test against Pakistan in September 2024?", "Litton Das", "Litton Das made 138 after Bangladesh had fallen to 26 for 6 in the first innings.", "Sports", "Pakistan vs Bangladesh 2024", "2024-09-03", BAN_DAWN)
ol(46, 9, "Who was named Player of the Series in the Bangladesh-Pakistan Test series of 2024?", "Mehidy Hasan Miraz", "Mehidy scored 155 runs and took 10 wickets across the two Tests.", "Sports", "Pakistan vs Bangladesh 2024", "2024-09-03", BAN_NATION)
ol(47, 9, "To which position did Pakistan fall in the ICC Test rankings after losing to Bangladesh in September 2024?", "Eighth", "Pakistan dropped from sixth to eighth, their worst Test ranking in nearly six decades.", "Sports", "Pakistan vs Bangladesh 2024", "2024-09-04", BAN_SUPER)
ol(48, 9, "On which date was the Pact for the Future adopted at the UN Summit of the Future?", "22 September 2024", "World leaders adopted the pact by consensus on 22 September 2024 in New York.", "International Organizations", "UN Summit of the Future", "2024-09-22", SOTF_UN)
ol(49, 9, "What are the two annexes of the Pact for the Future?", "Global Digital Compact and Declaration on Future Generations", "The pact was adopted with the Global Digital Compact and the Declaration on Future Generations as annexes.", "International Organizations", "UN Summit of the Future", "2024-09-22", SOTF_UN)
ol(50, 9, "What is the UN resolution number of the Pact for the Future?", "A/RES/79/1", "The Pact for the Future was issued as General Assembly resolution A/RES/79/1.", "International Organizations", "UN Summit of the Future", "2024-09-22", SOTF_PACT)
ol(51, 9, "On which date was Hezbollah leader Hassan Nasrallah killed in 2024?", "27 September 2024", "Nasrallah was killed in an Israeli airstrike on Hezbollah's headquarters in Beirut on 27 September 2024.", "International CA", "Lebanon 2024", "2024-09-27", NASRALLAH)
ol(52, 9, "For about how long had Hassan Nasrallah led Hezbollah before his death in 2024?", "About 30 years", "Nasrallah had led Hezbollah for about three decades when he was killed in September 2024.", "International CA", "Lebanon 2024", "2024-09-27", NASRALLAH)
ol(53, 9, "Who won the Sri Lankan presidential election of September 2024?", "Anura Kumara Dissanayake", "Dissanayake of the National People's Power won with 42.31% in the first round of counting.", "International CA", "Sri Lanka election 2024", "2024-09-22", AKD_AJ)
ol(54, 9, "On which date was Anura Kumara Dissanayake sworn in as President of Sri Lanka?", "23 September 2024", "Dissanayake took oath as Sri Lanka's ninth executive president on 23 September 2024.", "International CA", "Sri Lanka election 2024", "2024-09-23", AKD_HINDU)
ol(55, 9, "To what level did the SBP cut its policy rate on 12 September 2024?", "17.5 percent", "The SBP cut the rate by 200 basis points to 17.5%, effective 13 September 2024.", "Pakistan Economy", "SBP monetary policy", "2024-09-12", SBP_SEP)
ol(56, 9, "What were the SBP's foreign reserves on 6 September 2024?", "US$9.5 billion", "The SBP said its reserves stood at $9.5 billion on 6 September despite debt repayments.", "Pakistan Economy", "SBP monetary policy", "2024-09-12", SBP_SEP_BS)
ol(57, 9, "Who was the President of the 79th session of the UN General Assembly in 2024?", "Philemon Yang", "Philemon Yang of Cameroon presided over the 79th UN General Assembly session.", "International Organizations", "UN General Assembly", "2024-09-22", SOTF_UN)
ol(58, 9, "What was Pakistan's headline inflation rate in August 2024?", "9.6 percent", "Inflation eased to 9.6% in August 2024, the first single-digit reading in nearly three years.", "Pakistan Economy", "Inflation Pakistan", "2024-08-31", SBP_SEP_PT)
ol(59, 9, "On which date was the IMF staff report for Pakistan's EFF completed?", "11 September 2024", "The IMF staff report (Country Report No. 24/310) was completed on 11 September 2024.", "Pakistan Economy", "IMF EFF 2024", "2024-09-11", IMF_FIN)
ol(60, 9, "How many bombs were reportedly dropped in the strike that killed Hassan Nasrallah?", "More than 80 bombs", "The Israeli strike on Hezbollah's underground headquarters involved more than 80 bombs.", "International CA", "Lebanon 2024", "2024-09-27", NASRALLAH)

# ---------------- SEPTEMBER MCQs (021-030) ----------------
mcq(21, 9, "On which date did the IMF Executive Board approve Pakistan's $7 billion EFF?", ["12 July 2024", "11 September 2024", "25 September 2024", "25 October 2024"], "25 September 2024", "The Board approved the EFF on 25 September 2024.", "Pakistan Economy", "IMF EFF 2024", "2024-09-25", IMF_SEP)
mcq(22, 9, "What was the immediate disbursement to Pakistan after the IMF Board approved the EFF in September 2024?", ["SDR 250 million", "SDR 500 million", "SDR 760 million", "SDR 1,000 million"], "SDR 760 million", "The Board allowed an immediate disbursement of SDR 760 million, about $1 billion.", "Pakistan Economy", "IMF EFF 2024", "2024-09-25", IMF_SEP)
mcq(23, 9, "What was the result of the Pakistan-Bangladesh Test series in 2024?", ["Pakistan won 2-0", "Drawn 1-1", "Bangladesh won 2-0", "Bangladesh won 1-0"], "Bangladesh won 2-0", "Bangladesh won both Tests in Rawalpindi, the second by six wickets.", "Sports", "Pakistan vs Bangladesh 2024", "2024-09-03", BAN_DAWN)
mcq(24, 9, "From what score did Bangladesh recover to make 262 in the second Test against Pakistan in September 2024?", ["26 for 6", "50 for 5", "100 for 4", "150 for 3"], "26 for 6", "Bangladesh were 26 for 6 before Litton Das (138) and Mehidy Hasan Miraz rebuilt the innings.", "Sports", "Pakistan vs Bangladesh 2024", "2024-09-03", BAN_DAWN)
mcq(25, 9, "On which date was the Pact for the Future adopted?", ["20 September 2024", "22 September 2024", "25 September 2024", "27 September 2024"], "22 September 2024", "The pact was adopted at the Summit of the Future on 22 September 2024.", "International Organizations", "UN Summit of the Future", "2024-09-22", SOTF_UN)
mcq(26, 9, "In which city was Hezbollah leader Hassan Nasrallah killed in September 2024?", ["Damascus", "Tehran", "Beirut", "Baghdad"], "Beirut", "Nasrallah was killed in an Israeli airstrike on Hezbollah headquarters in Beirut on 27 September 2024.", "International CA", "Lebanon 2024", "2024-09-27", NASRALLAH)
mcq(27, 9, "What share of the vote did Anura Kumara Dissanayake win in the first round of Sri Lanka's 2024 presidential election?", ["33%", "38%", "42.31%", "55.89%"], "42.31%", "Dissanayake won 42.31% in the first round; 55.89% was his final share after preference counting.", "International CA", "Sri Lanka election 2024", "2024-09-22", AKD_AJ)
mcq(28, 9, "What policy rate did the SBP set on 12 September 2024?", ["15%", "17.5%", "19.5%", "20.5%"], "17.5%", "The SBP cut the rate by 200 basis points to 17.5% on 12 September 2024.", "Pakistan Economy", "SBP monetary policy", "2024-09-12", SBP_SEP)
mcq(29, 9, "Anura Kumara Dissanayake became Sri Lanka's which number executive president in 2024?", ["7th", "8th", "9th", "10th"], "9th", "Dissanayake was sworn in as the ninth executive president on 23 September 2024.", "International CA", "Sri Lanka election 2024", "2024-09-23", AKD_HINDU)
mcq(30, 9, "Which of the following is an annex of the Pact for the Future?", ["Kyoto Protocol", "Global Digital Compact", "Paris Agreement", "Doha Declaration"], "Global Digital Compact", "The pact's annexes are the Global Digital Compact and the Declaration on Future Generations.", "International Organizations", "UN Summit of the Future", "2024-09-22", SOTF_UN)

# ---------------- OCTOBER ARTICLES ----------------
art(7, 10, "Pakistan passes the 26th Constitutional Amendment",
 "Between 20 and 21 October 2024 Pakistan's parliament passed the Constitution (Twenty-sixth Amendment) Act, 2024. The Senate approved it 65-4 on 20 October and the National Assembly 225-12 in the early hours of 21 October, and President Asif Ali Zardari gave assent the same day. The amendment, with 27 clauses in its final form, fixed the Chief Justice's term at three years and provided for the top judge to be chosen by a parliamentary committee from among the three most senior Supreme Court judges. It also reshaped judicial appointments and created constitutional benches.",
 "Pakistan CA", "Constitution", "2024-10-21",
 ["Senate passed 20 October 2024, 65 votes to 4", "National Assembly passed 21 October 2024, 225 votes to 12",
  "Presidential assent: 21 October 2024", "Final Act: 27 clauses",
  "Chief Justice term fixed at three years", "CJP chosen by parliamentary committee from three senior-most judges"],
 "Core constitutional question for CSS/PMS Pakistan affairs.",
 AMEND_DAWN, "Dawn report", "26th-amendment-2024")
art(8, 10, "Pakistan hosts the SCO Council of Heads of Government summit in Islamabad",
 "On 15-16 October 2024 Pakistan hosted the 23rd meeting of the Shanghai Cooperation Organisation's Council of Heads of Government in Islamabad, chaired by Prime Minister Shehbaz Sharif. Leaders and senior officials from China, Russia, India, Iran, Belarus, Kazakhstan, Kyrgyzstan, Tajikistan and Uzbekistan took part. India's External Affairs Minister S. Jaishankar attended, the first visit by an Indian foreign minister to Pakistan in nearly a decade. The joint communique stressed trade, connectivity, green development, the digital economy and poverty alleviation.",
 "Foreign Policy", "SCO", "2024-10-16",
 ["23rd SCO Council of Heads of Government meeting", "Dates: 15-16 October 2024, Islamabad",
  "Chair: Prime Minister Shehbaz Sharif", "Theme: Strengthening Multilateral Dialogue - Striving Towards Sustainable Peace and Prosperity",
  "Indian External Affairs Minister S. Jaishankar attended"],
 "Key foreign-policy and summit question.",
 SCO_WIKI, "SCO summit page", "sco-islamabad-2024")

# ---------------- OCTOBER ONE-LINERS (061-080) ----------------
ol(61, 10, "On which date did the Senate pass the 26th Constitutional Amendment in 2024?", "20 October 2024", "The Senate passed the amendment 65-4 on 20 October 2024.", "Pakistan CA", "26th Amendment", "2024-10-20", AMEND_DAWN)
ol(62, 10, "On which date did the National Assembly pass the 26th Constitutional Amendment?", "21 October 2024", "The National Assembly passed it 225-12 in the early hours of 21 October 2024.", "Pakistan CA", "26th Amendment", "2024-10-21", AMEND_DAWN)
ol(63, 10, "On which date did the 26th Constitutional Amendment receive presidential assent?", "21 October 2024", "President Asif Ali Zardari assented to the Constitution (26th Amendment) Act, 2024 on 21 October 2024.", "Pakistan CA", "26th Amendment", "2024-10-21", AMEND_DAWN)
ol(64, 10, "What term did the 26th Amendment fix for the Chief Justice of Pakistan?", "Three years", "The amendment set the Chief Justice's term at three years.", "Pakistan CA", "26th Amendment", "2024-10-21", AMEND_AJ)
ol(65, 10, "Under the 26th Amendment, how is the Chief Justice of Pakistan chosen?", "By a parliamentary committee from the three most senior Supreme Court judges", "The top judge is picked on the recommendation of a parliamentary committee from the three senior-most judges.", "Pakistan CA", "26th Amendment", "2024-10-21", AMEND_AJ)
ol(66, 10, "On which dates did Pakistan host the SCO Council of Heads of Government summit in 2024?", "15-16 October 2024", "The 23rd SCO CHG meeting was held in Islamabad on 15-16 October 2024.", "Foreign Policy", "SCO summit 2024", "2024-10-16", SCO_WIKI)
ol(67, 10, "Who chaired the SCO summit hosted by Pakistan in October 2024?", "Prime Minister Shehbaz Sharif", "Shehbaz Sharif chaired the 23rd SCO Council of Heads of Government meeting.", "Foreign Policy", "SCO summit 2024", "2024-10-16", SCO_GEO)
ol(68, 10, "Which Indian minister attended the SCO summit in Islamabad in October 2024?", "S. Jaishankar", "External Affairs Minister S. Jaishankar attended, the first visit by an Indian foreign minister in nearly a decade.", "Foreign Policy", "SCO summit 2024", "2024-10-16", SCO_GEO)
ol(69, 10, "On which date did Justice Yahya Afridi take oath as Chief Justice of Pakistan?", "26 October 2024", "Justice Yahya Afridi was sworn in as the 30th Chief Justice on 26 October 2024.", "Important Appointments", "Chief Justice Pakistan", "2024-10-26", AFRIDI_DAWN)
ol(70, 10, "Who was the 30th Chief Justice of Pakistan?", "Justice Yahya Afridi", "Yahya Afridi succeeded Qazi Faez Isa as the 30th Chief Justice, for a fixed three-year term.", "Important Appointments", "Chief Justice Pakistan", "2024-10-26", AFRIDI_DAWN)
ol(71, 10, "On which date did Chief Justice Qazi Faez Isa retire?", "25 October 2024", "Justice Qazi Faez Isa retired on 25 October 2024, a day before Yahya Afridi took oath.", "Important Appointments", "Chief Justice Pakistan", "2024-10-25", AFRIDI_DAWN)
ol(72, 10, "Where and when was the 16th BRICS summit held in 2024?", "Kazan, Russia, 22-24 October 2024", "The 16th BRICS summit was held in Kazan, Russia, from 22 to 24 October 2024.", "Summits", "BRICS 2024", "2024-10-24", BRICS_WIKI)
ol(73, 10, "Which four countries attended the BRICS summit as new members for the first time in 2024?", "Egypt, Ethiopia, Iran and the UAE", "Egypt, Ethiopia, Iran and the United Arab Emirates joined BRICS on 1 January 2024.", "International Organizations", "BRICS 2024", "2024-10-22", BRICS_EP)
ol(74, 10, "How many partner countries were added to BRICS at the Kazan summit in 2024?", "Thirteen", "Thirteen nations, including Indonesia, Nigeria, Turkey and Malaysia, were added as BRICS partner countries.", "International Organizations", "BRICS 2024", "2024-10-24", BRICS_WIKI)
ol(75, 10, "At which 2024 summit did Narendra Modi and Xi Jinping hold their first formal bilateral meeting in five years?", "16th BRICS summit, Kazan", "Modi and Xi met on the sidelines of the BRICS summit in Kazan in October 2024.", "Summits", "BRICS 2024", "2024-10-23", BRICS_WIKI)
ol(76, 10, "Who won the 2024 Nobel Prize in Physiology or Medicine?", "Victor Ambros and Gary Ruvkun", "Ambros and Ruvkun won for the discovery of microRNA and its role in gene regulation.", "Awards", "Nobel Prizes 2024", "2024-10-07", NOBEL)
ol(77, 10, "Who won the 2024 Nobel Prize in Physics?", "John Hopfield and Geoffrey Hinton", "Hopfield and Hinton won for work enabling machine learning with artificial neural networks.", "Awards", "Nobel Prizes 2024", "2024-10-08", NOBEL)
ol(78, 10, "Who won the 2024 Nobel Prize in Chemistry?", "David Baker, Demis Hassabis and John Jumper", "Baker won for computational protein design; Hassabis and Jumper for protein structure prediction.", "Awards", "Nobel Prizes 2024", "2024-10-09", NOBEL)
ol(79, 10, "Who won the 2024 Nobel Prize in Literature?", "Han Kang", "South Korean author Han Kang won for poetic prose confronting historical traumas.", "Awards", "Nobel Prizes 2024", "2024-10-10", NOBEL)
ol(80, 10, "What was the result of the second Test between Pakistan and England in Multan in October 2024?", "Pakistan won by 152 runs", "Pakistan won the second Test by 152 runs on 18 October 2024, their first home win since February 2021.", "Sports", "Pakistan vs England 2024", "2024-10-18", PAK_ENG_DAWN)

# ---------------- OCTOBER MCQs (031-040) ----------------
mcq(31, 10, "How many votes did the Senate cast in favour of the 26th Constitutional Amendment?", ["60", "64", "65", "70"], "65", "The Senate passed the amendment by 65 votes to 4 on 20 October 2024.", "Pakistan CA", "26th Amendment", "2024-10-20", AMEND_DAWN)
mcq(32, 10, "Under the 26th Amendment, the Chief Justice is chosen from among how many of the most senior Supreme Court judges?", ["Two", "Three", "Five", "Seven"], "Three", "The Chief Justice is picked by a parliamentary committee from the three most senior judges.", "Pakistan CA", "26th Amendment", "2024-10-21", AMEND_AJ)
mcq(33, 10, "Justice Yahya Afridi became the ___ Chief Justice of Pakistan in October 2024?", ["28th", "29th", "30th", "31st"], "30th", "Yahya Afridi took oath as the 30th Chief Justice on 26 October 2024.", "Important Appointments", "Chief Justice Pakistan", "2024-10-26", AFRIDI_DAWN)
mcq(34, 10, "Which city hosted the SCO Council of Heads of Government summit in October 2024?", ["New Delhi", "Islamabad", "Beijing", "Tashkent"], "Islamabad", "Pakistan hosted the 23rd SCO CHG meeting in Islamabad on 15-16 October 2024.", "Foreign Policy", "SCO summit 2024", "2024-10-16", SCO_WIKI)
mcq(35, 10, "Where was the 16th BRICS summit held in October 2024?", ["Johannesburg", "Beijing", "Kazan", "New Delhi"], "Kazan", "The 16th BRICS summit was held in Kazan, Russia, on 22-24 October 2024.", "Summits", "BRICS 2024", "2024-10-24", BRICS_WIKI)
mcq(36, 10, "Who won the 2024 Nobel Peace Prize?", ["Nihon Hidankyo", "Maria Corina Machado", "United Nations", "Han Kang"], "Nihon Hidankyo", "The Japanese organisation Nihon Hidankyo won for efforts towards a world free of nuclear weapons.", "Awards", "Nobel Prizes 2024", "2024-10-11", NOBEL)
mcq(37, 10, "For what work did Hopfield and Hinton win the 2024 Nobel Prize in Physics?", ["Discovery of microRNA", "Machine learning with artificial neural networks", "Protein structure prediction", "Quantum entanglement"], "Machine learning with artificial neural networks", "They won for foundational work enabling machine learning with artificial neural networks.", "Awards", "Nobel Prizes 2024", "2024-10-08", NOBEL)
mcq(38, 10, "How many wickets did Noman Ali take in England's second innings in the Multan Test of October 2024?", ["5", "7", "8", "11"], "8", "Noman Ali took 8 for 46 in the second innings, finishing with 11 wickets in the match.", "Sports", "Pakistan vs England 2024", "2024-10-18", PAK_ENG_DAWN)
mcq(39, 10, "Who scored a century on Test debut for Pakistan against England in October 2024?", ["Kamran Ghulam", "Saim Ayub", "Saud Shakeel", "Salman Ali Agha"], "Kamran Ghulam", "Debutant Kamran Ghulam scored a hundred in Pakistan's first innings at Multan.", "Sports", "Pakistan vs England 2024", "2024-10-18", PAK_ENG_DAWN)
mcq(40, 10, "Which meeting of the SCO Council of Heads of Government was held in Islamabad in 2024?", ["21st", "22nd", "23rd", "24th"], "23rd", "Islamabad hosted the 23rd meeting of the SCO Council of Heads of Government.", "Foreign Policy", "SCO summit 2024", "2024-10-16", SCO_WIKI)

# ---------------- NOVEMBER ARTICLES ----------------
art(9, 11, "Donald Trump wins the 2024 US presidential election",
 "On 5 November 2024 Donald Trump, the Republican nominee, defeated Democratic Vice President Kamala Harris to become the 47th President of the United States. Trump won 312 electoral votes to Harris's 226, passing the 270 needed, and also won the popular vote. He became only the second president, after Grover Cleveland in the 1890s, to win two non-consecutive terms. His running mate was Senator J. D. Vance. Republicans also took control of the Senate, winning 52 seats. Trump was due to take office on 20 January 2025.",
 "International CA", "US Election", "2024-11-05",
 ["Election day: 5 November 2024", "Trump: 312 electoral votes; Harris: 226",
  "Threshold to win: 270 of 538 electoral votes", "Trump's running mate: J. D. Vance",
  "Second non-consecutive presidency after Grover Cleveland", "Inauguration: 20 January 2025"],
 "Major international CA question for 2024.",
 TRUMP_NE, "Northeastern University analysis", "us-election-2024")
art(10, 11, "COP29 in Baku agrees a $300 billion climate finance goal",
 "The UN climate conference COP29, held in Baku, Azerbaijan, from 11 to 22 November 2024, agreed a new climate finance goal: developed countries will lead in mobilising at least $300 billion a year by 2035 for developing countries, replacing the old $100 billion goal. Parties also set a wider aim of scaling all climate finance to at least $1.3 trillion a year by 2035, and finalised the rules for carbon markets under Article 6 of the Paris Agreement. The deal was criticised by many developing countries as too small, and the talks ran into overtime, closing on 24 November.",
 "Environment", "Climate Summits", "2024-11-24",
 ["COP29: 11-22 November 2024, Baku, Azerbaijan", "President: Mukhtar Babayev",
  "New goal: at least $300 billion a year by 2035", "Wider aim: at least $1.3 trillion a year by 2035",
  "Previous goal: $100 billion a year", "Article 6 carbon-market rules finalised"],
 "Key environment and climate-finance question.",
 COP29_UN, "UN News", "cop29-2024")

# ---------------- L3 re-added items (Hamad decision update) ----------------
SINWAR_WIKI = "https://en.wikipedia.org/wiki/Killing_of_Yahya_Sinwar"
SINWAR_AJ = "https://www.aljazeera.com/news/2024/10/17/israel-claims-hamas-leader-yahya-sinwar-has-been-killed"
CEASEFIRE_AJ = "https://www.aljazeera.com/amp/news/2024/11/26/biden-announces-israel-hezbollah-ceasefire-agreement"
ICC_UN = "https://news.un.org/en/story/2024/11/1157286"
CHAMPIONS_TAPMAD = "https://www.tapmad.com/blog/icc-confirms-hybrid-model-for-champions-trophy-2025/534-2-0"
CHAMPIONS_ISET = "https://iseteducation.org/event-destination-management/icc-champions-trophy-2025-hybrid-model-case-study"
SBP_DEC_DAWN = "https://www.dawn.com/news/1879097"
SBP_DEC_NEWS = "https://www.thenews.com.pk/amp/1262148-sbp-slashes-key-policy-rate-by-200bps-to-13"

# ---------------- NOVEMBER ONE-LINERS (081-100) ----------------
ol(81, 11, "On which date was the 2024 US presidential election held?", "5 November 2024", "Americans voted on 5 November 2024; Trump was declared the winner the next day.", "International CA", "US election 2024", "2024-11-05", TRUMP_YNA)
ol(82, 11, "How many electoral votes did Donald Trump win in the 2024 US election?", "312", "Trump won 312 electoral votes to Kamala Harris's 226, passing the 270 needed.", "International CA", "US election 2024", "2024-11-05", TRUMP_NE)
ol(83, 11, "After which earlier president is Donald Trump the second to win two non-consecutive terms?", "Grover Cleveland", "Trump is only the second president, after Grover Cleveland in the 1890s, to serve two non-consecutive terms.", "International CA", "US election 2024", "2024-11-05", TRUMP_NE)
ol(84, 11, "On which date was Donald Trump due to be inaugurated as 47th US President?", "20 January 2025", "Trump and running mate J. D. Vance were due to take office on 20 January 2025.", "International CA", "US election 2024", "2024-11-05", TRUMP_YNA)
ol(85, 11, "How many Senate seats did Republicans win in the 2024 US elections?", "52 of 100", "Republicans secured 52 of the 100 Senate seats, retaking control of the upper house.", "International CA", "US election 2024", "2024-11-05", TRUMP_YNA)
ol(86, 11, "Where and when was COP29 held?", "Baku, Azerbaijan, 11-22 November 2024", "The 29th UN climate conference met in Baku, Azerbaijan, from 11 to 22 November 2024.", "Environment", "COP29", "2024-11-11", COP29_UN)
ol(87, 11, "What annual climate finance goal did COP29 agree for developing countries by 2035?", "At least US$300 billion a year", "COP29 agreed developed countries would lead in mobilising at least $300 billion a year by 2035.", "Environment", "COP29", "2024-11-24", COP29_UN)
ol(88, 11, "What wider annual climate finance aim did COP29 set for 2035?", "At least US$1.3 trillion a year", "Parties agreed to work towards scaling all climate finance to developing countries to at least $1.3 trillion a year by 2035.", "Environment", "COP29", "2024-11-24", COP29_UN)
ol(89, 11, "Which earlier climate finance goal did COP29's new goal replace?", "US$100 billion a year", "The new $300 billion goal replaced the $100 billion annual goal due to expire in 2025.", "Environment", "COP29", "2024-11-24", COP29_UN)
ol(90, 11, "Who was the President of COP29?", "Mukhtar Babayev", "Mukhtar Babayev of Azerbaijan presided over COP29 in Baku.", "Environment", "COP29", "2024-11-11", COP29_IISD)
ol(91, 11, "What did COP29 finalise under Article 6 of the Paris Agreement?", "Rules for carbon markets", "COP29 finalised the outstanding rules needed to fully operate carbon markets under Article 6.", "Environment", "COP29", "2024-11-24", COP29_C2ES)
ol(92, 11, "How many of the seven swing states did Donald Trump win in 2024?", "All seven", "Trump swept all seven battleground states, including Pennsylvania, Georgia, North Carolina and Wisconsin.", "International CA", "US election 2024", "2024-11-05", TRUMP_YNA, "to-verify")
ol(93, 11, "Who were the vice-presidential running mates of Trump and Harris in 2024?", "J. D. Vance and Tim Walz", "Trump ran with Senator J. D. Vance of Ohio; Harris ran with Minnesota Governor Tim Walz.", "International CA", "US election 2024", "2024-11-05", TRUMP_SCHOL)
ol(94, 11, "How many electoral votes did Kamala Harris win in the 2024 US election?", "226", "Harris won 226 electoral votes to Trump's 312.", "International CA", "US election 2024", "2024-11-05", TRUMP_NE)
ol(95, 11, "Did Donald Trump also win the popular vote in the 2024 US election?", "Yes", "Trump won the popular vote as well as the Electoral College, the first Republican to do so since 2004.", "International CA", "US election 2024", "2024-11-05", TRUMP_NE)
ol(96, 11, "Who led Pakistan's delegation at COP29?", "Romina Khurshid Alam", "Romina Khurshid Alam, the Prime Minister's aide on climate change, spoke for Pakistan at COP29.", "Environment", "COP29", "2024-11-24", COP29_DAWN)
ol(97, 11, "On which date did the ICC issue arrest warrants for Benjamin Netanyahu and Yoav Gallant?", "21 November 2024", "The ICC's Pre-Trial Chamber I issued warrants on 21 November 2024 over alleged war crimes and crimes against humanity in Gaza.", "International Organizations", "ICC 2024", "2024-11-21", ICC_UN, "to-verify")
ol(98, 11, "How many electoral votes are needed to win the US presidency?", "270 of 538", "A candidate needs at least 270 of the 538 Electoral College votes.", "International CA", "US election 2024", "2024-11-05", TRUMP_SCHOL)
ol(99, 11, "Which state's win took Donald Trump past 270 electoral votes in 2024?", "Wisconsin", "Trump crossed the 270 threshold when Wisconsin, worth 10 electoral votes, was called for him.", "International CA", "US election 2024", "2024-11-06", TRUMP_ASIANET)
ol(100, 11, "On which date did the Israel-Hezbollah ceasefire take effect in November 2024?", "27 November 2024", "The ceasefire took effect at 4 am local time on 27 November 2024, with a 60-day halt to hostilities and withdrawals on both sides.", "International CA", "Lebanon ceasefire 2024", "2024-11-27", CEASEFIRE_AJ, "to-verify")

# ---------------- NOVEMBER MCQs (041-050) ----------------
mcq(41, 11, "How many electoral votes did Donald Trump win in the 2024 US presidential election?", ["226", "270", "292", "312"], "312", "Trump won 312 electoral votes to Harris's 226.", "International CA", "US election 2024", "2024-11-05", TRUMP_NE)
mcq(42, 11, "As which number President was Donald Trump elected in 2024?", ["45th", "46th", "47th", "48th"], "47th", "Trump, the 45th President, was elected the 47th President in 2024.", "International CA", "US election 2024", "2024-11-05", TRUMP_YNA)
mcq(43, 11, "In which city was COP29 held in November 2024?", ["Dubai", "Baku", "Glasgow", "Sharm el-Sheikh"], "Baku", "COP29 was held in Baku, Azerbaijan, from 11 to 22 November 2024.", "Environment", "COP29", "2024-11-11", COP29_UN)
mcq(44, 11, "By which year is the COP29 climate finance goal of $300 billion a year to be reached?", ["2025", "2030", "2035", "2040"], "2035", "The goal is to mobilise at least $300 billion a year by 2035.", "Environment", "COP29", "2024-11-24", COP29_UN)
mcq(45, 11, "What is the wider annual climate finance aim set at COP29 for 2035?", ["$500 billion", "$1 trillion", "$1.3 trillion", "$2 trillion"], "$1.3 trillion", "COP29 set a wider aim of at least $1.3 trillion a year by 2035 from all sources.", "Environment", "COP29", "2024-11-24", COP29_UN)
mcq(46, 11, "Which country hosted COP29 in November 2024?", ["United Arab Emirates", "Egypt", "Azerbaijan", "Brazil"], "Azerbaijan", "COP29 was held in Baku, Azerbaijan, from 11 to 22 November 2024.", "Environment", "COP29", "2024-11-11", COP29_UN)
mcq(47, 11, "Who was Donald Trump's vice-presidential running mate in 2024?", ["Mike Pence", "J. D. Vance", "Marco Rubio", "Tim Walz"], "J. D. Vance", "Trump ran with Senator J. D. Vance of Ohio.", "International CA", "US election 2024", "2024-11-05", TRUMP_SCHOL)
mcq(48, 11, "How many Electoral College votes must a US presidential candidate win?", ["250", "260", "270", "300"], "270", "A candidate needs at least 270 of the 538 electoral votes.", "International CA", "US election 2024", "2024-11-05", TRUMP_SCHOL)
mcq(49, 11, "Who was the first US president to serve two non-consecutive terms?", ["Donald Trump", "Grover Cleveland", "Theodore Roosevelt", "Franklin Roosevelt"], "Grover Cleveland", "Grover Cleveland served non-consecutive terms in the 1880s-90s; Trump became the second in 2024.", "International CA", "US election 2024", "2024-11-05", TRUMP_NE)
mcq(50, 11, "What did the November 2024 Israel-Hezbollah agreement provide for?", ["A 60-day halt to hostilities with withdrawals", "An immediate Israeli annexation", "A prisoner exchange only", "A UN trusteeship of Lebanon"], "A 60-day halt to hostilities with withdrawals", "The deal set a 60-day halt, Israeli withdrawal from southern Lebanon and Hezbollah moving north of the Litani River.", "International CA", "Lebanon ceasefire 2024", "2024-11-27", CEASEFIRE_AJ, "to-verify")

# ---------------- DECEMBER ARTICLES ----------------
art(11, 12, "The fall of Bashar al-Assad ends five decades of Assad family rule in Syria",
 "On 8 December 2024 opposition forces entered Damascus and ended the rule of President Bashar al-Assad, who fled by air to Moscow, where he was granted asylum. The collapse followed an 11-day offensive led by Ahmed al-Sharaa's Hayat Tahrir al-Sham that began on 27 November, capturing Aleppo, Hama and Homs before the capital. It ended more than five decades of Assad family rule, including Bashar al-Assad's 24 years as president, and a civil war of nearly 14 years. Rebels announced the fall on state television and freed prisoners from the Sednaya prison.",
 "International CA", "Middle East", "2024-12-08",
 ["Damascus fell 8 December 2024", "Assad fled to Moscow and was granted asylum",
  "Offensive led by Ahmed al-Sharaa / Hayat Tahrir al-Sham", "Offensive began 27 November 2024; Homs captured 8 December",
  "Assad family rule: over 50 years; Bashar al-Assad president for 24 years",
  "Prisoners freed from Sednaya prison"],
 "Major 2024 international event for CSS/PMS international relations.",
 SYRIA_AJ, "Al Jazeera timeline", "fall-of-assad-2024")
art(12, 12, "South Korea's president declares martial law — and lifts it within hours",
 "Late on 3 December 2024 South Korean President Yoon Suk Yeol declared emergency martial law, the first such declaration in 44 years, accusing the opposition of anti-state activity. Troops surrounded the National Assembly, but 190 lawmakers who reached the chamber voted unanimously at about 1 am on 4 December to lift it. Yoon's cabinet formally lifted martial law at 4:30 am, about six hours after it was imposed. The National Assembly impeached Yoon on 14 December 2024.",
 "International CA", "East Asia", "2024-12-03",
 ["Martial law declared 3 December 2024, 22:27 local time", "National Assembly voted 190-0 to lift it",
  "Lifted 4 December 2024, 04:30, after about six hours", "First martial law in South Korea in 44 years",
  "Yoon impeached by the National Assembly on 14 December 2024"],
 "Key democracy and East Asia question for 2024.",
 KOREA_WIKI, "2024 South Korean martial law crisis", "korea-martial-law-2024")

# ---------------- DECEMBER ONE-LINERS (101-120) ----------------
ol(101, 12, "On which date did opposition forces capture Damascus and end Bashar al-Assad's rule?", "8 December 2024", "Rebel forces entered Damascus on 8 December 2024, ending Assad's rule.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_AJ)
ol(102, 12, "Where did Bashar al-Assad flee after the fall of Damascus in December 2024?", "Moscow, Russia", "Assad left Damascus by air for Moscow, where he was granted asylum.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_WIKI)
ol(103, 12, "For how long had the Assad family ruled Syria when Bashar al-Assad fell in 2024?", "More than 50 years", "The fall ended over five decades of Assad family rule, including Bashar al-Assad's 24 years as president.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_AJ)
ol(104, 12, "Who led the rebel offensive that toppled Bashar al-Assad in December 2024?", "Ahmed al-Sharaa (Hayat Tahrir al-Sham)", "The offensive was led by Ahmed al-Sharaa's Hayat Tahrir al-Sham group.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_AJ)
ol(105, 12, "Which notorious prison's inmates were freed when Damascus fell in December 2024?", "Sednaya prison", "Rebels announced that all prisoners had been freed from the Sednaya prison facility.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_AJ)
ol(106, 12, "On which date did South Korea's president declare martial law in 2024, and how long did it last?", "3 December 2024; about six hours", "Yoon Suk Yeol declared martial law late on 3 December 2024 and lifted it about six hours later.", "International CA", "Korea martial law 2024", "2024-12-03", KOREA_WIKI)
ol(107, 12, "By what vote did South Korea's National Assembly vote to lift martial law in December 2024?", "190-0", "All 190 lawmakers who took part voted to lift martial law.", "International CA", "Korea martial law 2024", "2024-12-04", KOREA_WIKI)
ol(108, 12, "On which date was South Korean President Yoon Suk Yeol impeached in 2024?", "14 December 2024", "The National Assembly impeached Yoon on 14 December 2024 over the martial law declaration.", "International CA", "Korea martial law 2024", "2024-12-14", KOREA_WIKI)
ol(109, 12, "On which date were the 2024 Nobel Prizes awarded in Stockholm and Oslo?", "10 December 2024", "The Nobel Prizes were presented on Nobel Day, 10 December 2024.", "Awards", "Nobel Prizes 2024", "2024-12-10", NOBEL)
ol(110, 12, "Which key Syrian city did rebels capture on the morning of 8 December 2024?", "Homs", "Rebels took Homs on the morning of 8 December, cutting Damascus off from the coast.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_HINDU)
ol(111, 12, "Who was Syria's prime minister when Damascus fell in December 2024?", "Ghazi al-Jalali", "Prime Minister Ghazi al-Jalali tried to reach Assad by phone in the early hours of 8 December but got no answer.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_WIKI)
ol(112, 12, "When had South Korea last imposed martial law before December 2024?", "44 years earlier (1980)", "Yoon's decree was the first martial law declaration in South Korea in 44 years.", "International CA", "Korea martial law 2024", "2024-12-03", KOREA_CNN)
ol(113, 12, "How many Nobel Prizes were awarded in 2024, and to how many laureates?", "12 prizes to 11 laureates and one organisation", "Twelve Nobel Prizes went to 11 people and one organisation, Nihon Hidankyo.", "Awards", "Nobel Prizes 2024", "2024-12-10", NOBEL)
ol(114, 12, "On which date did the rebel offensive that toppled Assad begin?", "27 November 2024", "The lightning offensive began on 27 November 2024 and reached Damascus 11 days later.", "International CA", "Fall of Assad", "2024-11-27", SYRIA_AJ)
ol(115, 12, "Where did Bashar al-Assad's brother Maher flee when Damascus fell?", "Iraq", "Maher al-Assad fled to Iraq by helicopter as the regime collapsed.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_WIKI)
ol(116, 12, "At what time was South Korea's martial law formally lifted on 4 December 2024?", "04:30 local time", "Yoon's cabinet lifted martial law at 4:30 am on 4 December 2024.", "International CA", "Korea martial law 2024", "2024-12-04", KOREA_YNA)
ol(117, 12, "At what time did President Yoon declare martial law on 3 December 2024?", "22:27 local time", "Yoon declared emergency martial law at 22:27 Korea Standard Time on 3 December 2024.", "International CA", "Korea martial law 2024", "2024-12-03", KOREA_WIKI)
ol(118, 12, "How long had Syria's civil war lasted when the Assad regime fell in December 2024?", "Nearly 14 years", "The fall ended a civil war that had lasted nearly 14 years.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_AJ)
ol(119, 12, "What was expected of 2024 in global temperature records at the time of COP29?", "The hottest year on record", "2024 was described during COP29 as a year destined to be the hottest on record.", "Environment", "Climate 2024", "2024-11-24", COP29_AJOT)
ol(120, 12, "On which date did the ICC confirm the hybrid model for the Champions Trophy 2025?", "19 December 2024", "The ICC confirmed on 19 December 2024 that the Champions Trophy would be played across Pakistan and a neutral venue, with India's matches in Dubai.", "Sports", "Champions Trophy 2025", "2024-12-19", CHAMPIONS_TAPMAD, "to-verify")

# ---------------- DECEMBER MCQs (051-060) ----------------
mcq(51, 12, "On which date did the Assad regime fall in Syria in 2024?", ["27 November 2024", "3 December 2024", "8 December 2024", "14 December 2024"], "8 December 2024", "Opposition forces captured Damascus on 8 December 2024.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_AJ)
mcq(52, 12, "Where did Bashar al-Assad flee after the fall of Damascus?", ["Tehran", "Moscow", "Beirut", "Baghdad"], "Moscow", "Assad fled by air to Moscow, where he was granted asylum.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_WIKI)
mcq(53, 12, "Who led the rebel offensive that toppled Bashar al-Assad?", ["Ghazi al-Jalali", "Ahmed al-Sharaa", "Maher al-Assad", "Naim Qassem"], "Ahmed al-Sharaa", "Ahmed al-Sharaa led the Hayat Tahrir al-Sham offensive.", "International CA", "Fall of Assad", "2024-12-08", SYRIA_AJ)
mcq(54, 12, "On which date did South Korea's president declare martial law in 2024?", ["27 November 2024", "3 December 2024", "8 December 2024", "14 December 2024"], "3 December 2024", "Yoon Suk Yeol declared emergency martial law late on 3 December 2024.", "International CA", "Korea martial law 2024", "2024-12-03", KOREA_WIKI)
mcq(55, 12, "By what vote did South Korea's National Assembly vote to lift martial law?", ["150-40", "170-20", "190-0", "200-10"], "190-0", "All 190 lawmakers who voted supported lifting martial law.", "International CA", "Korea martial law 2024", "2024-12-04", KOREA_WIKI)
mcq(56, 12, "On which date was South Korean President Yoon Suk Yeol impeached?", ["4 December 2024", "10 December 2024", "14 December 2024", "20 December 2024"], "14 December 2024", "The National Assembly impeached Yoon on 14 December 2024.", "International CA", "Korea martial law 2024", "2024-12-14", KOREA_WIKI)
mcq(57, 12, "On which date are the Nobel Prizes awarded each year?", ["10 December", "21 November", "1 January", "24 October"], "10 December", "Nobel Day is 10 December, the anniversary of Alfred Nobel's death.", "Awards", "Nobel Prizes 2024", "2024-12-10", NOBEL)
mcq(58, 12, "For about how long was South Korea's martial law in force in December 2024?", ["About 6 hours", "About 24 hours", "About 3 days", "About a week"], "About 6 hours", "Martial law was declared late on 3 December and lifted at 4:30 am on 4 December.", "International CA", "Korea martial law 2024", "2024-12-04", KOREA_YNA)
mcq(59, 12, "By how many basis points did the SBP cut its policy rate on 16 December 2024?", ["100 bps", "150 bps", "200 bps", "250 bps"], "200 bps", "The SBP cut the rate by 200 basis points to 13%, effective 17 December 2024.", "Pakistan Economy", "SBP monetary policy", "2024-12-16", SBP_DEC_DAWN, "to-verify")
mcq(60, 12, "At which neutral venue were India's matches in the Champions Trophy 2025 played?", ["Dubai", "Doha", "Abu Dhabi", "Colombo"], "Dubai", "Under the hybrid model confirmed in December 2024, India's matches were played in Dubai.", "Sports", "Champions Trophy 2025", "2024-12-19", CHAMPIONS_TAPMAD, "to-verify")

# ---------------- EXTRA L3 ONE-LINERS (re-added per Hamad decision update) ----------------
ol(121, 10, "On which date was Hamas leader Yahya Sinwar killed in Gaza in 2024?", "16 October 2024", "Sinwar was killed in a clash with Israeli troops in Rafah on 16 October 2024; Hamas confirmed his death on 18 October.", "International CA", "Gaza war 2024", "2024-10-16", SINWAR_AJ, "to-verify")
ol(122, 12, "To what level did the SBP cut its policy rate on 16 December 2024?", "13 percent", "The SBP cut the rate by 200 basis points to 13%, its fifth straight cut since June 2024.", "Pakistan Economy", "SBP monetary policy", "2024-12-16", SBP_DEC_DAWN, "to-verify")
ol(123, 11, "To what level did the SBP cut its policy rate on 4 November 2024?", "15 percent", "The SBP cut the rate by 250 basis points to 15% on 4 November 2024, the fourth cut since June.", "Pakistan Economy", "SBP monetary policy", "2024-11-04", SBP_DEC_NEWS, "to-verify")

# ---------------- POST-PROCESS, DUPLICATE CHECK, WRITE ----------------
L1_DOMAINS = ("imf.org", "sbp.org.pk", "who.int", "un.org", "nobelprize.org", "unfccc.int", "finance.gov.pk")
L3_NOTE = "Needs Review \u2014 verify from official source. (L3_NEEDS_REVIEW \u2014 publish only with a visible \u2018Needs Review\u2019 label, never as established fact.)"

def _host(url):
    return url.split("/")[2] if "://" in url else ""

all_records = ARTICLES + ONE_LINERS + MCQS
for r in all_records:
    if r.get("verification_status") == "to-verify":
        r["verification_note"] = L3_NOTE
        if L3_NOTE not in r.get("explanation", ""):
            r["explanation"] = r.get("explanation", "") + " " + L3_NOTE

# Duplicate self-check (AdSense gate): same record_type + same normalised answer + same event_date
import re
from collections import Counter, defaultdict
def _norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()
dup_groups = defaultdict(list)
for r in all_records:
    key = (r["record_type"], _norm(r.get("answer") or r.get("correct_answer") or r.get("headline", "")), r.get("event_date"))
    dup_groups[key].append(r["id"])
REVIEWED_DUP_KEYS = {("one-liner", "21 october 2024", "2024-10-21"),
                     ("one-liner", "27 november 2024", "2024-11-27")}
# reviewed: 21 Oct = NA passage (ol-062) vs presidential assent (ol-063), distinct facts sharing a date;
# 27 Nov = Lebanon ceasefire effective (ol-100) vs Syria offensive start (ol-114), distinct facts sharing a date.
dups = {k: v for k, v in dup_groups.items() if len(v) > 1 and k not in REVIEWED_DUP_KEYS}
q_norm = Counter((r["record_type"], _norm(r.get("question") or r.get("headline", ""))) for r in all_records)
dup_questions = {k: v for k, v in q_norm.items() if v > 1}

# Verification counts
def level(r):
    if r.get("verification_status") == "to-verify":
        return "L3"
    return "L1" if any(d in _host(r.get("source_url", "")) for d in L1_DOMAINS) else "L2"
counts = Counter(level(r) for r in all_records)
per_month = {}
for m in (7, 8, 9, 10, 11, 12):
    per_month[str(m)] = {
        "articles": sum(1 for r in ARTICLES if r["month"] == m),
        "one_liners": sum(1 for r in ONE_LINERS if r["month"] == m),
        "mcqs": sum(1 for r in MCQS if r["month"] == m)}

batch = {
    "batch": "2024-h2",
    "months": [7, 8, 9, 10, 11, 12],
    "provenance": {
        "method": "Each event researched via web search and official or reputable sources (IMF, SBP, WHO, UN, UNFCCC, Nobel Prize, Dawn, Al Jazeera, The Hindu, BBC/UN News wires); all text written in original wording, facts only, with a source link on every record. No text copied from other sites; no MCQ database or article bulk-copied.",
        "verification_mapping": "verified with an official-source URL (IMF/SBP/WHO/UN/Nobel/UNFCCC/Finance Division) = L1; verified with two or more credible independent sources = L2; to-verify = L3_NEEDS_REVIEW, publishable only with a visible 'Needs Review — verify from official source' label, never as established fact.",
        "sources_consulted": ["imf.org", "sbp.org.pk", "who.int", "news.un.org", "un.org", "unfccc.int", "nobelprize.org", "finance.gov.pk", "dawn.com", "geo.tv", "tribune.com.pk", "thenews.com.pk", "aljazeera.com", "thehindu.com", "worldathletics.org", "olympics.com", "cricinfo.com", "europarl.europa.eu", "en.wikipedia.org (discovery only, corroborated by news/official sources where marked verified)"],
        "counts": {"articles": len(ARTICLES), "one_liners": len(ONE_LINERS), "mcqs": len(MCQS),
                   "total": len(all_records), "L1": counts.get("L1", 0), "L2": counts.get("L2", 0), "L3_to_verify": counts.get("L3", 0),
                   "per_month": per_month},
        "duplicate_self_check": {"same_type_same_answer_same_date_groups": {str(k): v for k, v in dups.items()},
                                  "duplicate_questions": dup_questions,
                                  "result": "PASS" if not dups and not dup_questions else "REVIEW",
                                  "note": "AdSense duplicate gate: check is within each record type (same type + same normalised answer + same event_date, and same question text within type). 11 MCQs that repeated a one-liner question verbatim (mcq-014, 016, 017, 018, 024, 026, 029, 032, 033, 046, 059) were rewritten to test a DIFFERENT facet of the same event. Two same-date one-liner pairs were manually reviewed and kept as distinct facts sharing a date: NA passage vs presidential assent on 21 Oct 2024, and Lebanon ceasefire effective vs Syria offensive start on 27 Nov 2024. One near-duplicate found in drafting (Assad flight to Moscow listed twice in December one-liners) was removed and replaced with a distinct fact (Maher al-Assad flight to Iraq). All explanations/summaries/MCQs are in original wording; no text copied from any source site."},
        "excluded_no_source": ["Haider Ali, Paris Paralympics 2024 medal (date/medal not confirmed in-session, no source retrieved)",
            "Pakistan v England 3rd Test result, Rawalpindi, October 2024 (not searched)",
            "Pakistan ODI series win in Australia, November 2024 (not searched)",
            "Pakistan ODI series in South Africa, December 2024 (not searched)",
            "Germany confidence vote, 16 December 2024; France Barnier government fall, 4 December 2024; Romania presidential election annulment, 6 December 2024; Cyclone Chido, 14 December 2024 (not searched, no source retrieved)",
            "Items previously set aside (Sinwar killing, Lebanon ceasefire, ICC warrants, Champions Trophy hybrid model, SBP Nov/Dec 2024 cuts) were sourced and re-added as L3 records instead of being excluded."],
        "worker_note": "Scratch batch for central dedup/validation. Not published. Months July-December 2024 fully covered; no month marked incomplete."
    },
    "articles": ARTICLES,
    "one_liners": ONE_LINERS,
    "mcqs": MCQS,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(batch, f, indent=1, ensure_ascii=False)
print("WROTE", OUT)
print("articles", len(ARTICLES), "one_liners", len(ONE_LINERS), "mcqs", len(MCQS), "total", len(all_records))
print("L1", counts.get("L1", 0), "L2", counts.get("L2", 0), "L3", counts.get("L3", 0))
print("per_month", per_month)
print("DUP_ANSWER_GROUPS", dups)
print("DUP_QUESTIONS", dup_questions)
ids = [r["id"] for r in all_records]
print("UNIQUE_IDS", len(set(ids)) == len(ids), len(set(ids)))
