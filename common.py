import json
import urllib.request

PROXY = "http://127.0.0.1:30003"
MOCK = "http://127.0.0.1:30010"
MODEL = "qwen4-35b-a3b"
CATEGORIES = ["fatura", "kargo", "teknik", "iade", "hesap"]
ENDPOINTS = {k: f"{MOCK}/birim/{k}" for k in CATEGORIES}

CATEGORY_RULES = """Kategoriler:
- fatura: ücret, çekim, fatura, KDV, taksit, ödeme tutarı itirazları
- kargo: teslimat, gecikme, kurye, paket hasarı, takip numarası
- teknik: uygulama, cihaz, internet, site hataları
- iade: ürün iadesi, değişim, para iadesi, cayma hakkı
- hesap: giriş, güvenlik, üyelik, kişisel bilgi, puanlar"""


def set_tag(tag):
    req = urllib.request.Request(f"{PROXY}/_tag", data=json.dumps({"tag": tag}).encode(), method="POST")
    urllib.request.urlopen(req).read()


def http_post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode(),
                                 headers={"content-type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
    except Exception as e:  # unreachable host etc.
        return 0, str(e)
