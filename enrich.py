# -*- coding: utf-8 -*-
import json, os, re, time, urllib.request, urllib.parse
import build_catalog as bc

SERPER_KEY = ""
LIMIT      = 0
DELAY      = 0.35
CACHE      = "enrichment.json"

SEED = {
 "90420336": {"img":"https://jcbparts.in/admin/assets/all_img/product_img/Hydra-Clamp-Seal-904-20336.webp",
  "info":"Уплотнение гидроприжима (hydra clamp) задней стрелы экскаваторов-погрузчиков JCB 3CX/4CX; на 3CX применяется с серийного номера 486574. Материал — NBR, заявленный диапазон −20…+150 °C, масса около 0,35–0,41 кг. Взаимозаменяемо с 904/20140 и 904/20318. Перед заказом сверьте номер узла и серийный номер машины.",
  "src":[["jcbparts.in","https://jcbparts.in/jcb-part/jcb-hydra-clamp-seal-904-20336"],["elevengate.ru","https://elevengate.ru/en/catalog/p/jcb-salnik-uplotnenie-904-20336-48651/"]]},
 "45910171": {"img":"https://cdn.shopify.com/s/files/1/0931/6119/3803/files/459.10171_1-scaled.jpg?v=1749134672",
  "info":"Комплект прижимных дисков КПП JCB (pressure plate kit): регулировочные диски 6 и 6,5 мм для пакета фрикционов. Встречается в каталогах трансмиссий JCB, в т.ч. телескопических погрузчиков Loadall. При установке проверяйте толщину пакета и зазоры.",
  "src":[["mxpseal.com","https://mxpseal.com/en-us/products/459-10171"],["jcbpro.com.tr","https://jcbpro.com.tr/transmission_en/transmission-shim-disc-set-459-10171-jcb-aftermarket_en/"]]},
 "RE282286": {"img":"https://cdn.shopify.com/s/files/1/0565/9190/9056/files/RE282286_iso2_grande.jpg?v=1723074789",
  "info":"Основной (внешний) элемент воздушного фильтра John Deere: бумажная штора, цилиндрическая форма, 350,5 × 177,8 × 177,8 мм, масса 0,744 кг. Внутренний (страховочный) элемент — RE282287. Кроссы: Donaldson P609221, WIX 49221. Применяемость: 318D/319D/320D/323D, 5038D–5075E, 5103–5503, 524K.",
  "src":[["shop.deere.com","https://shop.deere.com/ca/en/product/RE282286%3A-Primary-Air-Filter/p/RE282286"],["crossfilters.com","https://crossfilters.com/products/49221-wix-air-filter-replacement-for-donaldson-p609221-john-deere-re282286"]]},
 "133758": {"img":"",
  "info":"Кольцо круглого сечения Carraro 240,9 × 3,53 мм (типоразмер 2-272), применяется в узлах мостов и тормозов Carraro. Кроссы: CAT 199-0700, CNH 190678A1/196078A1, Manitou L500880, Hidromek S0642689, Hydrema 593349. Номера узлов: 132886, 138094, 138111, 138116.",
  "src":[["originalparts4you.com","https://originalparts4you.com/part/carraro/133758"],["mdm-parts.com","https://www.mdm-parts.com/O-RING-24090X353-REF-NO-133758"]]},
 "4337616": {"img":"https://cdn.shopify.com/s/files/1/0061/8918/7156/files/Cummins-4337616-Oil-Pan-Gasket-1989-to-2002-Dodge-Ram-x1g.png?v=1746531414",
  "info":"Прокладка масляного поддона Cummins 5.9L (12V и 24V): Dodge D250/D350, Ram 2500/3500, W250/W350 1989–2002 г.в. Заменяет номер 3959052. Меняется при снятии поддона; отгрузочная масса около 0,45 кг.",
  "src":[["xtremediesel.com","https://www.xtremediesel.com/cummins-4337616-genuine-oil-pan-gasket"],["klmperformance.com","https://klmperformance.com/products/cummins-4337616-oil-pan-gasket"]]},
 "F0315802A": {"img":"https://cdn.shopify.com/s/files/1/0564/6617/8113/files/msg-554731799-15797.jpg?v=1750353589",
  "info":"Фильтр трансмиссионного масла Hidromek для экскаваторов-погрузчиков HMK 102B / 102B Alpha / 102B Maestro. Кроссы: F03/15802, F0315802, F03-15802; встречается замена на CAT 471-7003. Оригинальный номер производителя — F0315802A.",
  "src":[["gekkonparts.com","https://gekkonparts.com/hidromek-oil-filter-transmission-f0315802a"],["satu.kz","https://satu.kz/p125136840-filtr-transmissionnyj-hmk.html"]]},
 "8PK1435": {"img":"https://cdn.shopify.com/s/files/1/1140/5538/products/poly_v_belt_6690e49a-a1bb-41a7-a9e7-00cfccc2877b.jpg?v=156",
  "info":"Поликлиновой (ручейковый) ремень: 8 ручьёв, расчётная длина 1435 мм, ширина 28,5 мм, материал EPDM. Кроссы: Dayco 5080565, Gates K080565, Cummins 3034350 / 3288779 / 4080565. Применяется в приводах генератора и вспомогательных агрегатах дизелей.",
  "src":[["beltindex.com","https://www.beltindex.com/en-us/products/optibelt-8pk1435-tm-truck-power-rbk-epdm-belt"],["vbeltguys.com","https://www.vbeltguys.com/products/8pk1435-metric-standard-replacement-serpentine-micro-v-belt"]]},
 "504367479": {"img":"",
  "info":"Маслосъёмный колпачок Iveco из фторкаучука FPM, размер 10 × 14/17,4 × 9,5 мм, двигатели Cursor F3B (Stralis/Trakker). Кроссы: Corteco 49472907, Ajusa 12038600, OE 5801496548 / 5801663526; комплект Victor Reinz 12-13150-01 — 24 шт.",
  "src":[["buycarparts.co.uk","https://www.buycarparts.co.uk/oen/504367479"],["plenty.parts","https://plenty.parts/parts/wilmink-group/engine/wilmink-group-wg2293154-seal-ring-valve-stem-t14699289"]]},
 "800177710": {"img":"https://irkts.ru/unf-images/d4edeafa0a46739938f950280a1d9d329b15a162c51b5471902cd0ba2318a35d.jpg",
  "info":"Элемент фильтра-сепаратора грубой очистки топлива XCMG (техника PCR540C и др.). Кроссы: ST20140, A50000-1105350, 4D32YG30-24220, 1000457. По данным аналога STAL ST20140: высота 183 мм, масса 0,85 кг. Отделяет воду и крупные загрязнения до тонкой очистки.",
  "src":[["tihparts.com","https://www.tihparts.com/fr/shop?page=533"],["irkts.ru","https://irkts.ru/parts/id-a9be8c63bf4c09c583063f4e445951cb/"]]},
 "30925759": {"img":"https://cdn.shopify.com/s/files/1/0810/7068/6547/files/A10005.webp?v=1710338804",
  "info":"Фильтр вентиляции/салона кабины JCB. Внимание: в учёте номер записан как 309-25759, фактический номер JCB — 30/925759. Кроссы: Baldwin PA5405, Hifi SC60039, Mann CU2910, Sakura CA43020, Fleetguard AF55847.",
  "src":[["airfilter-crossreference.com","https://www.airfilter-crossreference.com/convert/JCB/30925759"],["greenredspares.com","https://greenredspares.com/products/cabin-filter-replaces-jcb-30-925759"]]},
 "8F6711": {"img":"",
  "info":"Уплотнительное кольцо Caterpillar, внутренний диаметр 56,74 мм, для статических соединений. Применяется в двигателях 3408/3412/C27/C32, мини-экскаваторах 302.5 и колёсных погрузчиках 902–980G.",
  "src":[["parts.cat.com","https://parts.cat.com/en/catcorp/product/8F-6711"],["heavydutykits.com","https://www.heavydutykits.com/product/seal-o-ring-caterpillar-engine-m-8f6711/"]]},
 "045159": {"img":"",
  "info":"Конический роликовый подшипник (конус) Timken 045159 для нижнего шкворня мостов Carraro. Кроссы: 10/905621, 45159. Встречается в погрузчиках CASE 770, JCB и Terex. При замене проверяйте пару конус/чашка и регулировку зазора.",
  "src":[["autogorilla.com","https://www.autogorilla.com/company/ganesh-bearing-center/all-products/terexvectrabearing-736433"]]},
}

PURPOSE = {
 "Фильтры":"Фильтрующий элемент: очищает рабочую среду от загрязнений и защищает узлы от износа. При замене сверяйте посадочные размеры, резьбу и направление потока.",
 "Уплотнения и РТИ":"Уплотнительная деталь: предотвращает утечки рабочей жидкости и попадание пыли в узел. Подбирайте по размеру канавки, среде и температуре.",
 "Гидравлика":"Деталь гидросистемы: обеспечивает передачу давления и герметичность контура. Проверяйте рабочее давление и присоединительные размеры.",
 "Двигатель":"Деталь двигателя: участвует в работе кривошипно-шатунного, газораспределительного или вспомогательных механизмов. Сверяйте применяемость по модели и серийному номеру двигателя.",
 "Подшипники":"Подшипник: обеспечивает вращение узла с минимальным трением. При замене проверяйте размеры, класс точности и зазор.",
 "Трансмиссия и мосты":"Деталь трансмиссии/моста: передаёт крутящий момент и воспринимает нагрузки. Сверяйте число шлицев/зубьев и посадочные размеры.",
 "Пальцы и втулки":"Соединительная деталь шарнира: воспринимает нагрузки сочленения. Измеряйте диаметр и длину, проверяйте зазор в паре.",
 "Рычаги, тяги, стрела":"Элемент механизма управления или металлоконструкции: передаёт усилие между узлами. Проверяйте геометрию и точки крепления.",
 "Ходовая и гусеницы":"Деталь ходовой системы: воспринимает вес машины и обеспечивает движение. Сверяйте шаг звена и посадочные размеры.",
 "Ковш и навесное":"Элемент рабочего оборудования: контактирует с грунтом/грузом. Подбирайте по типу крепления и ширине.",
 "Электрика и оптика":"Элемент электрооборудования: питание, управление или освещение. Сверяйте напряжение, разъём и схему подключения.",
 "Кабина и оперение":"Деталь кабины/оперения: комфорт и защита оператора. Проверяйте крепления и геометрию.",
 "Крепёж":"Крепёжная деталь: фиксирует узлы. Сверяйте резьбу, класс прочности и длину.",
 "Инструмент и оснастка":"Инструмент/оснастка для обслуживания техники. Сверяйте назначение и размер.",
 "Масла и химия":"Эксплуатационная жидкость/смазка: защищает узлы от износа и коррозии. Проверяйте допуски и вязкость.",
 "Шины и шины-комплекты":"Шина/шинокомплект: несущий элемент колёсного хода. Сверяйте размер, слойность и тип протектора.",
 "Услуги и работы":"Услуга/работа сервиса: диагностика, ремонт или обслуживание узла. Стоимость и сроки уточняйте.",
 "Прочие запчасти":"Запчасть для спецтехники. Применяемость и размеры уточняйте по каталогу техники.",
}
DISCLAIMER = " Сведения собраны автоматически из открытых источников; перед заказом сверяйте номер детали и серийный номер машины."

def norm(a): return re.sub(r"[^A-Za-z0-9]", "", a or "").upper()
def first_article(a):
    t = re.split(r"[,;\s]+", (a or "").strip())
    return t[0] if t and t[0] else ""
def key_of(it):
    a = first_article(it.get("article",""))
    if not a:
        m = re.search(r"\b\d{3}[/-]\d{5}\b|\b[A-Z]{1,3}\d{4,}[A-Z]?\b", it.get("name",""))
        a = m.group(0) if m else ""
    return norm(a)

def serper(endpoint, q, num=6):
    req = urllib.request.Request("https://google.serper.dev/"+endpoint,
        data=json.dumps({"q": q, "num": num}).encode(),
        headers={"X-API-KEY": SERPER_KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def facts_from(texts):
    t = " ".join(texts)
    f = {}
    d = re.findall(r"\d{1,4}[.,]?\d{0,2}\s*[x×х]\s*\d{1,4}[.,]?\d{0,2}(?:\s*[x×х]\s*\d{1,4}[.,]?\d{0,2})?", t)
    if d: f["dims"] = d[0]
    w = re.search(r"(\d+[.,]?\d*)\s*(kg|кг|g|г|lb)\b", t, re.I)
    if w: f["weight"] = w.group(0)
    m = re.search(r"\b(NBR|FPM|FKM|EPDM|Viton|сталь|чугун|бронз\w*|бумаг\w*|целлюлоз\w*|резин\w*|полиуретан\w*)\b", t, re.I)
    if m: f["material"] = m.group(0)
    return f

def make_info(it, e, cat, brand):
    if e.get("info"): return e["info"] + DISCLAIMER
    p = [PURPOSE.get(cat, PURPOSE["Прочие запчасти"])]
    if brand: p.append("Бренд/применяемость: " + brand + ".")
    f = e.get("facts") or {}
    if f:
        s = "Найдено в открытых источниках: " + "; ".join(
            {"dims":"габариты " + f.get("dims",""), "weight":"вес " + f.get("weight",""),
             "material":"материал " + f.get("material","")}[k] for k in ("dims","weight","material") if f.get(k))
        p.append(s + ".")
    toks = re.split(r"[,;\s]+", (it.get("article") or "").strip())
    if len(toks) > 1: p.append("Возможные кросс-номера: " + ", ".join(toks[1:8]) + ".")
    tail = DISCLAIMER if (e.get("facts") or e.get("img")) else " Перед заказом сверяйте номер детали и серийный номер машины."
    return " ".join(p) + tail

def build(items, imgs, enr):
    cats = [c for c, _ in bc.CATS] + ["Прочие запчасти"]
    catidx = {c: i for i, c in enumerate(cats)}
    brands = sorted({bc.brand_of(it["name"], it.get("article","")) for it in items} - {""})
    bridx = {b: i for i, b in enumerate(brands)}
    imglist, imgidx = [], {}
    for pid, uri in imgs.items(): imgidx[pid] = len(imglist); imglist.append(uri)
    rows = []
    for it in items:
        cat = bc.categorize(it["name"]); b = bc.brand_of(it["name"], it.get("article",""))
        e = enr.get(key_of(it), {})
        rows.append([it["name"], it.get("article",""), it["price"], catidx[cat], bridx.get(b,-1),
                     it["stock"], it.get("desc",""), it.get("uom","шт"), imgidx.get(it["id"],-1),
                     1 if "аналог" in it["name"].lower() else 0,
                     e.get("img",""), make_info(it, e, cat, b), e.get("src",[]), catidx[cat]])
    data = json.dumps({"cats":cats,"brands":brands,"imgs":imglist,"items":rows},
                      ensure_ascii=False, separators=(",",":")).replace("</","<\\/")
    from datetime import date
    html = bc.HTML
    total=len(items); instock=sum(1 for it in items if it["stock"]>0)
    for k,v in {"__TITLE__":bc.SITE_TITLE,"__SUB__":bc.SITE_SUB,"__PHONE__":bc.PHONE,"__PHONE_HREF__":bc.PHONE_HREF,
                "__EMAIL__":bc.EMAIL,"__ADDRESS__":bc.ADDRESS,"__DATE__":date.today().strftime("%d.%m.%Y"),
                "__TOTAL__":f"{total:,}".replace(","," "),"__INSTOCK__":f"{instock:,}".replace(","," "),
                "__DATA__":data}.items():
        html = html.replace(k,v)
    open("index.html","w",encoding="utf-8").write(html)
    withphoto = sum(1 for r in rows if r[10])
    print(f"Готово: index.html | позиций {total} | с фото {withphoto} | описания у всех")

def load_cache():
    if os.path.exists(CACHE): return json.load(open(CACHE, encoding="utf-8"))
    return {}
def save_cache(enr):
    json.dump(enr, open(CACHE,"w",encoding="utf-8"), ensure_ascii=False)

if __name__ == "__main__":
    items, imgs = bc.fetch_data()
    enr = load_cache()
    for k, v in SEED.items(): enr.setdefault(k, v)
    build(items, imgs, enr)