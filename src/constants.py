COUNTRIES = {
    "México": {
        "code": "MX",
        "rss_hl": "es-419",
        "rss_gl": "MX",
        "rss_ceid": "MX:es-419",
    },
    "Argentina": {
        "code": "AR",
        "rss_hl": "es-419",
        "rss_gl": "AR",
        "rss_ceid": "AR:es-419",
    },
    "Colômbia": {
        "code": "CO",
        "rss_hl": "es-419",
        "rss_gl": "CO",
        "rss_ceid": "CO:es-419",
    },
}

RSS_ENTERTAINMENT_TOPIC_ID = (
    "CAAqLAgKIiZDQkFTRmdvSUwyMHZNREpxYW5RU0JtVnpMVFF4T1JvQ1RWZ29BQVAB"
)

BLOCKLIST = (
    # Sports general
    r"\bf[úu]tbol\b", r"\bfutbol\b", r"\bgol\b", r"\bgol\b",
    r"\bpartido\b", r"\bcampeonato\b", r"\bliga\b", r"\bcopa\b",
    r"\btorneo\b", r"\bjugador\b", r"\bequipo\b", r"\bdeporte\b",
    r"\bcancha\b", r"\bestadio\b", r"\bentrenador\b", r"\btécnico\b",
    r"\bárbitro\b", r"\bgolpe\b", r"\bpelea\b", r"\bbronca\b",
    r"\btítulo\b", r"\bclasificación\b", r"\bfinal\b",
    r"\bgimnasia\b", r"\bbásquet\b", r"\bbasquet\b", r"\btenis\b",
    r"\bbéisbol\b", r"\bbeisbol\b", r"\bvolleyball\b", r"\bvolei\b",
    r"\b rugby\b", r"\bformula 1\b", r"\bautomovilismo\b",
    # Team names & leagues
    r"\breal madrid\b", r"\bbarcelona\b", r"\batlético\b",
    r"\briver plate\b", r"\bboca juniors\b", r"\bindependiente\b",
    r"\bracing\b", r"\bsan lorenzo\b", r"\bvélez\b", r"\bhuracán\b",
    r"\bestudiantes\b", r"\blanús\b", r"\brosario central\b",
    r"\bnewell's\b", r"\bargentinos juniors\b", r"\bdefensa\b",
    r"\bgimnasia\b", r"\bcentral córdoba\b", r"\bbelgrano\b",
    r"\binstituto\b", r"\bbanfield\b", r"\bplatense\b",
    r"\bamérica\b", r"\bchivas\b", r"\bcruz azul\b",
    r"\bpumas\b", r"\btigres\b", r"\bmonterrey\b",
    r"\batlético nacional\b", r"\bmillonarios\b", r"\bjunior\b",
    r"\bmedellín\b", r"\bcali\b", r"\btolima\b",
    r"\bsantos\b", r"\bpalmeiras\b", r"\bflamengo\b",
    r"\bcorinthians\b", r"\bsão paulo\b",
    r"\bchampions\b", r"\b libertadores\b", r"\bsudamericana\b",
    r"\bmundial\b", r"\b mundial\b",
    # Politics & serious topics
    r"\bpresidente\b", r"\bgobierno\b", r"\belecci[oó]n\b",
    r"\bministerio\b", r"\bcongreso\b", r"\bsenado\b",
    r"\bdiputado\b", r"\bpolític\b", r"\bpartido\b",
    r"\bvotación\b", r"\bdecreto\b", r"\bcorrupci[oó]n\b",
    r"\bimpuesto\b", r"\binflaci[oó]n\b", r"\bpobreza\b",
    r"\bdesempleo\b", r"\bguerra\b", r"\bpaz\b",
    r"\batentado\b", r"\bataque\b", r"\bmilita[rrs]\b",
    r"\bejército\b", r"\bfuerzas armadas\b",
    r"\beconomí\b", r"\bpresupuesto\b", r"\bfiscal\b",
    r"\bsalario\b", r"\bpensión\b", r"\bjubilación\b",
    # Common vs pattern in sports/news headlines
    r"\bvs\.?\b", r"\bcontra\b",
)

LLM_SYSTEM_PROMPT = (
    "Você é um especialista em cultura latino-americana, internet, memes, gírias, "
    "música, reality shows e entretenimento. Seu papel é analisar termos que estão "
    "em alta nos países hispanofalantes da América Latina e explicar seu significado "
    "cultural para um público brasileiro."
)

LLM_USER_PROMPT_TEMPLATE = (
    "Analise o seguinte termo que está em alta no {pais}: '{termo}'. "
    "Explique em português se isso se trata de um meme, uma gíria local, "
    "uma trend de rede social (como TikTok ou X/Twitter), música, reality show "
    "ou um evento de entretenimento. "
    "Dê o contexto cultural e explique a piada ou o motivo do engajamento "
    "em no máximo 3 linhas.\n\n"
    "IMPORTANTE: Se o termo for claramente sobre esportes (futebol, basquete, "
    "tênis, boxe, etc.), política séria, economia ou religião, responda APENAS "
    "com a palavra 'IGNORAR' e nada mais."
)
