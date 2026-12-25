# Ellerin nesneleri nasıl tuttuğu. Açıklaması kaos_karakter.py içinde.
FIST = {"index": (62, 78, 48), "middle": (66, 80, 50), "ring": (68, 80, 50), "pinky": (70, 80, 48)}
GRIPS = {
    "Tufek_SagEl": dict(el="sag", avuc=(.021, -.080, -.050), yuz=(-.86, .05, .50), bas=(0, .96, .26), dirsek=(.30, -.42, -.86), kivrim={**FIST, "index": (30, 62, 34)}, acik={"index": 5},
                        basparmak=[((0, .2, 1), -18), ((.3, 0, 1), -22), ((0, 0, 1), -30)]),
    "Tufek_SolEl": dict(el="sol", avuc=(-.020, -.004, .285), yuz=(.62, .78, -.02), bas=(-.40, .35, .85), dirsek=(-.46, -.54, -.70), kivrim={"index": (34, 62, 42), "middle": (38, 64, 42), "ring": (42, 64, 42), "pinky": (46, 62, 42)},
                        basparmak=[((0, .4, 1), -6), ((0, .4, 1), -6), ((0, 0, 1), -12)]),
    "Tabanca_SagEl": dict(el="sag", avuc=(.020, -.060, -.052), yuz=(-.86, .05, .50), bas=(0, .96, .26), dirsek=(.22, -.58, -.78), kivrim={**FIST, "index": (28, 60, 34)}, acik={"index": 5},
                          basparmak=[((0, .2, 1), -18), ((.3, 0, 1), -22), ((0, 0, 1), -30)]),
    "Tabanca_SolEl": dict(el="sol", avuc=(-.030, -.074, -.006), yuz=(.88, .05, .42), bas=(-.05, .92, .38), dirsek=(-.44, -.56, -.70), kivrim={"index": (50, 62, 36), "middle": (52, 62, 36), "ring": (54, 62, 36), "pinky": (56, 62, 36)},
                          basparmak=[((0, .2, 1), -10), ((.3, 0, 1), -18), ((0, 0, 1), -20)]),
    # Genel kavramalar. Sıfır noktası tutulan yerin ortasıdır, başka eşyalarda da kullanılabilir.
    # Bardak: dik silindir, yarıçap 4.5 cm. FincanKucuk: yarıçap 3 cm. Kulp: dik ince kulp. Sap: ileri uzanan ince sap (tava, cezve).
    "Bardak_SagEl": dict(el="sag", avuc=(.044, 0, -.016), yuz=(-.90, 0, .43), bas=(0, 1, 0), dirsek=(.42, -.55, -.72), kivrim={"index": (30, 44, 30), "middle": (32, 46, 32), "ring": (34, 46, 32), "pinky": (36, 46, 32)},
                         basparmak=[((1, 0, 0), -58), ((1, 0, 0), -22), ((1, 0, 0), -18)]),
    "FincanKucuk_SagEl": dict(el="sag", avuc=(.032, 0, -.018), yuz=(-.88, 0, .47), bas=(0, 1, 0), dirsek=(.42, -.55, -.72), kivrim={"index": (42, 56, 36), "middle": (44, 58, 36), "ring": (46, 58, 38), "pinky": (48, 58, 38)},
                              basparmak=[((1, 0, 0), -66), ((1, 0, 0), -28), ((1, 0, 0), -20)]),
    "Kulp_SagEl": dict(el="sag", avuc=(.022, 0, -.020), yuz=(-.80, 0, .60), bas=(0, 1, .05), dirsek=(.40, -.50, -.77), kivrim=FIST, basparmak=[((0, .4, 1), -20), ((.2, 0, 1), -20), ((0, 0, 1), -24)]),
    "Sap_SagEl": dict(el="sag", avuc=(.018, -.012, 0), yuz=(-.90, .43, 0), bas=(0, .12, 1), dirsek=(.30, -.38, -.87), kivrim=FIST, basparmak=[((0, .4, 1), -16), ((.2, 0, 1), -14), ((0, 0, 1), -14)]),
}
