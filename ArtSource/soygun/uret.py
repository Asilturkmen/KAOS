"""Rektörlük soygununun içini pişirir. ArtSource/icler/uret.py'yi bu klasördeki modülle çalıştırır, seçenekler aynıdır (BENIOKU.md)."""
import os, sys
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); U = os.path.join(B, "..", "icler", "uret.py")
exec(compile(open(U, encoding="utf8").read(), U, "exec"), {"__file__": os.path.abspath(U), "__name__": "__main__"})
