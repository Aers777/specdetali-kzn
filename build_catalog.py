# -*- coding: utf-8 -*-
import base64, getpass, json, re, os, sys, time, urllib.request, urllib.parse, urllib.error
from datetime import date
try:
    import requests as _rq
except ImportError:
    _rq = None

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
    last = None
    for attempt in range(8):
        try:
            if _rq:
                r = _rq.get(url, headers={"Authorization": _auth_header()}, timeout=120)
                if r.status_code in (429, 502, 503):
                    raise OSError("повтор по коду " + str(r.status_code))
                if r.status_code >= 400:
                    raise RuntimeError(f"HTTP {r.status_code} на {url}: {r.text[:300]}")
                return r.json()
            req = urllib.request.Request(url, headers={"Authorization": _auth_header(),
                  "Accept": "application/json", "Accept-Encoding": "identity",
                  "User-Agent": "python-requests/2.32.3"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())
        except RuntimeError:
            raise
        except Exception as e:
            last = e
            print(f"  повтор {attempt+1}/8: {type(e).__name__}")
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Не удалось получить {url}: {last}")

def api_url(url):
    last = None
    for attempt in range(6):
        try:
            if _rq:
                r = _rq.get(url, headers={"Authorization": _auth_header()}, timeout=120)
                if r.status_code in (429, 502, 503):
                    raise OSError("повтор по коду " + str(r.status_code))
                r.raise_for_status()
                return r.content, r.headers.get("Content-Type", "image/png")
            req = urllib.request.Request(url, headers={"Authorization": _auth_header(),
                  "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read(), r.headers.get("Content-Type", "image/png")
        except RuntimeError:
            raise
        except Exception as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Не удалось получить {url}: {last}")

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

HTML = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html"), encoding="utf-8").read()

def build_site(items, imgs):
    cats = [c for c, _ in CATS] + ["Прочие запчасти"]
    catidx = {c: i for i, c in enumerate(cats)}
    brands_present = sorted({brand_of(it["name"], it["article"]) for it in items} - {""})
    bridx = {b: i for i, b in enumerate(brands_present)}
    imglist, imgidx = [], {}
    for pid, uri in imgs.items():
        imgidx[pid] = len(imglist); imglist.append(uri)
    rows = []
    for it in items:
        b = brand_of(it["name"], it["article"])
        c = catidx[categorize(it["name"])]
        rows.append([it["name"], it["article"], it["price"], c, bridx.get(b, -1), it["stock"],
                     it["desc"], it["uom"], imgidx.get(it["id"], -1),
                     1 if "аналог" in it["name"].lower() else 0, "", "", [], c])
    data = json.dumps({"cats": cats, "brands": brands_present, "imgs": imglist, "items": rows},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    total = len(items); instock = sum(1 for it in items if it["stock"] > 0)
    html = HTML
    for k, v in {"__TITLE__": SITE_TITLE, "__SUB__": SITE_SUB, "__PHONE__": PHONE, "__PHONE_HREF__": PHONE_HREF,
                 "__EMAIL__": EMAIL, "__ADDRESS__": ADDRESS, "__DATE__": date.today().strftime("%d.%m.%Y"),
                 "__TOTAL__": f"{total:,}".replace(",", " "), "__INSTOCK__": f"{instock:,}".replace(",", " "),
                 "__DATA__": data}.items():
        html = html.replace(k, v)
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Готово: index.html ({len(html.encode('utf-8'))/1024/1024:.1f} МБ), позиций: {total}, в наличии: {instock}")
