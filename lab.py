#!/usr/bin/env python3
"""Creative Lab yardımcı aracı (Claude'un zamanlanmış görevi kullanır).

Kullanım (panel klasöründen):
  python3 veri/lab.py bekleyen          -> araştırılmayı bekleyen markaları ve brieflerini yazdırır
  python3 veri/lab.py ekle sonuc.json   -> araştırma sonucunu ajans-veri.js'e işler (önce yedek alır)
  python3 veri/lab.py tazele yeni.json  -> mevcut markalara yeni içerik ekler (tekrarları atlar)
  python3 veri/lab.py json              -> veri/lab.json üretir (tabletteki uygulama GitHub'dan bunu çeker)
  python3 veri/lab.py esitle uzak.json  -> GitHub'daki lab.json'daki yeni kayıtları buraya birleştirir (silmez)
  (ajans-veri.js yoksa araç doğrudan lab.json üzerinde çalışır: GitHub deposundaki bulut modu)
  python3 veri/lab.py ozet              -> veri dosyasının kısa özeti

yeni.json biçimi (tazele): {"markalar": {"avcilar": {"viral": [...], "fikirler": [...], "tasarimOrnekleri": [...]}, "vael": {...}},
                            "trendler": [...], "tur": {"baslik": "", "ozet": ""}}

sonuc.json biçimi:
{
  "marka":   {"id": "...", "ad": "...", "sektor": "...", "renk": "#hex", "profil": [{"etiket":"","deger":""}]},
  "tasarimOrnekleri":[{"format":"branda|acikhava|brosur|rollup|kimlik","site":"Behance|Pinterest|Ads of the World|Dribbble|Red Dot|Web","bolge":"turkiye|global","baslik":"","url":"https://(gerçek proje sayfası)","not":"neden yaratıcı + markaya nasıl uyarlanır","metrik":""}],
  "viral":   [{"ton":"kurumsal|gundelik","bolge":"turkiye|global (Türkiye'deki büyük firmalar + yurt dışı karışık)","platform":"TikTok|Instagram|YouTube|LinkedIn|Web","tip":"video|hesap|arama","hesap":"","baslik":"","metrik":"","url":"https://...","format":"","uyarla":""}],
  "fikirler":[{"ton":"kurumsal|gundelik","bolge":"turkiye|global","format":"reels|post|brosur|flyer|branda|rollup|katalog|kimlik|ambalaj","tur":"icerik|tasarim|kampanya","zorluk":1,"etki":4,
               "baslik":"","ozet":"","kanca":"","adimlar":[""],"neden":"","ornekler":[{"ad":"","url":"https://..."}],"kaynak":{"ad":"","url":"https://..."}}],
  "palet":   [{"ad":"","hex":"#..."}],
  "tur":     {"baslik":"", "ozet":""}
}
"""
import json, os, sys, shutil, datetime, re

KOK = os.path.dirname(os.path.abspath(__file__))
VERI = os.path.join(KOK, "ajans-veri.js")
ISTEK = os.path.join(KOK, "istekler.json")
ONEK = "window.LAB = "

JSONV = os.path.join(KOK, "lab.json")
JS_MOD = os.path.exists(VERI)  # masaüstü paneli: ajans-veri.js · bulut (GitHub deposu): yalnızca lab.json

def oku():
    if not JS_MOD:
        return None, json.load(open(JSONV, encoding="utf-8"))
    s = open(VERI, encoding="utf-8").read()
    i = s.index(ONEK)
    return s[:i], json.loads(s[i + len(ONEK):].strip().rstrip(";"))

def yaz(bas, L):
    if JS_MOD:
        yd = os.path.join(KOK, "yedek"); os.makedirs(yd, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(VERI, os.path.join(yd, f"ajans-veri-{ts}.js"))
        tmp = VERI + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(bas + ONEK + json.dumps(L, ensure_ascii=False, indent=1) + ";\n")
        os.replace(tmp, VERI)
    tmp = JSONV + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(L, f, ensure_ascii=False)
    os.replace(tmp, JSONV)

def istekler():
    if not os.path.exists(ISTEK): return None
    return json.load(open(ISTEK, encoding="utf-8"))

def norm(a):
    a = (a or "").lower()
    for x, y in zip("çğıöşüâî", "cgiosuai"): a = a.replace(x, y)
    a = re.sub(r"\b(insaat|ins|a\.?s|ltd|sti|san|tic)\b", "", a)
    return re.sub(r"[^a-z0-9]", "", a)

def url_ok(u): return isinstance(u, str) and re.match(r"^https?://", u)

def bekleyen():
    _, L = oku(); I = istekler()
    if I is None:
        print("istekler.json yok (panel klasöre bağlanmamış). Yapılacak iş yok."); return
    ok = [m for m in L["markalar"] if (m.get("arastirma") or {}).get("durum") == "tamam"]
    tamam = {m["id"] for m in ok} | {norm(m["ad"]) for m in ok}
    sil = I.get("silinen", {})
    bek = [m for m in I.get("markalar", []) if m["id"] not in tamam and norm(m["ad"]) not in tamam and not sil.get("m:" + m["id"])]
    if not bek:
        print("BEKLEYEN YOK"); return
    sorular = {q["id"]: q["soru"] for q in L["briefSorulari"]}
    for m in bek:
        print(f"=== {m['ad']} [{m['id']}] · {m.get('sektor','')} · renk {m.get('renk','')}")
        if m.get("not"): print("Not:", m["not"])
        for k, v in (m.get("brief") or {}).items(): print(f"- {sorular.get(k,k)}: {v}")
        isl = [j for j in I.get("isler", []) if j.get("marka") == m["id"]]
        for j in isl: print(f"* İş: {j.get('baslik')} ({j.get('format')}) teslim {j.get('teslim','')} | brief: {j.get('brief','')} | istek: {j.get('not','')}")
        print()

def ekle(yol):
    bas, L = oku(); R = json.load(open(yol, encoding="utf-8"))
    m = R["marka"]; mid = m["id"]
    yeni = L["meta"].get("surum", 1) + 1
    bugun = datetime.date.today().isoformat()
    I = istekler() or {}
    im = next((x for x in I.get("markalar", []) if x["id"] == mid or norm(x["ad"]) == norm(m.get("ad"))), {})
    eski = next((x for x in L["markalar"] if x["id"] == mid), None)
    kayit = {"id": mid, "ad": m.get("ad") or im.get("ad"), "sektor": m.get("sektor") or im.get("sektor", ""),
             "renk": m.get("renk") or im.get("renk") or "#A89B8C", "profil": m.get("profil", []),
             "cevaplar": im.get("brief", {}), "not": im.get("not", ""),
             "arastirma": {"tarih": bugun, "tur": yeni, "durum": "tamam"}}
    if eski: L["markalar"][L["markalar"].index(eski)] = {**eski, **kayit}
    else: L["markalar"].append(kayit)
    n = len(L.get("viral", [])); L.setdefault("viral", [])
    hatali = 0
    for i, v in enumerate(R.get("viral", [])):
        if not url_ok(v.get("url")): hatali += 1; continue
        v.setdefault("ton", "gundelik"); v.setdefault("bolge", "global"); v.update({"id": f"w{yeni}-{n+i}", "marka": mid, "tur_no": yeni}); L["viral"].append(v)
    for i, f in enumerate(R.get("fikirler", [])):
        f["ornekler"] = [o for o in f.get("ornekler", []) if url_ok(o.get("url"))]
        if f.get("kaynak") and not url_ok(f["kaynak"].get("url")): f["kaynak"] = None
        f.setdefault("ton", "gundelik"); f.setdefault("bolge", "global"); f.update({"id": f"x{yeni}-{i}", "marka": mid, "tur_no": yeni}); L["fikirler"].append(f)
    L.setdefault("tasarimOrnekleri", [])
    for i, o in enumerate(R.get("tasarimOrnekleri", [])):
        if not url_ok(o.get("url")): continue
        o.setdefault("bolge", "global"); o.update({"id": f"t{yeni}-{mid}-{i}", "marka": mid, "tur_no": yeni}); L["tasarimOrnekleri"].append(o)
    for p in R.get("palet", []):
        if re.match(r"^#[0-9a-fA-F]{6}$", p.get("hex", "")): L["palet"].append({"marka": mid, **p})
    t = R.get("tur", {})
    L["turlar"].append({"no": yeni, "tarih": bugun, "baslik": t.get("baslik", f"{kayit['ad']} araştırması"),
                        "ozet": t.get("ozet", ""), "kaynakSayisi": len(R.get("viral", []))})
    L["meta"].update({"surum": yeni, "sonGuncelleme": bugun,
                      "turNotu": f"Tur {yeni}: {kayit['ad']} için {len(R.get('viral', []))-hatali} viral video/hesap ve {len(R.get('fikirler', []))} fikir eklendi (otomatik araştırma)."})
    yaz(bas, L)
    print(f"OK: {kayit['ad']} işlendi -> tur {yeni}. Viral: {len(R.get('viral', []))-hatali} (atlanan {hatali}), fikir: {len(R.get('fikirler', []))}")

def tazele(yol):
    """Mevcut markalara yeni içerik ekler (aynı URL / başlık tekrar eklenmez)."""
    bas, L = oku(); R = json.load(open(yol, encoding="utf-8"))
    yeni = L["meta"].get("surum", 1) + 1; bugun = datetime.date.today().isoformat()
    ids = {m["id"] for m in L["markalar"]} | {"genel"}
    urls = {x.get("url") for x in L.get("viral", []) + L.get("tasarimOrnekleri", [])}
    bas_ = {norm(f.get("baslik")) for f in L["fikirler"]}
    L.setdefault("tasarimOrnekleri", []); say = {"viral": 0, "fikir": 0, "tasarim": 0}
    for mid, B in (R.get("markalar") or {}).items():
        if mid not in ids: print("Bilinmeyen marka atlandı:", mid); continue
        for i, v in enumerate(B.get("viral", [])):
            if not url_ok(v.get("url")) or v["url"] in urls: continue
            urls.add(v["url"]); v.setdefault("ton", "gundelik"); v.setdefault("bolge", "global")
            v.update({"id": f"w{yeni}-{mid}-{i}", "marka": mid, "tur_no": yeni}); L["viral"].append(v); say["viral"] += 1
        for i, f in enumerate(B.get("fikirler", [])):
            if norm(f.get("baslik")) in bas_: continue
            bas_.add(norm(f.get("baslik")))
            f["ornekler"] = [o for o in f.get("ornekler", []) if url_ok(o.get("url"))]
            if f.get("kaynak") and not url_ok(f["kaynak"].get("url")): f["kaynak"] = None
            f.setdefault("ton", "gundelik"); f.setdefault("bolge", "global"); f.setdefault("tur", "icerik")
            f.update({"id": f"x{yeni}-{mid}-{i}", "marka": mid, "tur_no": yeni}); L["fikirler"].append(f); say["fikir"] += 1
        for i, o in enumerate(B.get("tasarimOrnekleri", [])):
            if not url_ok(o.get("url")) or o["url"] in urls: continue
            urls.add(o["url"]); o.setdefault("bolge", "global")
            o.update({"id": f"t{yeni}-{mid}-{i}", "marka": mid, "tur_no": yeni}); L["tasarimOrnekleri"].append(o); say["tasarim"] += 1
    for t in R.get("trendler", []):
        if t.get("ad") and t["ad"] not in {x["ad"] for x in L["trendler"]}: L["trendler"].append(t)
    if not any(say.values()): print("Yeni içerik yok, dosya değişmedi."); return
    t = R.get("tur", {})
    L["turlar"].append({"no": yeni, "tarih": bugun, "baslik": t.get("baslik", "Saatlik güncelleme"), "ozet": t.get("ozet", ""), "kaynakSayisi": sum(say.values())})
    L["meta"].update({"surum": yeni, "sonGuncelleme": bugun,
                      "turNotu": f"Tur {yeni}: {say['viral']} yeni viral/örnek, {say['fikir']} yeni fikir, {say['tasarim']} yeni tasarım örneği eklendi (otomatik saatlik araştırma)."})
    yaz(bas, L); print("OK tazele -> tur", yeni, say)

def disari():
    _, L = oku()
    with open(JSONV, "w", encoding="utf-8") as f: json.dump(L, f, ensure_ascii=False)
    print("lab.json yazıldı")

def esitle(yol):
    """Başka kopyadaki (ör. GitHub'daki lab.json) içeriği buraya birleştirir. Hiçbir şey silinmez."""
    bas, L = oku(); R = json.load(open(yol, encoding="utf-8")); say = 0
    def birles(anahtar, kimlik):
        nonlocal say
        L.setdefault(anahtar, []); var = {kimlik(x) for x in L[anahtar]}
        urls = {x.get("url") for x in L[anahtar] if x.get("url")}
        for x in R.get(anahtar, []) or []:
            if kimlik(x) in var or (x.get("url") and x["url"] in urls): continue
            L[anahtar].append(x); var.add(kimlik(x)); say += 1
    birles("markalar", lambda x: x.get("id"))
    for a in ("viral", "fikirler", "tasarimOrnekleri"): birles(a, lambda x: x.get("id"))
    birles("trendler", lambda x: x.get("ad"))
    birles("palet", lambda x: (x.get("marka"), x.get("hex")))
    birles("turlar", lambda x: (x.get("no"), x.get("baslik")))
    L["turlar"].sort(key=lambda t: (t.get("no", 0), t.get("tarih", "")))
    rm = R.get("meta", {})
    if rm.get("surum", 0) > L["meta"].get("surum", 0):
        L["meta"].update({k: rm[k] for k in ("surum", "sonGuncelleme", "turNotu") if k in rm})
    if say: yaz(bas, L)
    print("esitle: eklenen kayıt", say, "| tur", L["meta"]["surum"])

def ozet():
    _, L = oku()
    print("Tur:", L["meta"]["surum"], "| Markalar:", ", ".join(m["ad"] for m in L["markalar"]),
          "| Fikir:", len(L["fikirler"]), "| Viral:", len(L.get("viral", [])))

if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else "ozet"
    if k == "ekle": ekle(sys.argv[2])
    elif k == "tazele": tazele(sys.argv[2])
    elif k == "esitle": esitle(sys.argv[2])
    else: {"bekleyen": bekleyen, "ozet": ozet, "json": disari}.get(k, lambda: print(__doc__))()
