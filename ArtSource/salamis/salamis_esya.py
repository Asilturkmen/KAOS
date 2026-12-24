"""Salamis Yolu'nda çok kez tekrarlanan eşyalar. Başlangıç noktasında durur, +x yola bakar.
  blender -b --factory-startup -P ../kampus/kampus_uret.py -- salamis_esya.py --fbx <mutlak yol>/Models/Esyalar.fbx"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.join(D, "../kampus")]
from kampus_kit import *
from bolge_guney import cubuk
BINALAR.clear()


def kobra(yonler):
    silindir(0, 0, 0, .45, .13, "GriAcik", n=10, kati=True); silindir(0, 0, .45, 8.4, .085, "GriAcik", n=10, r2=.055); carpisma_kutu((0, 0, 2), (.2, .2, 4))
    for s in yonler:
        P = [(0, 0, 8.3), (s * .35, 0, 8.85), (s * .95, 0, 9.15), (s * 1.75, 0, 9.25)]
        for a, b in zip(P, P[1:]): cubuk(a, b, .04, "GriAcik")
        kutu((s * 2.05, 0, 9.27), (.75, .26, .13), "GriAcik"); kutu((s * 2.1, 0, 9.195), (.52, .2, .03), "SariAcik", uzak=False)


@bina("kobra1")
def kobra1(): kobra((1,))
@bina("kobra2")
def kobra2(): kobra((1, -1))


@bina("baba")
def baba(): silindir(0, 0, 0, .62, .15, "Beton", n=12, kati=True); silindir(0, 0, .62, .74, .15, "Beton", n=12, r2=.07); silindir(0, 0, .46, .52, .155, "BetonKoyu", n=12, uzak=False)
