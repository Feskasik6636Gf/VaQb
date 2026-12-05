"""Движки озвучки. Новый движок = класс Engine + register_engine().

OmniVoice Studio в этом репозитории отсутствует, поэтому его адаптер не
создаётся «вслепую»: когда будет доступен код/API, достаточно написать
класс с методами synthesize()/concat() и вызвать register_engine("omnivoice", ...)."""
import json, os, subprocess, tempfile, time, urllib.parse, urllib.request

ENGINES = {}
FISH_API = "https://api.fish.audio"
# от лучшего к запасному; 402 (нет баланса) -> следующая
FISH_MODELS = ["drama-3", "s3-pro", "s3-pro-free", "s2.1-pro-free"]
FISH_ALLOWED = set(FISH_MODELS) | {"s2.1-pro", "s2-pro"}  # опечатка в model молча даёт s2.1-pro


def register_engine(name, cls):
    ENGINES[name] = cls


def get_engine(name, **kw):
    if name not in ENGINES:
        raise KeyError(f"unknown engine {name!r}; available: {sorted(ENGINES)}")
    return ENGINES[name](**kw)


class Engine:
    supports_directions = False
    def resolve_voice(self, name): raise NotImplementedError
    def synthesize(self, text, out, voice): raise NotImplementedError


class FishEngine(Engine):
    supports_directions = True

    def __init__(self, key=None, model="auto"):
        self.key = key or os.environ.get("FISH_API_KEY")
        if not self.key:
            raise RuntimeError("Задайте переменную окружения FISH_API_KEY")
        if model != "auto" and model not in FISH_ALLOWED:
            raise ValueError(f"unknown Fish model {model!r}")
        self.candidates = FISH_MODELS if model == "auto" else [model]
        self.model = None  # выбранная модель

    def _get(self, path, **params):
        req = urllib.request.Request(f"{FISH_API}{path}?{urllib.parse.urlencode(params)}",
                                     headers={"Authorization": f"Bearer {self.key}"})
        return json.load(urllib.request.urlopen(req, timeout=60))

    def resolve_voice(self, name):
        """Имя ('Sawyer') -> реальный ID через API. 32-hex ID принимается как есть."""
        if len(name) == 32 and all(c in "0123456789abcdef" for c in name.lower()):
            return name
        items = self._get("/model", title=name, page_size=50, language="en").get("items", [])
        exact = [i for i in items if i["title"].strip().lower() == name.strip().lower()]
        exact.sort(key=lambda i: (i["author"].get("nickname") != "Fish Official", -i.get("like_count", 0)))
        if not exact:
            raise LookupError(f"Голос {name!r} не найден через API")
        return exact[0]["_id"]

    def _post(self, text, out, voice, model):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"text": text, "reference_id": voice, "format": "mp3",
                       "mp3_bitrate": 192, "normalize": True}, f)
        try:
            return subprocess.run(
                ["curl", "-s", "-X", "POST", f"{FISH_API}/v1/tts", "-H", f"Authorization: Bearer {self.key}",
                 "-H", "Content-Type: application/json", "-H", f"model: {model}",
                 "-d", f"@{f.name}", "-o", out, "-w", "%{http_code}"],
                capture_output=True, text=True).stdout.strip()
        finally:
            os.unlink(f.name)

    def synthesize(self, text, out, voice, retries=4):
        while True:
            model = self.model or self.candidates[0]
            for t in range(retries):
                code = self._post(text, out, voice, model)
                if code == "200":
                    self.model = model
                    return model
                if code == "402":
                    break
                time.sleep(5 * (t + 1))
            else:
                raise RuntimeError(f"Fish TTS: HTTP {code}: {open(out).read()[:200]}")
            # 402: нет баланса на этой модели -> следующая
            i = self.candidates.index(model)
            if i + 1 >= len(self.candidates):
                raise RuntimeError("Fish TTS: нет доступных моделей (402). Пополните API-баланс.")
            self.candidates = self.candidates[i + 1:]
            self.model = None


register_engine("fish", FishEngine)
