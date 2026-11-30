import json, platform, sys
import ctranslate2
from trujaman.engine.models import pair_dir
from trujaman.engine.translator import load_pair
print("py", sys.version.split()[0], platform.machine(), flush=True)
print("supported", sorted(ctranslate2.get_supported_compute_types("cpu")), flush=True)
for line in open("/proc/cpuinfo"):
    if line.startswith("model name"):
        print(line.strip()); break
folder = pair_dir("es", "en")
print(sorted(p.name for p in folder.iterdir()), sorted(p.name for p in (folder / "model").iterdir()), flush=True)
pair = load_pair("es", "en")
toks = pair.tokenizer.encode("¿Dónde está la biblioteca?")
print("tokens", toks, flush=True)
for ct in ["float32", "int8", "int8_float32", "int16"]:
    try:
        tr = ctranslate2.Translator(str(folder / "model"), device="cpu", compute_type=ct)
        r = tr.translate_batch([toks], beam_size=4, length_penalty=0.2, replace_unknowns=True)
        print(ct, "->", " ".join(r[0].hypotheses[0])[:80], flush=True)
    except Exception as e:
        print(ct, "ERR", str(e)[:80], flush=True)

from trujaman.engine.translator import Translator
print("TRANSLATOR", Translator().translate("¿Dónde está la biblioteca?", "es", "en")[:80], flush=True)
tr = ctranslate2.Translator(str(folder / "model"), device="cpu", compute_type="int8")
variants = {
    "plain": {},
    "tokens": {"max_batch_size": 1024, "batch_type": "tokens"},
    "tokens+target_prefix_none": {"max_batch_size": 1024, "batch_type": "tokens", "target_prefix": None},
}
for name, extra in variants.items():
    r = tr.translate_batch([toks], beam_size=4, length_penalty=0.2, replace_unknowns=True, **extra)
    print("VARIANT", name, "->", " ".join(r[0].hypotheses[0])[:60], flush=True)
for threads in [(1, 0), (1, 1), (2, 1)]:
    t2 = ctranslate2.Translator(str(folder / "model"), device="cpu", compute_type="int8", inter_threads=threads[0], intra_threads=threads[1])
    r = t2.translate_batch([toks], beam_size=4, length_penalty=0.2, replace_unknowns=True)
    print("THREADS", threads, "->", " ".join(r[0].hypotheses[0])[:60], flush=True)
