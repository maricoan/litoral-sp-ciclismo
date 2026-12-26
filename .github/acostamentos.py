# Copia do Supabase os trechos aprovados para acostamentos/trechos.json.
# Usa só a chave pública, que não enxerga nada além dos aprovados.
import datetime, json, os, time, urllib.parse, urllib.request

URL = os.environ.get("BANCO", "https://ltpsvjbxdtomsufjevnj.supabase.co/rest/v1/marcacoes")
MAPA = os.environ.get("MAPA", "https://nominatim.openstreetmap.org/reverse")
CHAVE = "sb_publishable_4QXbyCjH4i1CJBI72qZ9dQ_l9ngcv5e"
ARQ = "acostamentos/trechos.json"


def le(url, cab):
    with urllib.request.urlopen(urllib.request.Request(url, headers=cab), timeout=60) as r:
        return json.load(r)


def cidade(p):
    time.sleep(1.5)
    q = urllib.parse.urlencode({"lat": p[0], "lon": p[1], "zoom": 10, "format": "jsonv2", "accept-language": "pt-BR"})
    try:
        a = le(MAPA + "?" + q, {"User-Agent": "por-onde-pedalar (https://pedalar.marianacoan.com)"}).get("address", {})
    except Exception as e:
        print("cidade não encontrada:", e)
        return None
    n = a.get("city") or a.get("town") or a.get("village") or a.get("municipality")
    uf = a.get("ISO3166-2-lvl4", "")[3:]
    return n and (n + (", " + uf if uf else ""))


velho = {"trechos": []}
if os.path.exists(ARQ):
    with open(ARQ, encoding="utf-8") as f:
        velho = json.load(f)
lugares = {t["id"]: t.get("lugar") for t in velho["trechos"]}

novos, a = [], 0
while True:
    x = le(URL + "?select=id,situacao,visto,comentario,linha,km,criado_em&estado=eq.aprovada&order=criado_em.desc,id&limit=1000&offset=%d" % a, {"apikey": CHAVE})
    novos += x
    a += 1000
    if len(x) < 1000:
        break

consultas = 0
for t in novos:
    t["lugar"] = lugares.get(t["id"])
    if not t["lugar"] and consultas < 60:
        consultas += 2
        c = [cidade(t["linha"][0]), cidade(t["linha"][-1])]
        c = [n for i, n in enumerate(c) if n and n not in c[:i]]
        if len(c) == 2 and c[0][-4:] == c[1][-4:] and c[0][-4:-2] == ", ":
            c[0] = c[0][:-4]
        t["lugar"] = " a ".join(c) or None

# o mês muda o arquivo ao menos uma vez por mês: sem isso, o GitHub desliga a cópia após 60 dias parada
saida = {"mes": datetime.date.today().strftime("%Y-%m"), "trechos": novos}
if saida != velho:
    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    with open(ARQ, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, separators=(",", ":"))
print(len(novos), "trechos aprovados")
