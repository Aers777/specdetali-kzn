# -*- coding: utf-8 -*-
import base64, getpass, json, re, sys, time, urllib.request, urllib.parse, urllib.error
from datetime import date

API      = "https://api.moysklad.ru/api/remap/1.2"
LOGIN    = "arslan@avtostop-2011"
PASSWORD = ""
TOKEN    = ""

SITE_TITLE = "Специальные детали — КЗН"
SITE_SUB   = "Запчасти для спецтехники: JCB · Carraro · Perkins · Hidromek · CAT и др."
PHONE      = "+7 904 678-72-72"
PHONE_HREF = "+79046787272"
EMAIL      = "spechparts-kzn@mai.ru"
ADDRESS    = "Казань, ул. Даурская, 46"

AUTH = None
def _auth_header():
    global AUTH
    if AUTH: return AUTH
    if TOKEN:
        AUTH = "Bearer " + TOKEN
    else:
        pw = PASSWORD or getpass.getpass("Пароль МойСклад: ")
        AUTH = "Basic " + base64.b64encode(f"{LOGIN}:{pw}".encode()).decode()
    return AUTH

def api(path, params=None):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    for attempt in range(6):
        req = urllib.request.Request(url, headers={"Authorization": _auth_header(), "Accept-Encoding": "identity"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503): time.sleep(1.5 * (attempt + 1)); continue
            raise RuntimeError(f"HTTP {e.code} на {url}: {e.read()[:300]}")
    raise RuntimeError("Не удалось получить " + url)

def api_url(url):
    req = urllib.request.Request(url, headers={"Authorization": _auth_header(), "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers.get("Content-Type", "image/png")

def get_all(path, params=None):
    rows, offset = [], 0
    while True:
        d = api(path, {**(params or {}), "limit": 1000, "offset": offset})
        rows += d.get("rows", [])
        offset += 1000
        if offset >= d["meta"]["size"]: break
        time.sleep(0.3)
    return rows

CATS = [
 ("Услуги и работы",      r"диагностик|ремонт|замена|доставк|разборк|сборк|восстановлен|токарн|расточк|шлифовк|сварк|услуг|монтаж|регулировк|заправк|прокачк|\bто\b|дефектовк|наплавк"),
 ("Масла и химия",        r"\bмасло\b|\bмасла\b|смазк|антифриз|охлаждающ|жидкост|очистител|тосол|wd-40|литол|солидол|герметик"),
 ("Шины и шины-комплекты",r"шинокомплект|шин[аы]|покрышк|камер[аы]|флиппер"),
 ("Фильтры",              r"фильтр|сепаратор|filter"),
 ("Уплотнения и РТИ",     r"уплотн|сальник|кольц|колц|манжет|ремкомплект|o-ring|прокладк|колпач|груш|пыльник"),
 ("Гидравлика",           r"гидроцилиндр|гидронасос|гидромотор|гидрозам|гидрораспредел|распределител|гидроаккумулятор|насос|рвд|шланг|рукав|што[кc]|брс|трубк|гидробак|маслоохладител|охладител.*масл"),
 ("Двигатель",            r"поршен|поршн|гильз|вкладыш|клапан|форсун|тнвд|турбин|компрессор|помп|термостат|радиатор|патрубок|ремен|ролик|натяжит|маховик|головк|коленвал|распредвал|впускн|выпускн|глушит|свеч|подогрев|топливн|маслян|картер|поддон|двигател|дизел|шкив|вентилятор"),
 ("Подшипники",           r"подшипник|bearing|опор[аы] "),
 ("Трансмиссия и мосты",  r"шестерн|вал[ ,]|вал$|кардан|диск|фрикцион|кпп|коробк|редуктор|бортов|мост|дифференциал|полуос|шлиц|сателлит|водило|муфт|тормоз|фрикц"),
 ("Пальцы и втулки",      r"палец|пальц|втулк|шкворен|шарнир|проушин"),
 ("Рычаги, тяги, стрела", r"тяг[аи]|рычаг|кронштейн|стойк|направляющ|пластин|крестовин|кингпост|kingpost|педаль|трос|стабилизатор|аутригер|каретк|стрел|рукоят|телескоп"),
 ("Ходовая и гусеницы",   r"гусениц|каток|звездочк|сегмент|башмак|звен|трак|лент"),
 ("Ковш и навесное",      r"ковш|зуб |зубь|коронк|адаптер|бокорез|кромк|клык|челюст|гидромолот|вилы|быстросъем|бур "),
 ("Электрика и оптика",   r"стартер|генератор|датчик|реле|фар[аы]|фонар|лампа|провод|жгут|катушк|соленоид|антенн|спидометр|переключател|клемм|блок.*управлен|ключ.*зажиган|подрулев|аккумулятор|кнопк|предохранител"),
 ("Кабина и оперение",    r"стекл|зеркал|дворник|сидень|капот|крыло|двер|ручк|замок|петл|кабин|отопит|печк|кондиционер|панел|обшивк|коврик|бампер"),
 ("Крепёж",               r"болт|гайк|шайб|шпильк|заклепк|хомут|стяжн|скоб|шплинт|стопорн"),
 ("Инструмент и оснастка",r"шприц|стропа|домкрат|съемник|съёмник|инструмент|вороток|ключ"),
]
def categorize(name):
    n = name.lower()
    for cat, pat in CATS:
        if re.search(pat, n): return cat
    return "Прочие запчасти"

BRAND_MAP = [("Caterpillar","CAT"),("John Deere","Deere"),("Hidromek","HMK"),("Doosan","Daewoo")]
BRANDS = ["JCB","Carraro","Perkins","Cummins","Caterpillar","Komatsu","Volvo","John Deere","Doosan",
          "Hyundai","Hitachi","Case","New Holland","Hidromek","Iveco","ZF","Dana","Toyota","Isuzu",
          "Mitsubishi","Fuso","Yanmar","Kubota","Deutz","Bobcat","Manitou","JLG","Genie","Terex",
          "SDLG","XCMG","LiuGong","Lonking","Shantui","Sany","XGMA","КАМАЗ","МТЗ","Donaldson",
          "Fleetguard","Sakura","Bosch","Denso","Timken","SKF","FAG","NSK","Koyo","NOK","Corteco","Tarsus"]
def brand_of(name, article):
    t = (name + " " + article).lower()
    found = []
    for b in BRANDS:
        if re.search(r"\b" + re.escape(b.lower()) + r"\b", t): found.append(b)
    for canon, alias in BRAND_MAP:
        if re.search(r"\b" + alias.lower() + r"\b", t) and canon not in found: found.append(canon)
    if "JCB" not in found and re.search(r"\b\d{3}[/-]\d{5}\b", t): found.append("JCB")
    if "Volvo" not in found and re.search(r"\bvoe\d{6,}", t): found.append("Volvo")
    if "Caterpillar" not in found and re.search(r"\b\d[a-z]-?\d{4}\b", t): found.append("Caterpillar")
    return found[0] if found else ""

def fetch_data():
    print("Загружаю номенклатуру...")
    prods = get_all("/entity/product", {"expand": "uom", "filter": "archived=false"})
    print(f"  товаров: {len(prods)}")
    items = []
    for p in prods:
        prices = p.get("salePrices") or []
        items.append({
            "id": p["id"], "name": p.get("name",""), "article": (p.get("article") or "").strip(),
            "desc": (p.get("description") or "").strip()[:400],
            "uom": (p.get("uom") or {}).get("name","шт"),
            "price": round(prices[0]["value"]/100) if prices else 0,
            "imgcount": p.get("images",{}).get("meta",{}).get("size",0), "stock": 0,
        })
    print("Загружаю остатки...")
    byid = {it["id"]: it for it in items}
    for row in get_all("/report/stock/all", {"stockMode": "positiveOnly"}):
        pid = row["meta"]["href"].split("/")[-1].split("?")[0]
        if pid in byid:
            byid[pid]["stock"] = max(0.0, row.get("stock",0) - row.get("reserve",0))
    imgs = {}
    withimg = [it for it in items if it["imgcount"] > 0]
    print(f"Загружаю фото ({len(withimg)} товаров с фото)...")
    for it in withimg:
        try:
            rows = api(f'/entity/product/{it["id"]}/images', {"limit": 1}).get("rows", [])
            if rows:
                data, ct = api_url(rows[0]["meta"]["href"] + "/miniature")
                imgs[it["id"]] = "data:" + ct + ";base64," + base64.b64encode(data).decode()
        except Exception as e:
            print("  фото пропущено:", it["name"][:40], e)
        time.sleep(0.2)
    return items, imgs

HTML = r"""<!DOCTYPE html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ — каталог запчастей для спецтехники</title>
<meta name="description" content="__SUB__. Каталог: __TOTAL__ позиций. __ADDRESS__. Тел. __PHONE__">
<style>
:root{--yel:#ffc21a;--bg:#0f1113;--panel:#191c1f;--line:#2e3338;--txt:#f4f5f6;--mut:#9aa1a8;--ok:#4ade80}
*{box-sizing:border-box;margin:0;padding:0}
body{font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;color:var(--txt);background:var(--bg)}
.hazard{height:12px;background:repeating-linear-gradient(-45deg,var(--yel) 0 18px,#0b0c0d 18px 36px)}
.hazard.thin{height:6px}
header{background:radial-gradient(1100px 320px at 18% -60%,#262b30 0%,#0b0c0d 62%);color:#fff;padding:16px 20px}
.hwrap{max-width:1280px;margin:0 auto;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between}
.brand{display:flex;gap:14px;align-items:center}
.logoimg{width:78px;height:78px;border-radius:50%;object-fit:cover;background:#0b0c0d;box-shadow:0 0 0 3px var(--yel),0 8px 22px rgba(0,0,0,.65);flex:none}
.logo{font-size:23px;font-weight:900;font-style:italic;text-transform:uppercase;letter-spacing:.4px;line-height:1.05;color:#fff}
.logo b{color:var(--yel)}
.sub{color:#a7adb4;font-size:13px;margin-top:4px}
.hcontacts{text-align:right;font-size:15px}
.hcontacts a{color:var(--yel);text-decoration:none;font-weight:800;font-style:italic}
.hcontacts a:hover{color:#ffd34d}
.hcontacts .em{display:block;color:#a7adb4;font-size:13px;margin-top:2px;font-style:normal;font-weight:400}
.stats{background:#000;color:#8d949b;font-size:12.5px;padding:7px 20px}
.stats .hwrap{gap:18px;justify-content:flex-start}
.stats b{color:var(--yel)}
.toolbar{position:sticky;top:0;z-index:20;background:#141719;border-bottom:1px solid var(--line);padding:12px 20px;box-shadow:0 2px 10px rgba(0,0,0,.45)}
.twrap{max-width:1280px;margin:0 auto;display:flex;flex-wrap:wrap;gap:10px;align-items:center}
#q{flex:1 1 260px;padding:10px 14px;border:2px solid var(--line);border-radius:9px;font-size:15px;outline:none;background:#0e1012;color:var(--txt)}
#q:focus{border-color:var(--yel)}
select{padding:9px 10px;border:1.5px solid var(--line);border-radius:9px;background:#0e1012;color:var(--txt);font-size:14px;max-width:230px}
label.chk{display:flex;gap:6px;align-items:center;font-size:14px;color:#dfe3e6;cursor:pointer;white-space:nowrap}
#reset{color:#8b9299;font-size:13px;cursor:pointer;text-decoration:underline;background:none;border:none}
main{max-width:1280px;margin:0 auto;padding:16px 20px 40px}
#count{color:var(--mut);font-size:13.5px;margin:2px 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(265px,1fr));gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px;cursor:pointer;display:flex;flex-direction:column;gap:8px;transition:border-color .15s,box-shadow .15s}
.card:hover{border-color:var(--yel);box-shadow:0 8px 24px rgba(0,0,0,.55)}
.badges{display:flex;flex-wrap:wrap;gap:5px}
.b{font-size:11px;padding:2px 8px;border-radius:20px;background:#262b30;color:#c6ccd2}
.b.br{background:var(--yel);color:#101112;font-weight:800}
.b.an{background:transparent;color:var(--yel);border:1px solid #7a5c10}
.name{font-weight:600;font-size:14.5px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;min-height:42px;color:#fff}
.art{font-family:ui-monospace,Consolas,monospace;font-size:12.5px;color:#8ecbff;word-break:break-all;cursor:copy}
.art:hover{text-decoration:underline}
.art.empty{color:#5b6167;cursor:default}
.thumb{width:100%;height:120px;object-fit:contain;background:#101214;border-radius:8px}
.row{margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:8px}
.price{font-size:17px;font-weight:800;color:var(--yel)}
.price.req{font-size:13px;font-weight:500;color:var(--mut)}
.st{font-size:11.5px;padding:3px 9px;border-radius:20px;white-space:nowrap}
.st.y{background:rgba(74,222,128,.14);color:var(--ok);font-weight:700}
.st.n{background:#262b30;color:var(--mut)}
#more{display:block;margin:22px auto 0;padding:12px 34px;font-size:15px;font-weight:800;font-style:italic;background:var(--yel);color:#101112;border:none;border-radius:10px;cursor:pointer}
#more:hover{background:#ffd34d}
footer{background:#0b0c0d;color:#8d949b;padding:22px 20px;font-size:13px}
footer .hwrap{align-items:flex-start}
footer a{color:var(--yel);text-decoration:none}
#ovl{display:none;position:fixed;inset:0;background:rgba(0,0,0,.72);z-index:50;padding:20px;overflow:auto}
#ovl.on{display:flex;align-items:flex-start;justify-content:center}
.modal{background:var(--panel);border:1px solid var(--line);border-radius:14px;max-width:640px;width:100%;margin:auto;padding:24px;position:relative;color:var(--txt)}
.modal h2{font-size:19px;margin:10px 0 12px;padding-right:30px;color:#fff}
.mx{position:absolute;top:14px;right:16px;font-size:22px;border:none;background:none;cursor:pointer;color:var(--mut)}
.mrow{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:12px 0;flex-wrap:wrap}
.mprice{font-size:24px;font-weight:800;color:var(--yel)}
.mart{font-family:ui-monospace,Consolas,monospace;background:#101214;color:#8ecbff;padding:8px 12px;border-radius:8px;font-size:13.5px;word-break:break-all;cursor:copy}
.mdesc{white-space:pre-wrap;background:#141719;border:1px solid var(--line);border-radius:8px;padding:12px;font-size:14px;margin-top:10px}
.mmeta{color:var(--mut);font-size:13px;margin-top:10px}
.mmeta a{color:var(--yel)}
.mbtns{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap}
.btn{padding:11px 18px;border-radius:9px;font-weight:800;font-style:italic;font-size:14px;text-decoration:none;text-align:center}
.btn.p{background:var(--yel);color:#101112}
.btn.s{background:#262b30;color:#fff;border:1px solid var(--line)}
#toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:var(--yel);color:#101112;font-weight:700;padding:10px 20px;border-radius:9px;font-size:14px;opacity:0;transition:opacity .25s;z-index:99;pointer-events:none}
#toast.on{opacity:1}
@media(max-width:640px){.hcontacts{text-align:left}.grid{grid-template-columns:repeat(auto-fill,minmax(160px,1fr))}.name{font-size:13.5px}.price{font-size:15px}.logo{font-size:18px}.logoimg{width:60px;height:60px}}
</style>
</head>
<body>
<div class="hazard"></div>
<header><div class="hwrap">
 <div class="brand"><img class="logoimg" src="logo.png" onerror="this.onerror=null;this.src=window.__LOGOFALLBACK" alt="Специальные детали КЗН">
  <div><div class="logo">СПЕЦИАЛЬНЫЕ <b>ДЕТАЛИ КЗН</b></div><div class="sub">__SUB__</div></div></div>
 <div class="hcontacts"><a href="tel:__PHONE_HREF__">__PHONE__</a><a class="em" href="mailto:__EMAIL__">__EMAIL__</a><span class="em">__ADDRESS__</span></div>
</div></header>
<div class="hazard thin"></div>
<div class="stats"><div class="hwrap"><span><b>__TOTAL__</b> позиций в каталоге</span><span><b>__INSTOCK__</b> в наличии на складе</span><span>обновлено __DATE__</span></div></div>
<div class="toolbar"><div class="twrap">
 <input id="q" type="search" placeholder="Поиск: название или артикул (например 904/20336, 459/10171, фильтр JCB…)">
 <select id="cat"></select><select id="brand"></select>
 <label class="chk"><input type="checkbox" id="avail"> только в наличии</label>
 <select id="sort">
  <option value="avail">Сначала в наличии</option>
  <option value="name">Название А–Я</option>
  <option value="pa">Цена: по возрастанию</option>
  <option value="pd">Цена: по убыванию</option>
 </select>
 <button id="reset">сброс</button>
</div></div>
<main>
 <div id="count"></div>
 <div class="grid" id="grid"></div>
 <button id="more" style="display:none">Показать ещё</button>
</main>
<div class="hazard"></div>
<footer><div class="hwrap">
 <div>© 2026 __TITLE__ · __ADDRESS__<br>Каталог сформирован из учётной системы МойСклад. Категории и бренды определены автоматически по названию.</div>
 <div>Цены и наличие уточняйте: <a href="tel:__PHONE_HREF__">__PHONE__</a> · <a href="mailto:__EMAIL__">__EMAIL__</a><br>Отпускаем со склада и под заказ. Подбор по номеру детали — напишите нам.</div>
</div></footer>
<div id="ovl" onclick="if(event.target===this)closeM()"><div class="modal" id="modal"></div></div>
<div id="toast"></div>
<script>
window.__LOGOFALLBACK="data:image/svg+xml;charset=utf-8,"+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><circle cx="60" cy="60" r="57" fill="#0B0C0D" stroke="#FFC21A" stroke-width="5"/><circle cx="60" cy="60" r="49" fill="none" stroke="#FFC21A" stroke-width="9" stroke-dasharray="11 9"/><circle cx="60" cy="60" r="40" fill="#15181B"/><text x="60" y="55" text-anchor="middle" font-family="Arial Black,Arial,sans-serif" font-style="italic" font-weight="900" font-size="13" fill="#FFFFFF">СПЕЦИАЛЬНЫЕ</text><text x="60" y="73" text-anchor="middle" font-family="Arial Black,Arial,sans-serif" font-style="italic" font-weight="900" font-size="15" fill="#FFC21A">ДЕТАЛИ КЗН</text></svg>');
const D=__DATA__;
const CATS=D.cats,BRANDS=D.brands,IMGS=D.imgs;
const IT=D.items.map((r,i)=>({i,n:r[0],a:r[1],p:r[2],c:r[3],b:r[4],s:r[5],d:r[6],u:r[7],g:r[8],an:r[9]}));
const compact=s=>s.toLowerCase().replace(/[^a-zа-яё0-9]/g,"");
IT.forEach(t=>{t.srch=compact(t.n+" "+t.a+" "+t.d)});
const esc=s=>String(s).replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m]));
const fmt=n=>n.toLocaleString("ru-RU");
const plural=(n,f)=>{const m=n%100,k=n%10;return f[m>10&&m<20?2:(k===1?0:(k>1&&k<5?1:2))]};
let st={q:"",cat:-1,br:-1,av:false,sort:"avail",shown:60};
const $=id=>document.getElementById(id);
function fillSelects(){
 const cc={},bc={};IT.forEach(t=>{cc[t.c]=(cc[t.c]||0)+1;if(t.b>=0)bc[t.b]=(bc[t.b]||0)+1});
 $("cat").innerHTML='<option value="-1">Все категории</option>'+CATS.map((c,i)=>cc[i]?`<option value="${i}">${esc(c)} (${cc[i]})</option>`:"").join("");
 const bs=Object.keys(bc).sort((a,b)=>bc[b]-bc[a]);
 $("brand").innerHTML='<option value="-1">Все бренды</option>'+bs.map(i=>`<option value="${i}">${esc(BRANDS[i])} (${bc[i]})</option>`).join("");
}
function filtered(){
 let toks=st.q.toLowerCase().trim().split(/\s+/).filter(Boolean).map(compact);
 let L=IT.filter(t=>(st.cat<0||t.c===st.cat)&&(st.br<0||t.b===st.br)&&(!st.av||t.s>0)&&toks.every(k=>t.srch.includes(k)));
 const byName=(a,b)=>a.n.localeCompare(b.n,"ru");
 if(st.sort==="avail")L.sort((a,b)=>(b.s>0)-(a.s>0)||byName(a,b));
 else if(st.sort==="name")L.sort(byName);
 else if(st.sort==="pa")L.sort((a,b)=>(a.p||1e15)-(b.p||1e15)||byName(a,b));
 else L.sort((a,b)=>b.p-a.p||byName(a,b));
 return L;
}
function card(t){
 const img=`<img class="thumb" loading="lazy" src="${t.g>=0?IMGS[t.g]:(t.ph||t.sv)}" alt="" onerror="this.onerror=null;this.src='${t.sv}'">`;
 const price=t.p>0?`<div class="price">${fmt(t.p)} ₽</div>`:`<div class="price req">цена по запросу</div>`;
 const stock=t.s>0?`<div class="st y">в наличии${t.s!==1?": "+fmt(t.s)+" "+esc(t.u):""}</div>`:`<div class="st n">под заказ</div>`;
 const art=t.a?`<div class="art" title="Нажмите, чтобы скопировать" onclick="copyArt(event,${t.i})">${esc(t.a)}</div>`:`<div class="art empty">артикул не указан</div>`;
 return `<div class="card" onclick="openM(${t.i})">${img}<div class="badges"><span class="b">${esc(CATS[t.c])}</span>${t.b>=0?`<span class="b br">${esc(BRANDS[t.b])}</span>`:""}${t.an?'<span class="b an">аналог</span>':""}</div><div class="name">${esc(t.n)}</div>${art}<div class="row">${price}${stock}</div></div>`;
}
function render(){
 const L=filtered();
 $("count").textContent=`Найдено: ${fmt(L.length)} ${plural(L.length,["позиция","позиции","позиций"])}`;
 $("grid").innerHTML=L.slice(0,st.shown).map(card).join("")||'<p style="color:#7a828c;padding:30px 0">Ничего не найдено. Попробуйте другой номер детали — мы также подбираем запчасти под заказ.</p>';
 $("more").style.display=L.length>st.shown?"block":"none";
 $("more").textContent=`Показать ещё (${fmt(Math.min(60,L.length-st.shown))} из ${fmt(L.length-st.shown)})`;
}
function openM(i){
 const t=IT[i];
 const subj=encodeURIComponent("Запрос запчасти: "+(t.a||t.n));
 const body=encodeURIComponent("Здравствуйте! Интересует: "+t.n+(t.a?"\nАртикул: "+t.a:"")+"\nКоличество: \nТехника/модель: ");
 $("modal").innerHTML=`<button class="mx" onclick="closeM()">✕</button>
 <div class="badges"><span class="b">${esc(CATS[t.c])}</span>${t.b>=0?`<span class="b br">${esc(BRANDS[t.b])}</span>`:""}${t.an?'<span class="b an">аналог</span>':""}</div>
 <h2>${esc(t.n)}</h2>
 ${t.a?`<div class="mart" title="Нажмите, чтобы скопировать" onclick="copyArt(event,${t.i})">${esc(t.a)}</div>`:""}
 <div class="mrow"><div class="mprice">${t.p>0?fmt(t.p)+" ₽":'<span style="font-size