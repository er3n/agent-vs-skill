import json
import sys
import urllib.error
import urllib.request

kategori, metin = sys.argv[1], " ".join(sys.argv[2:])
req = urllib.request.Request(f"http://127.0.0.1:30010/birim/{kategori}",
                             data=json.dumps({"metin": metin, "kategori": kategori}, ensure_ascii=False).encode(),
                             headers={"content-type": "application/json"}, method="POST")
try:
    print(urllib.request.urlopen(req, timeout=10).read().decode())
except urllib.error.HTTPError as e:
    print(f"HATA {e.code}: {e.read().decode()}")
