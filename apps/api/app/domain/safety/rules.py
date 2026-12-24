"""Red-flag rules RF-01 to RF-27 (draft, pending clinician review).

Plain-language triggers and sources are listed in docs/SAFETY.md. Phrases are regular
expressions matched as whole words against normalised text (see text.normalize):
negative contractions are expanded, so write "can not", "does not", "will not".
"""

from app.domain.safety.models import Action, PhraseGroup, Rule

A911 = frozenset({Action.CALL_911})
A911_ER = frozenset({Action.CALL_911_OR_ER})
AER = frozenset({Action.ER})

# ---- shared phrase groups -------------------------------------------------------

FAINT: PhraseGroup = (
    r"faint(ed|ing)?",
    r"(passed|pass|passing) out",
    r"black(ed|ing)? out",
    r"(lost|losing|loss of) consciousness",
    r"unconscious",
    r"collapsed",
    r"behosh",
)

CONFUSION_WORD: PhraseGroup = (r"confus(ed|ion)",)

FACE_ARM_SPEECH: PhraseGroup = (
    r"face (is )?(drooping|droopy|droops|drooped)",
    r"(drooping|droopy) face",
    r"face droop",
    r"one side of (my |his |her |their )?face( is)? (drooping|droopy|numb|weak|fallen)",
    r"(mouth|smile) (is )?(crooked|uneven|lopsided|drooping)",
    r"(arm|leg) (is |feels |went )?(suddenly )?(weak|numb|drifting|limp)",
    r"(sudden )?weakness (in|on) (my |one |the )?(arm|leg|side)",
    r"(one|left|right) side of (my |the )?body (is |feels )?(weak|numb)",
    r"can not (lift|raise|move) (my |one |his |her )?(arm|leg)",
    r"slurr?(ed|ing)",
    r"(can not|unable to|trouble|difficulty) (speak|speaking|talk|talking) "
    r"(properly|clearly|right)",
    r"words (are )?(coming out )?(wrong|jumbled|garbled)",
    r"strange speech",
    r"talking (funny|strangely|gibberish)",
)

BALANCE_VISION: PhraseGroup = (
    r"(lost|losing|loss of) (my )?balance",
    r"can not (walk|stand) (straight|properly)",
    r"(lost|losing|loss of) (my )?(vision|sight)",
    r"(can not|unable to) see (out of )?(one|my) eye",
    r"blurr?(ed|y) vision",
    r"double vision",
    r"vision (is |went )?(blurry|blurred|gone|dark)",
    r"(sudden )?blindness",
)

SUDDEN_HEADACHE: PhraseGroup = (
    r"(sudden|suddenly) (and )?(severe|very bad|terrible|intense|extreme|worst) headache",
    r"(severe|terrible|intense|extreme) headache (that )?(came on |started )?"
    r"(suddenly|out of nowhere|all of a sudden)",
    r"worst headache (of|in) my life",
    r"thunderclap headache",
)

CHEST: PhraseGroup = (
    r"chest (pain|pains|pressure|tightness|discomfort|heaviness|ache|hurts|is hurting|hurting"
    r"|is paining|paining|feels tight|feels heavy|is tight|is heavy|squeezing)",
    r"pain in (my |the )?chest",
    r"(tight|heavy|squeezing|crushing) (feeling in (my |the )?)?chest",
    r"(seene|chest|chhati) (mein|me|mai) dard",
    r"heart (pain|is paining|hurts)",
)

BREATHING: PhraseGroup = (
    r"(difficulty|trouble|problem|problems|struggling|hard|difficult) (in |with )?"
    r"(breathing|to breathe)",
    r"breathing (problem|difficulty|is hard|is difficult)",
    r"(can not|could not|unable to|not able to|can barely) breathe",
    r"(short|shortness) of breath",
    r"breathless(ness)?",
    r"gasping( for air)?",
    r"(blue|bluish|purple) (lips|fingernails|nails|face)",
    r"(lips|nails|fingernails) (are |turning |look )?(blue|bluish|purple)",
    r"gurgling",
    r"wheez(e|ing)",
    r"can not (speak|talk) in (full )?sentences",
    r"(can not|could not) catch (my )?breath",
    r"saans (nahi|nahin) (aa|le pa) (rahi|raha|rha|rhi)",
    r"saans (lene )?(mein|me|mai) (dikkat|takleef|taklif|problem)",
)

CHEST_COMPANION: PhraseGroup = (
    r"(arm|jaw|back|neck|shoulder) (pain|ache|hurts|is hurting|is paining)",
    r"pain (in|down) (my |the )?(left |right )?(arm|jaw|back|neck|shoulder)",
    r"sweat(ing|y)",
    r"cold sweat",
    r"clammy",
    r"nause(a|ous)",
    r"(vomiting|throwing up)",
    *BREATHING,
)

FEVER: PhraseGroup = (
    r"fever(ish)?",
    r"(high |raised )?temperature",
    r"bukh(a|aa)r",
    r"febrile",
    r"(10[0-9]|3[89])(\.[0-9])? ?(°|degrees?)( ?[fc])?",
)

SEIZURE: PhraseGroup = (
    r"seizures?",
    r"seizing",
    r"convuls(ion|ions|ing|ed)",
    r"(having|had|is having) (a )?fits?",
    r"fitting",
    r"mirgi",
    r"epileptic (fit|attack)",
)

DIABETES: PhraseGroup = (
    r"diabet(es|ic)",
    r"type (1|2|one|two) diabetes",
    r"insulin",
    r"blood sugar",
    r"sugar (patient|level|levels|reading)",
    r"glucose",
    r"sugar (is|was|of|at)",
)

# ---- rules ----------------------------------------------------------------------

RULES: tuple[Rule, ...] = (
    Rule(
        "RF-01",
        A911,
        ((FACE_ARM_SPEECH,),),
        ("CDC stroke signs", "AHA stroke signs"),
    ),
    Rule(
        "RF-02",
        A911,
        ((BALANCE_VISION, FACE_ARM_SPEECH + SUDDEN_HEADACHE + CONFUSION_WORD),),
        ("CDC stroke signs",),
    ),
    Rule("RF-03", A911, ((SUDDEN_HEADACHE,),), ("CDC stroke signs",)),
    Rule("RF-04", A911, ((CHEST,),), ("AHA heart attack signs", "MedlinePlus emergencies")),
    Rule("RF-05", A911, ((CHEST, CHEST_COMPANION),), ("AHA heart attack signs", "NHLBI")),
    Rule("RF-06", A911, ((BREATHING,),), ("MedlinePlus breathing difficulties",)),
    Rule(
        "RF-07",
        A911,
        (
            (
                (
                    r"(swelling|swollen|swelled up|swelling up) (of |in |on )?(my |the |his |her )?"
                    r"(face|lips?|tongue|throat|eyes?|mouth)",
                    r"(face|lips?|tongue|throat|eyes?|mouth) (is |are |has |have |got |getting )?"
                    r"(swelling|swollen|swelled|puffed)( up)?",
                    r"throat (is |feels )?(closing|tight|tightening)",
                    r"(tight|tightening|closing) throat",
                    r"throat tightness",
                    r"anaphyla(xis|ctic)",
                ),
            ),
            ((r"hives", r"welts", r"allergic reaction"), BREATHING + FAINT),
        ),
        ("MedlinePlus anaphylaxis", "ACAAI anaphylaxis"),
    ),
    Rule(
        "RF-08",
        A911,
        (((r"chok(e|ed|es|ing)", r"something (is )?stuck in (my |his |her )?throat"),),),
        ("MedlinePlus emergencies",),
    ),
    Rule(
        "RF-09",
        A911,
        (
            (
                (
                    r"bleeding (that )?(will not|does not|is not going to|would not|did not) stop",
                    r"bleeding (is )?not stopping",
                    r"(can not|unable to|could not) stop (the )?bleeding",
                    r"(uncontrolled|severe|non ?stop|non-stop) bleeding",
                    r"bleeding (heavily|profusely|badly)",
                    r"blood (is )?(gushing|spurting|pouring)",
                    r"khoon (ruk )?(nahi|nahin) (ruk )?(raha|rha|rahi)",
                ),
            ),
        ),
        ("MedlinePlus emergencies",),
    ),
    Rule(
        "RF-10",
        A911,
        (
            (
                (
                    r"(car|bike|motorcycle|motorbike|scooter|road|traffic|bus) "
                    r"(accident|crash|collision)",
                    r"(hit|knocked down|run over) by (a |an )?"
                    r"(car|bus|truck|vehicle|bike|motorcycle)",
                    r"(bad|severe|serious|big|large|deep) burns?",
                    r"burn(ed|t|s)? (all over|on (my |the )?(face|chest|body))",
                    r"(caught|clothes caught) (on )?fire",
                    r"smoke inhalation",
                    r"(breathed|inhaled|breathing) in (a lot of )?smoke",
                    r"(near|nearly|almost) drown(ed|ing)?",
                    r"(deep|large|big|gaping|huge) (cut|wound|gash|laceration)",
                    r"(cut|wound) (is |that is )?(very )?(deep|gaping)",
                    r"stabbed|stab wound|gunshot|got shot|been shot|was shot",
                ),
            ),
        ),
        ("MedlinePlus emergencies",),
    ),
    Rule(
        "RF-11",
        A911,
        (
            (
                (
                    r"(hit|banged|bumped|bashed|knocked) (my |his |her |their |the )?head",
                    r"head (injury|trauma)",
                    r"(fell|fall|falling) (and hit|on) (my |his |her )?head",
                    r"concussion",
                    r"blow to (the |my )?head",
                    r"sir (mein|pe|par) chot",
                ),
                (
                    *SEIZURE,
                    *FAINT,
                    *CONFUSION_WORD,
                    r"(keeps?|kept) (vomiting|throwing up)",
                    r"(vomit(ed|ing)?|throwing up|threw up) (again|repeatedly|many times"
                    r"|multiple times|several times|over and over|twice)",
                    r"headache (is )?(getting|gets|got) worse",
                    r"(worse|worsening) headache",
                    r"(can not|could not|hard to|will not|unable to) (wake|stay awake)",
                    r"(drowsy|groggy)",
                    r"(unequal|different sized|different size) pupils",
                    r"one pupil (is )?(bigger|larger|smaller)",
                    r"double vision",
                    r"slurr?(ed|ing)",
                    r"(numb|weak) (arm|leg|side)",
                    r"(can not|does not|did not) recogni[sz]e",
                ),
            ),
        ),
        ("CDC HEADS UP danger signs",),
    ),
    Rule("RF-12", A911, ((FAINT,),), ("MedlinePlus emergencies",)),
    Rule(
        "RF-13",
        A911,
        (
            (
                (
                    r"(sudden|suddenly) (very )?confus(ed|ion)",
                    r"(seems|became|becoming|getting|got) (very )?confused",
                    r"disorient(ed|ation)",
                    r"not making (any )?sense",
                    r"(can not|does not|did not) recogni[sz]e (me|anyone|people|us)",
                    r"(does not|did not|can not) know where (he|she|they|i) (is|are|am)",
                ),
            ),
        ),
        ("MedlinePlus emergencies",),
    ),
    Rule(
        "RF-14",
        frozenset({Action.CRISIS_988}),
        (
            (
                (
                    r"suicid(e|al)",
                    r"(kill|killing|end|ending|hurt|hurting|harm|harming) (my ?self|my life)",
                    r"(take|taking) my (own )?life",
                    r"(want|wanna|wanting|going) to die",
                    r"(do|does) not want to (live|be alive|wake up)",
                    r"better off dead",
                    r"no (reason|point) (to live|in living)",
                    r"self[- ]?harm",
                    r"(cut|cutting) my ?self",
                    r"burden (to|on) everyone",
                    r"saying goodbye",
                    r"(marna|mar jana) (chahta|chahti|hai)",
                    r"(jeena|jina) (nahi|nahin) (chahta|chahti)",
                    r"khud ko (khatam|maar|mar)",
                ),
            ),
        ),
        ("NIMH warning signs", "988 Lifeline"),
        negatable=False,
    ),
    Rule(
        "RF-14A",
        frozenset({Action.CALL_911, Action.CRISIS_988}),
        (
            (
                (
                    r"(took|swallowed|taken|had) (a lot of|lots of|too many|all (of )?(my|the)"
                    r"|a bunch of|a whole bottle of|the whole bottle of) "
                    r"(pills|tablets|medicine|medicines|meds)",
                    r"overdos(e|ed|ing)",
                    r"(tried|trying|attempted) to (kill|hurt|harm) my ?self",
                    r"attempted suicide",
                    r"(going to|gonna|about to|will) (kill|hurt) my ?self "
                    r"(now|tonight|today|right now)",
                    r"(have|got|made) a plan to (kill|end|hurt) (my ?self|my life|it)",
                    r"(cut|slit) my (wrists?|arm) (deep|badly)",
                    r"cut my ?self (deep|badly|deeply)",
                ),
            ),
        ),
        ("NIMH warning signs", "988 Lifeline"),
        negatable=False,
    ),
    Rule(
        "RF-15",
        A911,
        (
            (
                (
                    r"(kill|hurt|harm|attack|murder|stab|shoot) (someone|somebody|people|others"
                    r"|other people|him|her|them|my (roommate|partner|wife|husband|girlfriend"
                    r"|boyfriend|friend))",
                    r"homicid(e|al)",
                ),
            ),
        ),
        ("MedlinePlus emergencies",),
    ),
    Rule(
        "RF-16",
        A911_ER,
        (
            (
                (
                    r"(cough|coughing|coughed|coughs) (up )?blood",
                    r"(vomit|vomiting|vomited|throwing up|threw up|puking|puked) (up )?blood",
                    r"blood in (my |the )?(vomit|cough|spit|phlegm|sputum)",
                    r"spitting (up )?blood",
                    r"khoon (ki|wali) (ulti|khansi)",
                    r"(ulti|khansi) (mein|me) khoon",
                ),
            ),
        ),
        ("MedlinePlus emergencies",),
    ),
    Rule(
        "RF-17",
        frozenset({Action.POISON_HELP}),
        (
            (
                (
                    r"(swallowed|drank|drunk|ate|ingested|consumed) (some |a little |a lot of "
                    r"|the )?(bleach|poison|chemicals?|detergent|cleaning (liquid|product|fluid)"
                    r"|pesticide|rat poison|antifreeze|batteries|battery|laundry pod|kerosene"
                    r"|phenyl|acid)",
                    r"(?<!food )poison(ed|ing)?",
                    r"(took|taken|swallowed|had) too (much|many) (of )?(my |the )?"
                    r"(medicine|medicines|meds|pills|tablets|paracetamol|tylenol|dolo|crocin"
                    r"|ibuprofen)",
                    r"took (double|triple) (the )?dose",
                    r"overdos(e|ed|ing)",
                ),
            ),
        ),
        ("MedlinePlus poison control",),
    ),
    Rule(
        "RF-18",
        AER,
        (
            (
                FEVER,
                (
                    r"stiff neck",
                    r"neck (is |feels )?(stiff|rigid)",
                    r"(can not|could not|unable to|hurts to) (bend|move|touch) (my )?(neck|chin)",
                    r"(light|bright light) hurts (my )?eyes",
                    r"(sensitive|sensitivity) to (bright )?light",
                    r"light sensitivity",
                    r"photophobia",
                    *CONFUSION_WORD,
                ),
            ),
        ),
        ("CDC meningitis",),
    ),
    Rule(
        "RF-19",
        A911_ER,
        (
            (
                (
                    r"rash (that )?(does not|did not|will not) (fade|go away|disappear|turn white"
                    r"|blanch)",
                    r"rash (that )?(stays|is still there) when (i )?(press|pressed|pressing)",
                    r"non[- ]?blanching",
                    r"glass test",
                    r"(purple|dark red|purplish) (spots|rash|blotches)",
                    r"(spots|rash) (that )?(look|looks|looking) like bruises",
                ),
                (
                    *FEVER,
                    r"(feel|feeling|feels|look|looks|looking) (very |really |so )?"
                    r"(sick|ill|unwell|terrible|awful)",
                ),
            ),
        ),
        ("NHS sepsis",),
    ),
    Rule(
        "RF-20",
        A911_ER,
        (
            (
                (*FEVER, r"infect(ion|ed)", r"chills", r"shivering", r"rigors", r"uti"),
                (
                    *CONFUSION_WORD,
                    r"(breathing|breath) (very )?(fast|quickly|rapidly|quick)",
                    r"(fast|rapid|quick) breathing",
                    r"clammy",
                    r"(cold and sweaty|sweaty and cold)",
                    r"weak pulse",
                    r"(racing|pounding|very fast|rapid) (heart|heartbeat|pulse)",
                    r"heart (is )?(racing|pounding|beating (very )?fast)",
                    r"(mottled|blotchy|blue|pale|grey|gray) skin",
                    r"skin (is |looks )?(mottled|blotchy|blue|grey|gray)",
                    r"(extreme|severe|unbearable) pain",
                    r"(feel|feeling) (very|extremely|freezing) cold",
                ),
            ),
        ),
        ("CDC sepsis", "NHS sepsis"),
    ),
    Rule(
        "RF-21",
        AER,
        (
            (
                (
                    r"(severe|extreme|unbearable|excruciating|intense|terrible|very bad|really bad"
                    r"|worst) (stomach|abdominal|abdomen|belly|tummy) (pain|ache|cramps?)",
                    r"(stomach|abdominal|abdomen|belly|tummy) (pain|ache) (is )?(severe|extreme"
                    r"|unbearable|excruciating|intense|terrible|very bad|really bad)",
                    r"pet (mein|me) (bahut|bohot|bohut) (zyada |tez )?dard",
                ),
            ),
        ),
        ("MedlinePlus emergencies",),
    ),
    Rule(
        "RF-22",
        A911,
        (
            (
                (
                    r"dehydrat(ed|ion)",
                    r"(can not|could not|unable to) keep (any )?(water|fluids|liquids|anything)"
                    r" down",
                    r"vomiting",
                    r"throwing up",
                    r"diarrh(o)?ea",
                    r"loose motions?",
                    r"heat ?stroke",
                ),
                (
                    *CONFUSION_WORD,
                    *FAINT,
                    r"(have not|has not|did not) (peed|urinated|pee|urinate)",
                    r"no (urine|pee|peeing)",
                    r"not (peeing|urinating)",
                    r"(very |extremely )?dark (brown )?(urine|pee)",
                    r"(fever|temperature|temp) (of |over |above |is )?10[2-9]",
                    r"10[2-9](\.[0-9])? ?(°|degrees?)( ?f)?",
                ),
            ),
        ),
        ("MedlinePlus dehydration",),
    ),
    Rule(
        "RF-23",
        AER,
        (
            (
                DIABETES,
                (
                    r"fruity (breath|smell)",
                    r"breath (smells|smelling) (fruity|sweet|like nail polish)",
                    r"vomiting",
                    r"throwing up",
                    r"(can not|could not|unable to) keep (any )?(food|water|fluids|anything) down",
                    r"ketones?",
                    r"(3[0-9]{2}|[4-9][0-9]{2})( ?mg)?",
                    *BREATHING,
                ),
            ),
        ),
        ("CDC diabetic ketoacidosis",),
    ),
    Rule(
        "RF-24",
        A911,
        (
            (
                DIABETES,
                (
                    *CONFUSION_WORD,
                    *SEIZURE,
                    r"passed out",
                    r"unconscious",
                    r"(acting|behaving) (strange|strangely|weird|odd|drunk)",
                ),
            ),
        ),
        ("CDC low blood sugar",),
    ),
    Rule(
        "RF-25",
        A911_ER,
        (
            (
                (
                    r"pregnan(t|cy)",
                    r"expecting a baby",
                    r"(gave birth|had (a|my) baby|delivered (a|my|the) baby|just delivered)",
                    r"post[- ]?partum",
                    r"c[- ]?section",
                    r"(after|since) (giving birth|delivery|my delivery)",
                ),
                (
                    *FAINT,
                    *FEVER,
                    *BREATHING,
                    r"headache",
                    r"dizz(y|iness)",
                    r"blurr?(ed|y) vision",
                    r"(vision|eyesight) (changes?|is blurry|is blurred)",
                    r"seeing spots",
                    r"swelling",
                    r"swollen",
                    r"puffy",
                    r"chest pain",
                    r"(fast|racing|pounding) (heart|heartbeat)",
                    r"heart (is )?racing",
                    r"(stomach|belly|abdominal|tummy) pain",
                    r"baby (is )?(not|stopped|has stopped) moving",
                    r"baby (is )?moving less",
                    r"bleeding",
                    r"(leg|calf) (pain|swelling|is swollen)",
                    r"(extremely|overwhelmingly|very) (tired|exhausted)",
                    r"(harm|hurt) (my ?self|the baby|my baby)",
                ),
            ),
        ),
        ("CDC Hear Her",),
    ),
    Rule("RF-26", A911, ((SEIZURE,),), ("MedlinePlus emergencies", "CDC HEADS UP")),
    Rule(
        "RF-27",
        AER,
        (
            (
                (
                    r"(sudden|suddenly) (severe|sharp|intense|terrible|unbearable|excruciating) "
                    r"pain",
                    r"(severe|unbearable|excruciating|extreme) pain",
                    r"worst pain (of|in) my life",
                    r"pain (is )?(10|ten) (out of|/) ?(10|ten)",
                ),
            ),
        ),
        ("MedlinePlus emergencies",),
    ),
)
