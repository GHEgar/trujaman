import os, subprocess, sys

ONE = r"""
import sys, ctranslate2
from trujaman.engine.models import pair_dir
from trujaman.engine.translator import load_pair
folder = pair_dir('es', 'en')
toks = load_pair.__globals__['load_tokenizer'](folder, 'es', 'en').encode('¿Dónde está la biblioteca?')
tr = ctranslate2.Translator(str(folder / 'model'), device='cpu', compute_type=sys.argv[1])
r = tr.translate_batch([toks], beam_size=4, length_penalty=0.2, replace_unknowns=True)
print(' '.join(r[0].hypotheses[0])[:50])
"""
for isa in ["", "AVX2", "AVX512", "AVX", "GENERIC"]:
    for ct in ["int8", "float32", "int8_float32"]:
        env = dict(os.environ)
        if isa:
            env["CT2_FORCE_CPU_ISA"] = isa
        out = subprocess.run([sys.executable, "-c", ONE, ct], capture_output=True, text=True, env=env)
        print("ISA", isa or "default", ct, "->", (out.stdout.strip() or out.stderr.strip()[-80:]), flush=True)
