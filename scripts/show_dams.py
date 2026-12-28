import glob, json
import pandas as pd

for f in sorted(glob.glob("1_raw/*.xlsx")):
    x = pd.ExcelFile(f)
    print("=====", f, "sheets:", x.sheet_names)
    df = x.parse(x.sheet_names[0], header=None, nrows=6)
    print(df.to_string(max_colwidth=25))

for name in ["dams", "levels"]:
    data = json.load(open(f"1_raw/moroccoapi_dams/{name}.json", encoding="utf-8"))
    print("=====", name, len(data), "records")
    print(data[1])