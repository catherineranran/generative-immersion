"""Field extraction for the generative immersion overview research landscape
(adapted from the extraction code of Ranran's other literature maps).

Everything here is rule-based and works only from bibliographic metadata
(Semantic Scholar, Crossref, OpenAlex) and the abstract. A field that the abstract
does not state is set to "n/a"; nothing is inferred beyond the text. Standard library only.
"""
import re
import unicodedata

NA = "n/a"


def abstract_text(inv):
    """Rebuild an abstract from OpenAlex's abstract_inverted_index."""
    if not inv:
        return ""
    pos = [(i, w) for w, ix in inv.items() for i in ix]
    return " ".join(w for _, w in sorted(pos))


def clean_abstract(a):
    """Crossref abstracts come as JATS XML: strip tags and a leading 'Abstract'."""
    a = re.sub(r"<[^>]+>", " ", a or "")
    a = re.sub(r"\s+", " ", a).strip()
    return re.sub(r"^(abstract|summary)\s*[:.]?\s+", "", a, flags=re.I)


def has(pat, s):
    return re.search(pat, s or "", re.I) is not None


# ---------------------------------------------------------------- relevance
SKIP_TYPES = {"erratum", "paratext", "peer-review", "supplementary-materials", "dataset", "software",
              "study-registration", "book-review", "letter", "editorial", "reference-entry", "data-paper",
              "other", "dissertation", "retraction", "News", "LettersAndComments", "Editorial"}
STOP = re.compile(r"\b(dan|terhadap|pengaruh|yang|dengan|untuk|pada|siswa|analisis|de la|del|para|und|der|die|"
                  r"des|les|et|una|el|em|dos|kepada|mahasiswa|sebagai|dalam|van|het|een|realidad|virtuale|"
                  r"virtuelle|réalité|realidade)\b", re.I)
# the situation side: immersive, virtual or generated situations
IMM = (r"virtual reality|\bVR\b|\bXR\b|extended reality|mixed reality|augmented reality|immersive|"
       r"virtual (environment|world|human|agent|character|patient|avatar|classroom|city|crowd|interviewer|audience)|"
       r"avatar|metaverse|head-mounted|\bHMD\b|presence|embodied (conversational )?agent|conversational agent|"
       r"virtual humans?|digital humans?|non-player character|\bNPCs?\b|simulated patient|standardi[sz]ed patient|"
       r"embodiment|body ownership|proteus effect|CAVE")
GEN = (r"generative (AI|artificial|model|agent|adversarial)|large language model|\bLLMs?\b|\bGPT|ChatGPT|"
       r"diffusion model|text-to-(image|video|3D|speech)|image generat|video generat|deepfake|deep fake|"
       r"synthetic (face|voice|speech|image|video|media|stimul)|AI-generated|AI generated|speech synthesis|"
       r"voice clon|text-to-speech|\bTTS\b|neural radiance|gaussian splat|procedural (content )?generation|"
       r"world model|generative agents?|silicon (sample|subject)|simulated participants|GAN\b|StyleGAN|"
       r"Stable Diffusion|DALL|Midjourney|Sora\b|foundation model")
HUMAN = (r"participants|psycholog|behavio|experiment|users?\b|user study|people|perception|perceiv|trust|"
         r"learning|learners|students|patients|therapy|therapeutic|treatment|training|trainee|social|emotion|"
         r"empathy|moral|attitude|memory|cognit|presence|realism|human|survey|interview|evaluation|"
         r"crime|offend|police|court|jur(y|or)|eyewitness|legal|anxiety|stress|communication|conversation")
OFF = (r"medical imag|segmentation|radiolog|\bMRI\b|\bCT\b scan|tumou?r|protein|molecul|drug discovery|genom|"
       r"surgical robot|autonomous driving|lidar|point cloud compression|wireless|5G|6G|network slicing|edge computing|"
       r"blockchain|cryptocurrenc|power grid|battery|antenna|semiconductor|remote sensing|satellite|crop|"
       r"code generation|program synthesis|software engineering|compiler|SQL|benchmark for|question answering|"
       r"machine translation|named entity|sentiment analysis|stock|financ|supply chain|manufactur|digital twin|"
       r"fault|anomaly detection|intrusion|malware|"
       r"virtual machine|virtual memory|virtual private|virtual screening|virtual (power|inertia)|virtual network|"
       r"deepfake detection|detecting deepfakes|forgery detection|face anti-?spoof|watermark|"
       r"presence of (bacteria|virus|cancer)|presence-absence|species|ecolog(ical)? niche|"
       r"avatar (therapy )?for schizophrenia trial protocol")


OFF_T = (r"detector|spoof|forensic|recogni(s|z|t)|classif|expos(e|ing) deep ?fake|unmask|fingerprint|attribution|"
         r"source tracing|spotting|obstruct|forgery|defend|prevent unauthori|inversion|embed images|latent space|"
         r"face swap|reenactment|de-?identification|image quality|image processing|challenge 20|blizzard|\bHMM|"
         r"DNN-based|end-to-end speech|articulatory|coarticulation|zero resource|diversity measure|saliency|"
         r"ophthalmolog|dermatolog|retinal|incremental learning|contrastive|self-supervised|GUI agents|recommend|"
         r"search user|materials science|OpenFOAM|scientific discovery|idea generation|fact-checking|as-a-judge|"
         r"post-training|data scaling|prompt injection|zooming|logistics|fleet|authentication|mice|\brats?\b|"
         r"zebrafish|primate|traffic scenario|transportation|spelling|scene understanding|retracted|telepsychology|"
         r"triage|nutrition|dialysis|IoMT|diagnosis|monitoring|semantic communication|deployment framework|"
         r"transmission|toxicity|instruction data|semantic graph|deep ?fake (video |image |face |audio |voice )?detection|"
         r"detecting deep ?fakes?|deep learning|\bCNN|LSTM|data augmentation|"
         r"segment|benchmark|dataset|corpus|"
         r"neuroprosthe|neural decod|brain-computer|BCI\b|EEG-based|USMLE|licensing exam|board exam|exam(ination)? performance|"
         r"edge|wireless|network|reinforcement learning|robot (control|manipulation|navigation)|autonomous|"
         r"compression|rendering|real-time render|super-resolution|denois|inpainting|upsampl|codec|latency|"
         r"pre-?trained transformer|instruction tuning|fine-?tuning|alignment|hallucination|reasoning|tokeni|"
         r"pose estimation|motion capture|tracking|SLAM|reconstruction|point cloud|mesh|"
         r"writing|essay|plagiar|academic integrity|programming|coding|software|"
         r"cancer|tumou?r|surgical|surgery|radiolog|pathology|dental|stroke rehab|gait|balance|cybersickness model|"
         r"reverse engineer|hyperparameter|resume|recruitment|brand|loyalty|customer|consumer|marketing|retail|"
         r"sensors|side-channel|attack|privacy leak|smart cit|urolog|cycloserine|alprazolam|pharmac|supply|industr")
# a generated situation or medium (as opposed to text-only chatbot use)
SITU = (r"agent|simulat|role-?play|patient|virtual|avatar|character|persona|voice|speech|image|video|face|3D|scene|"
        r"world|stimul|participants|human (behaviou?r|samples?|subjects|participants)|social|conversation|game|"
        r"immersive|metaverse|deepfake|synthetic|presence|embodi")


HUMAN_T = (r"human|people|person|percept|perceiv|social|trust|psycholog|behavio|persua|memor|attitude|credib|belie|"
           r"empath|emotion|affect|participant|users?\b|listener|viewer|audience|experiment|effects? of|impact|realism|"
           r"realistic|learn|educat|simulat|agents?\b|persona|societ|patient|training|therap|health|clinical|presence|"
           r"immersi|virtual|avatar|character|interact|conversation|dialog|communicat|role|game|story|narrative|creativ|"
           r"ethic|harm|polit|disinformation|misinformation|news|journalism|decept|fool|awareness|concern|regulat|wrong|"
           r"threat|stimul|psychometric|survey|opinion|subjects|cogniti|science|scientist|norms?\b|cooperat|bias")


def relevant(t, a, wtype, lang=None):
    """Rule-based first pass for search hits: is the work about immersive or generated situations
    with people (or as instruments for research on people)? The title must name the immersive or
    generative side; text-only chatbot use and purely technical work are left out. The hand review
    (excluded.txt) removes what this lets through."""
    x = t + " . " + a
    if not t or (wtype in SKIP_TYPES) or (lang not in ("en", None)):
        return False
    if len(STOP.findall(t)) >= 2:
        return False
    if has(OFF, t) or has(OFF_T, t):
        return False
    imm, gen = has(IMM, t), has(GEN + r"|language models?|generative", t)
    if not (imm or gen):
        return False
    if gen and not imm and not has(SITU, t):
        return False  # e.g. students' perceptions of ChatGPT, model releases
    if gen and not imm and not has(HUMAN_T, t):
        return False  # technical generative work without people (foundations come in by name or citations)
    return has(HUMAN, x)


# ------------------------------------------------------------------- themes
THEMES = [  # id, label, strand  (strand: vr | gen | app | bridge)
    ("presence", "Presence, immersion & embodiment", "vr",
     "What makes a virtual situation feel real: presence and place illusion, plausibility, immersion, body ownership and the Proteus effect."),
    ("vrtool", "Immersive VR as a research tool: ecological validity & experimental control", "vr",
     "Immersive virtual environments as a method for psychology and the behavioural sciences: realistic situations under experimental control, and how far behaviour in VR matches behaviour outside it."),
    ("vhuman", "Virtual humans, avatars & social presence", "vr",
     "Responses to virtual people: agents and avatars, social presence, social influence by virtual humans and nonverbal behaviour in shared virtual space."),
    ("llmagent", "Language models & generative agents", "gen",
     "Large language models and the agents built on them: generative agents with memory and plans, multi-agent social simulation and role-play."),
    ("eca", "Embodied conversational agents & LLM-driven virtual humans", "gen",
     "Conversational virtual humans and characters whose speech and behaviour are generated, from early embodied conversational agents to LLM-driven characters in VR and XR."),
    ("voice", "Generated voices & speech", "gen",
     "Synthetic and cloned voices and text-to-speech: how people perceive, trust and respond to generated speech."),
    ("scene", "Generated images, scenes & 3D worlds", "gen",
     "Text-to-image, text-to-3D and world generation for virtual environments, and generative design of immersive scenes."),
    ("video", "Generated video, faces & deepfakes", "gen",
     "Synthetic faces, generated video and deepfakes, and their effects on perception, memory and persuasion."),
    ("convo", "Conversation practice & communication training", "app",
     "Practising conversations with virtual or AI-driven partners: simulated patients, interviews, negotiation, public speaking and difficult conversations."),
    ("therapy", "Therapy, mental health & well-being", "app",
     "Immersive and generated situations in assessment and treatment: VR exposure therapy, avatar therapy, social skills and well-being interventions."),
    ("edu", "Education & language learning", "app",
     "Immersive and AI-generated learning situations in schools, universities and language learning."),
    ("healthtrain", "Health care & professional training", "app",
     "Simulation-based training for health care, safety and the workplace, with virtual or generated scenarios."),
    ("social", "Social & moral psychology", "app",
     "Social and moral behaviour in immersive situations: empathy and perspective-taking, prejudice, prosocial behaviour, moral dilemmas and conformity."),
    ("crimlegal", "Criminology & legal research", "app",
     "Virtual and generated situations in research on crime and justice: offender decision-making, bystanders, policing, eyewitnesses and courtrooms."),
    ("culture", "Culture, heritage, games & places", "app",
     "Generated and immersive situations in museums, heritage, tourism, games, narrative and the design of places."),
    ("stimval", "Validity of generated stimuli", "bridge",
     "Whether AI-generated stimuli (faces, voices, scenes, videos, agents) can stand in for real or hand-made ones in research, and how to validate them."),
    ("silicon", "LLMs as simulated participants & research assistants", "bridge",
     "Language models that simulate human respondents (silicon samples), replicate experiments or help build study materials, and the limits of doing so."),
    ("ethics", "Ethics, disclosure & trust", "bridge",
     "Ethical questions raised by immersive and generated situations: deception, disclosure of AI, consent, harm, manipulation and trust."),
]
THEME_STRAND = {t[0]: t[2] for t in THEMES}

# area codes of the scoping review (research-landscape/studies.json) -> theme
AREA_THEME = {
    "School and university education": "edu", "Language learning": "edu",
    "Mental health, well-being, and health behavior": "therapy",
    "Social interaction and communication": "convo",
    "Health care training and patient education": "healthtrain",
    "Professional, safety, and workplace training": "healthtrain",
    "Cultural heritage, museums, and tourism": "culture", "Games, narrative, and entertainment": "culture",
    "Environments, places, and navigation": "culture", "Other": "social",
}
CRIM = (r"\bcrim|offend|offence|offense|police|policing|law enforcement|forensic|eyewitness|witness|court|jur(y|or)|"
        r"legal|justice|prison|inmate|victim|bystander|burglar|theft|shoplift|violence|harass|bully|fraud|scam|"
        r"interrogat|investigative interview|suspect")
SOCMOR = (r"moral|empathy|empathic|perspective-taking|prejudice|stereotyp|bias|racis|prosocial|helping|altruis|"
          r"conformity|obedien|social influence|intergroup|discriminat|dehumani|trolley|ethical decision")
CONVO = (r"conversation|communicat|interview|negotiat|public speaking|presentation skills|simulated patient|"
         r"standardi[sz]ed patient|virtual patient|role-?play|dialogue|counsel|breaking bad news|feedback")


CRIM_T = (r"\bcrim|offend|offence|offense|police|policing|law enforcement|forensic psych|eyewitness|witness|courtroom|"
          r"\bcourts?\b|jur(y|or)|legal|justice|prison|inmate|victim|burglar|theft|shoplift|harass|bully|fraud|scam|"
          r"interrogat|investigative interview|suspect|domestic violence|intimate partner|violent incident|child abus")
THERAPY = (r"therap|exposure|phobia|anxiety|PTSD|psychosis|schizophren|depress|mental health|well-?being|psychiatr|"
           r"treatment|clinical psychology|pain|autis|ADHD|eating disorder|addict|craving|substance|rehabilitat|mindful|"
           r"distressing voices|hallucination|paranoi|delusion|self-critic|body image|dementia patients")
LLMAGENT = (r"generative agents?|LLM-?based (autonomous )?agents?|language model[- ]based (\w+ )?agents?|language agents?|"
            r"multi-?agents?|agent-?based model|agent societ|societ(y|ies) of|social simulation|simulacra|role-?play|"
            r"WarAgent|CAMEL|AutoGen|agent simulations?|humanoid agents|lyfe agents|AgentSociety|"
            r"few-shot learners|foundation models|role play")
EDU = (r"educat|classroom|\bstudents?\b|\bteach|school|universit|\bcourses?\b|language learning|second language|\bL2\b|"
       r"vocabulary|tutor|pedagog|\blearning\b|e-learning|instruction|science lab|\bSTEM\b|anatomy|learners")
CULTURE = (r"museum|heritage|touris|\bgames?\b|gaming|gameplay|narrative|\bstor(y|ies)\b|storytelling|entertainment|"
           r"architect|urban|\bplaces?\b|navigat|journalism|\bnews\b|theme park|\bart\b|music|\bfilms?\b|movie|cinema|"
           r"exhibition|religio|climate|conservation|nonfiction")
HEALTHTRAIN = (r"nurs|medical (students|education|training)|health professions|surgical|surgery|clinician|physician|"
               r"resuscitat|cardiopulmonary|\bCPR\b|health ?care (training|education)|safety training|firefight|"
               r"emergency|workplace|occupational|vocational|military|pilot training|aviation|paramedic|"
               r"interprofessional|clinical (skills|reasoning|decision)|sepsis|deterioration")
CONVO_T = (r"public speaking|job interview|interview(er)? (training|skills)|negotiat|communication (skills|training)|"
           r"simulated patient|standardi[sz]ed patient|virtual patients?|history[- ]taking|counsel|breaking bad news|"
           r"difficult conversation|social coaching|social skills training|interpersonal effectiveness|conversation practice")
VIDEO_T = (r"deep ?fakes?|synthetic (face|video|media)|talking (head|face)|video generat|text-to-video|\bGANs?\b|StyleGAN|"
           r"AI-generated faces|AI-synthesi[sz]ed faces|AI faces|synthetic faces|face (image )?(generation|synthesis)|"
           r"human video|motion video|image2video|indistinguishable from real faces|hyperrealism")
VOICE_T = r"voice|speech|text-to-speech|\bTTS\b|vocal|prosod|\baudio\b(?! description)|WaveNet|speaker|co-speech"
SCENE_T = (r"text-to-(image|3D)|image (generation|synthesis)|3D (scene|world|content|asset|model|textures?)|scene "
           r"(generation|layout)|layout|world (generation|models?)|diffusion|NeRF|neural radiance|gaussian splat|"
           r"procedural|generated (environment|world|scene|content|images?)|text-to-world|text-driven|360|metaverse|"
           r"generative AI|generative artificial|AI-generated|music|DreamFusion|Magic3D|DreamBooth|GLIDE|CLIP latents|"
           r"zero-shot text|adversarial networks?|image synthesis|natural image")
PRESENCE_T = (r"presence|place illusion|plausibility|immersion|body ownership|embodiment|virtual body|proteus|"
              r"self-avatar|full-body|full body|rubber hand|out-of-body|body (transfer|swapping|illusion)|being there|"
              r"telepresence|transformed self|illusion of|very long arm|belly size|human tails|doppelganger")
VHUMAN_T = (r"avatars?|agents?\b|virtual humans?|digital humans?|social presence|virtual (other|people|crowds?|audience|"
            r"characters?)|crowds|proxemic|nonverbal|gaze|interpersonal distance|uncanny|embodied (conversational )?agent|"
            r"social responses to computers|mindlessness")
SILICON = (r"silicon (sample|subject|sampling)|simulat(e|ed|ing) (\w+ )?(human|participants|respondents|subjects|survey|"
           r"opinions?|psychological|multiple humans)|replicat\w* (\w+ ){0,3}(experiments?|studies|findings)|homo silicus|"
           r"turing experiment|out of one, many|synthetic (participants|respondents|personas)|replace human participants|"
           r"algorithmic fidelity|social science experiments|social desirability bias|psychometric|(using|in) psychology|"
           r"cognitive psychology|machine psychology|personality traits in|scientists? and subjects|social science research|"
           r"improve social science|computational social science|LLM simulations|did not involve human subjects|"
           r"generated persona|simulations? of debates|simulate human behavior|economic agents")


def theme_for(t, a, venue="", area=None):
    """Theme from the title. area: the scoping review's application area, for seed studies."""
    # bridge themes first: they cut across the others
    if not area and has(SILICON, t) and has(GEN + r"|language models?|LLMs?|\bAI\b", t):
        return "silicon"
    if has(r"ethic|disclos|consent|deceptive|\bharms?\b|privacy|moral concern|responsible|transparen|risks? to|"
           r"misportray|label|wrong of|regulation|safe, ethical", t) and has(IMM + "|" + GEN + r"|virtual|\bAI\b", t) \
            and not area:
        return "ethics"
    if has(r"stimul(i|us)|validat|face (database|set)|stimulus set|hyperreal|real or (fake|AI)|human or (AI|machine)|"
           r"perceived (realism|authenticity)|perceptual scaling|match real|not \(yet\)", t) \
            and has(GEN + r"|AI faces|voice clones|AI-generated|generative", t):
        return "stimval"
    if area:
        if has(CRIM_T, t):
            return "crimlegal"
        if has(SOCMOR, t) and area in ("Social interaction and communication", "Other"):
            return "social"
        return AREA_THEME.get(area, "social")
    if has(CRIM_T, t) and not has(r"cardiac|CPR|resuscitat|forensic chemist|future chemists", t):
        return "crimlegal"
    if has(LLMAGENT, t) and not has(r"patient|tutor|student|nurs|medical|classroom", t):
        return "llmagent"
    for th, pat in (("therapy", THERAPY), ("convo", CONVO_T), ("healthtrain", HEALTHTRAIN), ("edu", EDU),
                    ("video", VIDEO_T), ("voice", VOICE_T)):
        if has(pat, t):
            return th
    if has(SCENE_T, t):
        return "scene"
    if has(CULTURE, t):
        return "culture"
    if has(SOCMOR + r"|persua|belie|conspira|attitude|evacuation|route choice|exit choice", t):
        return "social"
    if has(PRESENCE_T, t):
        return "presence"
    if has(r"conversational agent|embodied conversational|virtual (human|character|agent)|digital human|non-player|"
           r"\bNPC|chatbot|dialogue system|LLM|language model|GPT", t) and has(
            IMM + r"|embodied|character|avatar|virtual|digital human", t):
        return "eca"
    if has(VHUMAN_T, t):
        return "vhuman"
    if has(r"generative|language model|LLM|GPT|AI-generated|synthetic", t):
        return "llmagent" if has(r"agent|simulat|language model|LLM|GPT", t) else "scene"
    return "vrtool"


# --------------------------------------------------------------- extraction
def paper_type(t, a, wtype):
    x = t + " . " + a
    if has(r"meta-analy|meta analy", x):
        return "meta-analysis"
    if wtype == "review" or has(r"systematic review|scoping review|literature review|narrative review|"
                                r"a review\b|review of (the )?(research|literature|evidence)|^review", t) or \
            has(r"we review|this review|this paper reviews|reviews the literature", a):
        return "review"
    emp = has(r"participants|respondents|\bsample\b|\bN\s*=|\bn\s*=|experiment|survey|questionnaire|interview|"
              r"focus group|data (from|were)|we (found|tested|examined|analy[sz]ed|observed|conducted)|"
              r"results (show|indicate|suggest|revealed)|randomi[sz]ed|footage|incidents|cohort|longitudinal|subjects|"
              r"conditions?\b|helping was|were (more|less) likely", a)
    theo = has(r"\btheor|conceptual|framework|we argue|this (article|essay|chapter|paper) (argues|proposes|"
               r"discusses|outlines|explores)|commentary|critique|legal analysis|doctrin|perspective", x)
    if emp:
        return "empirical"
    if theo or wtype in ("book", "book-chapter"):
        return "theoretical"
    return NA if not a else "theoretical"


METHODS = [
    ("Meta-analysis", r"meta-analy|meta analy"),
    ("Systematic/scoping review", r"systematic review|scoping review|systematic literature"),
    ("RCT", r"randomi[sz]ed controlled|randomi[sz]ed control trial|cluster[- ]randomi[sz]ed|\bRCT\b"),
    ("Experiment", r"experiment|randomly assigned|random assignment|manipulat|between-subjects|within-subjects"),
    ("Virtual reality", r"virtual reality|\bVR\b|immersive virtual|head-mounted"),
    ("CCTV / video observation", r"CCTV|surveillance (camera|footage)|video footage|camera footage|video recordings"),
    ("Field observation", r"field (study|experiment|observation)|naturalistic observ|systematic social observation|"
                          r"observational study|observed in"),
    ("Vignette", r"vignette|scenario"),
    ("Survey", r"survey|questionnaire|self-report"),
    ("Longitudinal", r"longitudinal|waves|panel data|follow-up|prospective"),
    ("Qualitative", r"interview|focus group|qualitative|thematic analysis|ethnograph"),
    ("Content analysis", r"content analysis|tweets|posts|comments on"),
    ("Social network analysis", r"social network analysis|peer nomination|network analysis|SIENA|stochastic actor|friendship networks?|network data"),
    ("Simulation / modelling", r"agent-based|simulation model|computational model"),
    ("Legal / doctrinal analysis", r"criminal law|legal analysis|legislat|doctrin|statut"),
    ("Program evaluation", r"program evaluation|evaluat(e|ed|ion) (of )?(a |the )?(\w+ ){0,3}(program|programme|"
                           r"training|intervention|campaign)"),
    ("Economic game / cheating task", r"die[- ]roll|dice|coin[- ]?(flip|toss)|matrix task|sender-receiver|deception game|"
                                      r"public goods game|prisoner's dilemma|ultimatum|dictator game|cheating game|"
                                      r"reporting task|mind game"),
    ("Space-time budget", r"space-time budget|time diary|experience sampling|ecological momentary"),
]


def methods(t, a):
    x = t + " . " + a
    out = [m for m, p in METHODS if has(p, x)]
    return " · ".join(out[:4]) if out else NA


POP = [
    ("college students", r"college|undergraduate|university students|campus|student-athletes|fraternity|sorority"),
    ("adolescents", r"adolescen|high school|middle school|secondary school|teen|youth|grades? [6-9]|grades? 1[0-2]"),
    ("children", r"\bchildren\b|elementary|primary school|kindergarten|preschool|grades? [1-5]\b"),
    ("employees", r"employees|workers|workplace|nurses|staff|coworkers"),
    ("military", r"military|soldiers|army|navy|air force|cadets"),
    ("residents", r"residents|households|neighbou?rhood"),
    ("offenders", r"offenders|burglars|inmates|prisoners|incarcerated"),
    ("online adults", r"MTurk|Mechanical Turk|Prolific|online panel|crowdsourc"),
    ("general population", r"nationally representative|representative sample|general population|adults"),
    ("public incidents (CCTV)", r"CCTV|camera footage|video footage|surveillance footage"),
]
NUM = r"(\d{1,3}(?:[,   ]\d{3})+|\d+)"
UNITS = (r"participants|students|adolescents|adults|respondents|children|undergraduates|youths?|individuals|men|"
         r"women|residents|incidents|episodes|schools|videos|bystanders|employees|subjects|pupils|people|"
         r"households|interactions|conflicts|cases|studies|articles|effect sizes|samples|offenders|burglars|"
         r"teenagers|girls|boys|parents|teachers|nurses|soldiers|cadets|users|posts|tweets|events")


def sample(a):
    if not a:
        return NA
    n = None
    m = re.search(r"\b[Nn]\s*=\s*" + NUM, a)
    if m:
        n = m.group(1)
    m2 = re.search(NUM + r"\s+(?:\w+[- ]){0,3}?(" + UNITS + r")\b", a)
    unit = None
    if m2:
        val = int(re.sub(r"\D", "", m2.group(1)))
        if not (1900 <= val <= 2030) or "," in m2.group(1):
            if n is None:
                n = m2.group(1)
            unit = m2.group(2)
    pop = [p for p, pat in POP if has(pat, a)]
    parts = []
    if n:
        parts.append("N = " + re.sub(r"[   ]", ",", n) + (" " + unit if unit and unit not in
                                                                    ("participants",) else ""))
    if pop:
        parts.append(", ".join(pop[:2]))
    return "; ".join(parts) if parts else NA


RESULT = (r"\b(results?|findings?|found|find|show(s|ed|n)?|indicate[sd]?|suggest(s|ed)?|reveal(s|ed)?|"
          r"demonstrat(e|es|ed)|associated|predict(s|ed)?|increas(e|ed|es)|reduc(e|ed|es)|more likely|less likely|"
          r"conclude|evidence that|support(s|ed)? (the|our)|effect(s)? (of|on)|was related|were related|"
          r"we argue|we propose|this (article|paper|chapter|essay) (argues|proposes))\b")
METHODY = r"\b(we aimed|this study aimed|(is|are) predicted to|little (empirical )?evidence|between \w+ \d+, \d{4}|" \
          r"we (conducted|recruited|surveyed|used|collected)|participants (were|completed)|data (were|was) " \
          r"collected|this study (aims|aimed|examines|examined|investigates)|the (aim|purpose|goal) of)\b"


def sentences(a):
    a = re.sub(r"^(abstract|summary)\s*[:.]?\s+", "", a.strip(), flags=re.I)
    s = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", a.strip())
    return [x.strip() for x in s if len(x.strip()) > 25]


def findings(a, maxlen=330):
    """1-2 sentences taken verbatim from the abstract's results/conclusion part."""
    if not a:
        return NA
    ss = sentences(a)
    if not ss:
        return NA
    scored = []
    for i, s in enumerate(ss):
        sc = (2 if has(RESULT, s) else 0) - (2 if has(METHODY, s) else 0) + i / max(len(ss), 1)
        if has(r"^(background|objective|purpose|aims?|method)s?:", s):
            sc -= 3
        scored.append((sc, i, s))
    best = sorted(scored, reverse=True)
    if best[0][0] < 1:
        return NA
    pick = sorted(best[:2], key=lambda z: z[1])
    out = " ".join(s for _, _, s in pick)
    if len(out) > maxlen:
        out = best[0][2]
        if len(out) > maxlen:
            out = out[:maxlen].rsplit(" ", 1)[0] + " …"
    return re.sub(r"^(results?|findings|conclusions?)\s*[:.]\s*", "", out, flags=re.I)


def summary(a, maxlen=420):
    if not a:
        return NA
    ss = sentences(a)
    out = ""
    for s in ss:
        if len(out) + len(s) > maxlen and out:
            break
        out += (" " if out else "") + s
    return out[:maxlen + 80]


DISC = [
    ("Criminology & law", r"crim|delinquen|justice|policing|police|forensic|offender|victimology|\blaw\b|legal|court|jury"),
    ("Communication", r"communication|media psychology|journalism|new media|cyberpsychology, behavior|presence: teleoperators|"
                      r"PRESENCE|media|human communication"),
    ("Education", r"education|teacher|learning|language learning|computers & education|instruction|ReCALL|CALL\b|tutor"),
    ("Health", r"health|medicine|medical|nurs|clinical|psychiatr|therapy|patient|surgery|pediatric|JMIR|BMJ|lancet|"
               r"simulation in healthcare|rehabilitat|pain"),
    ("Computing & HCI", r"computer|computing|CHI|ACM|IEEE|informatics|human factors|interaction|visualization|graphics|"
                        r"virtual reality|robot|intelligent|artificial intelligence|machine|language processing|"
                        r"\bAI\b|arxiv|neural|conference|proceedings|multimodal|agents|UIST|SIGGRAPH|cyberworld"),
    ("Psychology", r"psycholog|personality|social behavior|cognition|emotion|behaviou?r|nature human|brain|neuro|"
                   r"perception|consciousness|psychon|affect"),
    ("Multidisciplinary", r"nature|science|PNAS|proceedings of the national|PLOS ONE|scientific reports|royal society|"
                          r"frontiers in|heliyon|sage open"),
]


def discipline(venue, field):
    for d, p in DISC:
        if has(p, venue or ""):
            return d
    f = " ".join(field) if isinstance(field, list) else (field or "")
    for d, p in (("Psychology", r"Psychology"), ("Computing & HCI", r"Computer|Engineering"),
                 ("Health", r"Medicine|Health"), ("Education", r"Education"), ("Criminology & law", r"Law"),
                 ("Communication", r"Sociology|Political")):
        if has(p, f):
            return d
    return NA


# ---------- author names ----------
# Family names keep their particles (van Gelder, de Gelder, van der Ploeg, Di Nucci).
# Order of sources: Crossref "family" field (when the DOI has one), then the
# OpenAlex raw author name in "Family, Given" form, then a particle-aware split of
# the OpenAlex display name. Names in all capitals are put in normal case.
PARTICLES = {"van", "von", "der", "den", "de", "del", "della", "delle", "di", "da", "dal", "dos", "das", "do",
             "du", "la", "le", "lo", "ter", "ten", "te", "zu", "vom", "zur", "dei", "degli", "het", "van't", "'t", "op", "in", "y"}


def _plain(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()


def fixcase(s):
    def w(t):
        letters = [c for c in t if c.isalpha()]
        if len(letters) >= 2 and all(c.isupper() for c in letters):
            return "-".join(x[:1].upper() + x[1:].lower() if x else x for x in t.split("-"))
        return t
    return " ".join(w(t) for t in (s or "").split(" ")).replace("i\u0307", "i")


def split_display(n):
    t = n.split()
    if not t:
        return "?"
    i = len(t) - 1
    while i > 1 and _plain(t[i - 1]) in PARTICLES:
        i -= 1
    return " ".join(t[i:])


def norm_display(n):
    """'Carlisle, Riley' -> ('Riley Carlisle', 'Carlisle'); 'Jean-Louis van Gelder' -> (same, None)."""
    n = (n or "").strip()
    if "," in n:
        f, g = [x.strip() for x in n.split(",", 1)]
        if f and g and not re.search(r"ph\.?d|dba|\bmd\b|\bjr", g.lower()):
            return fixcase(g + " " + f), fixcase(f)
        n = f
    return fixcase(n), None


def _respell(fam, dt):
    """Use the display-name spelling (accents, capitals) when it is the same name.
    Hyphens follow the given family name."""
    fam = unicodedata.normalize("NFC", fam)
    D = unicodedata.normalize("NFC", " ".join(dt))
    key = _plain(fam.replace("-", " "))
    n = len(fam)
    for s in range(0, len(D) - n + 1):
        if s and D[s - 1] not in " -":
            continue
        seg = D[s:s + n]
        if _plain(seg.replace("-", " ")) == key and (s + n == len(D) or D[s + n] in " -"):
            return fixcase("".join(fc if fc in " -" else sc for sc, fc in zip(seg, fam)))
    return fam


def _crossref_family(a, disp):
    fam = re.sub(r"\s+", " ", (a.get("family") or "").strip())
    if not fam or "," in fam:
        return None
    g = (a.get("given") or "").split()
    pre = []
    while g and _plain(g[-1]) in PARTICLES and g[-1][:1].islower():
        pre.insert(0, g.pop())
    if pre:
        fam = " ".join(pre) + " " + fam
    dt, ft = disp.split(), fam.split()
    if dt and _plain(ft[0]) not in PARTICLES:
        idx = [k for k, x in enumerate(dt) if _plain(x) == _plain(ft[-1])]
        if idx:
            k = idx[-1] - len(ft) + 1
            pre = []
            while k - 1 > 0 and _plain(dt[k - 1]) in PARTICLES:
                pre.insert(0, dt[k - 1]); k -= 1
            if pre:
                fam = " ".join(pre) + " " + fam
    ft = fam.split()
    while len(ft) > 1 and re.match(r"^[A-Za-z]\.?$", ft[0]):
        ft = ft[1:]
    if len(ft) > 1 and dt and (_plain(dt[0]) in [_plain(x) for x in ft] or any(re.match(r"^[A-Z]\.$", x) for x in ft)):
        return None  # Crossref put given names into the family field
    return " ".join(ft)


def family_name(disp, raw="", crossref=None, i=0):
    """Family name for one author. disp is already normalised (see norm_display)."""
    dt = disp.split()
    for a in ([crossref[i]] if crossref and i < len(crossref) else []) + [a for j, a in enumerate(crossref or []) if j != i]:
        fm = _crossref_family(a, disp)
        if not fm:
            continue
        toks = [_plain(x) for x in fm.replace("-", " ").split()]
        key = " ".join(toks)
        dw = _plain(disp).split()  # display words; hyphenated words stay whole
        tail = any(" ".join(dw[-m:]).replace("-", " ") == key for m in range(1, len(dw) + 1))
        head = any(" ".join(dw[:m]).replace("-", " ") == key for m in range(1, len(dw)))  # family first: "Sun Ping"
        if head and not tail and caps_family(raw) and caps_family(raw) != toks[0]:
            head = False
        if tail or head:
            fm = _respell(fm, dt)
            k = len(fm.split())
            if k > 1 and _plain(fm.split()[0]) not in PARTICLES:
                idx = [s for s in range(len(dt)) if _plain(" ".join(dt[s:s + k]).replace("-", " ")) == _plain(fm.replace("-", " "))]
                if idx and idx[0] > 0 and all(re.match(r"^[A-Z]\.?$", x) for x in dt[:idx[0]]):
                    break  # "D. Lynn Hawkins": Lynn is a given name
            return fixcase(fm)
    return _raw_or_split(disp, raw)


def caps_family(raw):
    """In 'ZHOU Yanyun' or 'Fatih ARSLAN' the all-capitals token is the family name."""
    t = (raw or "").split()
    caps = [x for x in t if len([c for c in x if c.isalpha()]) >= 2 and x.isupper()]
    return _plain(caps[0]) if len(caps) == 1 and len(t) > 1 else ""


def _raw_or_split(disp, raw):
    dt = disp.split()
    if raw and "," in raw:
        rf = raw.split(",")[0].strip()
        rt = [_plain(x) for x in rf.split()]
        if rf and dt and rt[-1] in _plain(disp).replace("-", " ").split() + [_plain(dt[-1])] and len(rt) <= 3 and (len(rt) == 1 or _plain(dt[0]) not in rt):
            return _respell(fixcase(rf), dt)
    return split_display(disp)


def author_fields(authorships, crossref=None):
    """authors (short), authors_full and author_sort from OpenAlex authorships (+ Crossref authors)."""
    disp, fams = [], []
    for i, au in enumerate(authorships or []):
        name = (au.get("author") or {}).get("display_name") or au.get("raw_author_name") or ""
        if not name.strip():
            continue
        d, comma_fam = norm_display(name)
        disp.append(d)
        if len(fams) < 3:
            fams.append(comma_fam or family_name(d, au.get("raw_author_name") or "", crossref, i))
    if not fams:
        return NA, NA, ""
    short = fams[0] if len(disp) == 1 else (fams[0] + " & " + fams[1] if len(disp) == 2 else fams[0] + " et al.")

    def sk(f):
        t = f.split()
        while len(t) > 1 and _plain(t[0]) in PARTICLES:
            t = t[1:]
        return _plain(" ".join(t))
    full = ", ".join(disp[:12]) + (" et al." if len(disp) > 12 else "")
    return short, full, " ".join(sk(f) for f in fams)


def crossref_work(doi):
    """Crossref record for a DOI, or None. Plain anonymous request; no e-mail address is sent."""
    import urllib.request, urllib.parse, json
    try:
        req = urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi),
                                     headers={"User-Agent": "research-landscape-overview/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["message"]
    except Exception:
        return None


def _dp(x):
    try:
        return [int(v) for v in x["date-parts"][0] if v]
    except Exception:
        return []


PREPRINT_PREFIXES = ("10.21428/", "10.31234/", "10.31235/", "10.31219/", "10.17605/", "10.2139/", "10.5281/",
                     "10.21203/", "10.48550/", "10.2196/preprints", "10.20944/", "10.1101/", "10.32942/", "10.35542/")


def is_preprint_doi(doi):
    return (doi or "").lower().startswith(PREPRINT_PREFIXES)


def published_doi(cr):
    """Journal DOI that a preprint record points to (Crossref relation), or None."""
    rel = (cr or {}).get("relation") or {}
    for k in ("is-preprint-of", "is-version-of"):
        for x in rel.get(k, []):
            if x.get("id-type") == "doi" and not is_preprint_doi(x.get("id")):
                return x["id"].lower()
    return None


def _iso(d):
    return "-".join("%02d" % v if i else str(v) for i, v in enumerate(d))


def _today():
    import datetime
    return datetime.date.today().isoformat()


def citation_year(cr, fallback, today=None):
    """Year as cited: the journal issue year (Crossref published-print), else Crossref issued,
    else OpenAlex. OpenAlex often gives the online-first or preprint year instead.
    A date still in the future (an issue announced for next year) is not used."""
    today = today or _today()
    for k in ("published-print", "issued"):
        d = _dp((cr or {}).get(k))
        if d and _iso(d) <= today:
            return d[0]
    return fallback


def first_date(cr, fallback, today=None):
    """Date the published version first appeared (Crossref issued), used for "New this week" order.
    Replaces an OpenAlex date that is older than the published version (a preprint date)."""
    today = today or _today()
    d = _dp((cr or {}).get("issued"))
    if not d or _iso(d) > today:
        return fallback
    iso = _iso(d)
    return iso if not fallback or fallback[:4] < iso[:4] else fallback




def authors_from(cr_authors, s2_authors):
    """authors (short), authors_full and author_sort. Crossref names first (they keep particles:
    "van Gelder"), Semantic Scholar names otherwise. Names in capitals are put in normal case."""
    disp, fams = [], []
    for a in cr_authors or []:
        fam = re.sub(r"\s+", " ", (a.get("family") or "").strip())
        giv = (a.get("given") or "").strip()
        if not fam:
            if a.get("name"):
                disp.append(fixcase(a["name"])); fams.append(fixcase(a["name"]))
            continue
        g = giv.split()
        pre = []
        while g and _plain(g[-1]) in PARTICLES and g[-1][:1].islower():
            pre.insert(0, g.pop())
        fam = " ".join(pre + [fam])
        disp.append(fixcase((" ".join(g) + " " + fam).strip())); fams.append(fixcase(fam))
    if not disp:
        for a in s2_authors or []:
            n = (a.get("name") or "").strip()
            if n:
                d, cf = norm_display(n)
                disp.append(d); fams.append(cf or split_display(d))
    if not fams:
        return NA, NA, ""
    short = fams[0] if len(disp) == 1 else (fams[0] + " & " + fams[1] if len(disp) == 2 else fams[0] + " et al.")

    def sk(f):
        t = f.split()
        while len(t) > 1 and _plain(t[0]) in PARTICLES:
            t = t[1:]
        return _plain(" ".join(t))
    full = ", ".join(disp[:12]) + (" et al." if len(disp) > 12 else "")
    return short, full, " ".join(sk(f) for f in fams[:3])


def pid(s2):
    """Short stable ID for a paper: S + Semantic Scholar CorpusId."""
    return "S%s" % s2["externalIds"]["CorpusId"]


S2_TYPE = {"Review": "review", "MetaAnalysis": "review", "Book": "book", "BookSection": "book-chapter",
           "Editorial": "editorial", "LettersAndComments": "letter", "News": "News"}


def s2_wtype(s2):
    t = s2.get("publicationTypes") or []
    for k in ("Editorial", "LettersAndComments", "News", "MetaAnalysis", "Review", "Book", "BookSection"):
        if k in t:
            return S2_TYPE[k]
    return "article"


def record(s2, cr=None, theme=None, area=None, abstract=None):
    """Turn a Semantic Scholar paper (+ its Crossref record) into a papers.json record (refs filled later)."""
    t = re.sub(r"\s+", " ", (s2.get("title") or "")).strip()
    if cr and cr.get("title"):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cr["title"][0])).strip() or t
    a = abstract if abstract is not None else (s2.get("abstract") or clean_abstract((cr or {}).get("abstract")))
    venue = ((cr or {}).get("container-title") or [None])[0] or (s2.get("journal") or {}).get("name") or s2.get("venue") or ""
    venue = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", venue)).strip()
    th = theme or theme_for(t, a, venue, area)
    doi = ((cr or {}).get("DOI") or (s2.get("externalIds") or {}).get("DOI") or "").lower() or None
    short, full, sortkey = authors_from((cr or {}).get("author"), s2.get("authors"))
    year = citation_year(cr, s2.get("year"))
    arx = (s2.get("externalIds") or {}).get("ArXiv")
    url = ("https://doi.org/" + doi) if doi else (("https://arxiv.org/abs/" + arx) if arx else
                                                  "https://www.semanticscholar.org/paper/" + s2["paperId"])
    return {
        "id": pid(s2),
        "doi": doi,
        "url": url,
        "title": t,
        "year": year,
        "date": first_date(cr, s2.get("publicationDate") or (str(s2["year"]) if s2.get("year") else None)),
        "authors": short,
        "authors_full": full,
        "author_sort": sortkey,
        "journal": venue or NA,
        "discipline": discipline(venue, [f.get("category") for f in (s2.get("s2FieldsOfStudy") or [])]),
        "type": paper_type(t, a, s2_wtype(s2)),
        "method": methods(t, a),
        "sample": sample(a),
        "findings": findings(a),
        "summary": summary(a),
        "theme": th,
        "strand": THEME_STRAND[th],
        "era": "classic" if (year or 0) < 2018 else "recent",
        "cites": s2.get("citationCount") or 0,
        "key": False,
    }
