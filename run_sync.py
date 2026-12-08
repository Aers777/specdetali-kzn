# -*- coding: utf-8 -*-
import os, base64, json, pathlib, re, urllib.parse
import build_catalog as bc
tok = os.environ.get("MOYSKLAD_TOKEN", "")
if tok:
    bc.TOKEN = tok
else:
    bc.LOGIN = os.environ["MOYSKLAD_LOGIN"]
    bc.PASSWORD = os.environ["MOYSKLAD_PASSWORD"]
import enrich

print("Шаг 1: выгрузка из МойСклад...")
items, imgs = bc.fetch_data()
print("Шаг 2: обогащение...")
enr = enrich.load_cache()
for k, v in enrich.SEED.items(): enr.setdefault(k, v)
if os.path.exists("avito_ads.json"):
    ads = json.load(open("avito_ads.json", encoding="utf-8"))
    def _keys(t):
        return {re.sub(r"[^A-Za-z0-9]", "", x).upper() for x in re.findall(r"[A-Za-z0-9/\-]{5,}", t)}
    adkeys = [(_keys(a["title"]), a) for a in ads if a.get("img")]
    hit = 0
    for it in items:
        k = enrich.key_of(it)
        if not k or k in enr: continue
        for ks, a in adkeys:
            if k in ks:
                enr[k] = {"img": a["img"], "src": [["avito.ru", a["url"]]]}
                hit += 1
                break
    print("Авито: фото подобрано для", hit, "позиций")

print("Шаг 3: сборка index.html из свежих данных...")
enrich.build(items, imgs, enr)

print("Шаг 4: заплатки шаблона + логотип...")
SH = {
 "Фильтры":'<rect x="18" y="10" width="28" height="44" rx="6"/><path d="M22 18h20M22 26h20M22 34h20M22 42h20"/>',
 "Уплотнения и РТИ":'<circle cx="32" cy="32" r="20"/><circle cx="32" cy="32" r="11"/>',
 "Подшипники":'<circle cx="32" cy="32" r="22"/><circle cx="32" cy="32" r="8"/><circle cx="32" cy="13" r="3"/><circle cx="32" cy="51" r="3"/><circle cx="13" cy="32" r="3"/><circle cx="51" cy="32" r="3"/>',
 "Крепёж":'<path d="M26 8h12l4 8-4 8H26l-4-8z"/><rect x="28" y="24" width="8" height="30"/><path d="M28 30h8M28 36h8M28 42h8M28 48h8"/>',
 "Электрика и оптика":'<path d="M36 6L16 36h12l-4 22 24-32H34z"/>',
 "Масла и химия":'<rect x="20" y="14" width="24" height="40" rx="4"/><rect x="26" y="8" width="12" height="6"/><path d="M26 30c4-6 8-6 12 0"/>',
 "Услуги и работы":'<path d="M40 12a12 12 0 0 0-14 14L10 42l12 12 16-16a12 12 0 0 0 14-14l-8 8-8-2-2-8z"/>',
 "Шины и шины-комплекты":'<circle cx="32" cy="32" r="24"/><circle cx="32" cy="32" r="10"/><path d="M32 8v8M32 48v8M8 32h8M48 32h8"/>',
}
DEF = '<circle cx="32" cy="32" r="20"/><path d="M32 12v40M12 32h40"/><circle cx="32" cy="32" r="6"/>'
cats = [c for c, _ in bc.CATS] + ["Прочие запчасти"]
svgs = ["data:image/svg+xml;charset=utf-8," + urllib.parse.quote(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#101214"/>'
        f'<g fill="none" stroke="#b9bec7" stroke-width="3">{SH.get(c, DEF)}</g></svg>', safe="") for c in cats]

h = open("index.html", encoding="utf-8").read()
h = h.replace("const D=", "const SVGS=" + json.dumps(svgs) + ";\nconst D=", 1)
a = h.replace("({i,n:r[0],a:r[1],p:r[2],c:r[3],b:r[4],s:r[5],d:r[6],u:r[7],g:r[8],an:r[9]})",
              "({i,n:r[0],a:r[1],p:r[2],c:r[3],b:r[4],s:r[5],d:r[6],u:r[7],g:r[8],an:r[9],ph:r[10]||\"\",inf:r[11]||\"\",src:r[12]||[],sv:SVGS[r[13]]||\"\"})", 1)
assert a != h, "не найдена строка IT map в шаблоне"
h = a
old_inf = " ${t.inf?`<div class=\"mdesc\">${esc(t.inf)}</div>`:\"\"}"
b = h.replace(old_inf, old_inf + "\n ${t.src&&t.src.length?`<div class=\"mmeta\">Источники: ${t.src.map(s=>`<a href=\"${s[1]}\" target=\"_blank\" rel=\"noopener\">${esc(s[0])}</a>`).join(\" · \")}</div>`:\"\"}", 1)
assert b != h, "не найдена строка inf в модалке"
h = b
if os.path.exists("logo.png"):
    h = h.replace('src="logo.png"', 'src="data:image/png;base64,' + base64.b64encode(open("logo.png","rb").read()).decode() + '"', 1)
    print("логотип вшит в файл")

pathlib.Path("dist").mkdir(exist_ok=True)
open("dist/index.html", "w", encoding="utf-8").write(h)
print("SYNC OK: dist/index.html собран из свежих данных")
