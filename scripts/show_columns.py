import glob, os

for f in sorted(glob.glob("1_raw/*.csv")):
    if os.path.basename(f).startswith(("Metadata_", "API_")):
        continue
    print("=====", os.path.basename(f))
    with open(f, encoding="utf-8-sig") as fh:
        for _ in range(3):
            print(fh.readline().rstrip()[:300])